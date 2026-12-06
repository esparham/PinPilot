"""PinPilot plugin: write automation results to a file.

A virtual output device with no pins. Wire any source port into its ``log``
action and every event appends a line to the configured file, so a reading that
only ever existed on screen becomes something you can grep, tail, or ship.

Design notes worth knowing before editing:

* Writes are serialised with a lock. Actions arrive on the event loop thread
  while ``pinpilot_state`` is polled from the telemetry thread, and two writers
  interleaving inside one append is how log files end up with half a line.
* A failure to write never raises out of the action. It is recorded in the
  device state instead, because a read-only disk should show up as a red status
  on the device card, not as a dead automation.
* Rotation happens before the write, so a single oversized line still lands in
  a fresh file rather than being silently dropped.
"""
from __future__ import annotations

import json
import os
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from backend.db import get_db_path
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, action, option, output
from backend.plugins.sdk import PUBLISHED_READING

LOG = "log"
LOG_RECORD = "log_record"
CLEAR = "clear"
PATH = "path"
LINE_COUNT = "line_count"
BYTES_WRITTEN = "bytes_written"
LAST_LINE = "last_line"
ERROR = "error"

DEFAULT_TEMPLATE = "{timestamp} {level} {message}"
DEFAULT_MAX_BYTES = 1_048_576
DEFAULT_KEEP_FILES = 3
MAX_MESSAGE_CHARS = 8_000


def _default_log_path() -> Path:
    """Where a log lands when the option is left alone.

    Beside the database, not in the current working directory: the service can be
    started from anywhere, and a log that moves depending on the shell that
    launched it is worse than no log.
    """
    return get_db_path().parent / "logs" / "pinpilot.log"


def _resolve_path(raw: Any) -> Path:
    text = str(raw or "").strip()
    if not text:
        return _default_log_path()
    return Path(text).expanduser()


def _number(raw: Any, fallback: int) -> int:
    """An integer option, tolerating blank or junk values from a text field."""
    if raw is None or raw == "":
        return fallback
    try:
        return int(float(raw))
    except (TypeError, ValueError):
        return fallback


def _as_text(value: Any) -> str:
    """Render a port value for a log line.

    A port can carry a dict, a list, a float or a bool. ``str()`` on those gives
    Python reprs (``True``, ``{'a': 1}``) which are wrong for a log a human reads,
    so structured values go through JSON and scalars go through str.
    """
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    try:
        return json.dumps(value, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        return str(value)


class _SafeFields(dict):
    """Template fields that render an unknown key as empty instead of raising.

    A template is user-editable, and a typo in it must not turn every automation
    run into an error.
    """

    def __missing__(self, key: str) -> str:  # noqa: D105 - dict protocol
        return ""


class FileLoggerRuntime:
    def __init__(self, options: dict[str, Any], publish_reading=None):
        self.path = _resolve_path(options.get(PATH))
        self.publish_reading = publish_reading
        self.template = str(options.get("template") or DEFAULT_TEMPLATE)
        # Zero is a meaningful value for both of these ("never rotate", "keep no
        # rotated files"), so they cannot use `value or default`: 0 is falsy and
        # would silently become the default.
        self.max_bytes = max(0, int(_number(options.get("max_bytes"), DEFAULT_MAX_BYTES)))
        self.keep_files = max(0, min(20, int(_number(options.get("keep_files"), DEFAULT_KEEP_FILES))))
        self.append_newline = options.get("append_newline", True) is not False

        self.line_count = 0
        self.bytes_written = 0
        self.last_line = ""
        self.error: str | None = None
        self._lock = threading.Lock()
        self._prepare()

    # ---------------------------------------------------------------- internals

    def _prepare(self) -> None:
        """Create the parent directory and count what is already there."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                with self.path.open("rb") as handle:
                    content = handle.read()
                self.line_count = content.count(b"\n")
                self.bytes_written = len(content)
                tail = content.rstrip(b"\n").rsplit(b"\n", 1)
                self.last_line = tail[-1].decode("utf-8", "replace") if tail else ""
            self.error = None
        except OSError as exc:
            self.error = f"Could not open {self.path}: {exc}"

    def _rotate(self, incoming: int) -> None:
        """Shift the file aside once the next write would exceed the limit."""
        if not self.max_bytes or not self.path.exists():
            return
        try:
            size = self.path.stat().st_size
        except OSError:
            return
        if size + incoming <= self.max_bytes:
            return
        if self.keep_files == 0:
            self.path.unlink(missing_ok=True)
            self.line_count = 0
            self.bytes_written = 0
            return
        # Drop the oldest, then walk the rest up one slot.
        oldest = self.path.with_name(f"{self.path.name}.{self.keep_files}")
        oldest.unlink(missing_ok=True)
        for index in range(self.keep_files - 1, 0, -1):
            source = self.path.with_name(f"{self.path.name}.{index}")
            if source.exists():
                os.replace(source, self.path.with_name(f"{self.path.name}.{index + 1}"))
        os.replace(self.path, self.path.with_name(f"{self.path.name}.1"))
        self.line_count = 0
        self.bytes_written = 0

    def _render(self, level: str, message: str, extra: dict[str, Any]) -> str:
        fields = _SafeFields(
            timestamp=datetime.now().astimezone().isoformat(timespec="seconds"),
            epoch=time.time(),
            level=level,
            message=message,
            **{key: _as_text(value) for key, value in extra.items()},
        )
        try:
            return self.template.format_map(fields)
        except (IndexError, KeyError, ValueError):
            # A malformed template still logs something usable rather than
            # swallowing the event.
            return f"{fields['timestamp']} {level} {message}"

    def _write(self, line: str) -> None:
        payload = line + ("\n" if self.append_newline else "")
        encoded = payload.encode("utf-8")
        with self._lock:
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self._rotate(len(encoded))
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(payload)
                self.line_count += 1
                self.bytes_written += len(encoded)
                self.last_line = line
                self.error = None
            except OSError as exc:
                self.error = f"Could not write {self.path}: {exc}"
                return
            if self.publish_reading:
                self.publish_reading(self.pinpilot_state())

    # ------------------------------------------------------------------- public

    def pinpilot_action(self, name: str, parameters: dict[str, Any]) -> None:
        if name == CLEAR:
            with self._lock:
                try:
                    self.path.unlink(missing_ok=True)
                    self.line_count = 0
                    self.bytes_written = 0
                    self.last_line = ""
                    self.error = None
                except OSError as exc:
                    self.error = f"Could not clear {self.path}: {exc}"
            return

        if name == LOG_RECORD:
            # The whole payload as one JSON object, for callers that want the
            # structured event rather than a formatted line. The parameter is
            # typed text because action parameters cannot be declared as json;
            # a JSON string is parsed back into an object here.
            record = parameters.get("data")
            if isinstance(record, str):
                try:
                    record = json.loads(record)
                except json.JSONDecodeError:
                    pass
            level = _as_text(parameters.get("level")) or "info"
            self._write(self._render(level, _as_text(record), {}))
            return

        if name != LOG:
            raise ValueError(f"Unsupported file logger action: {name}")

        level = _as_text(parameters.get("level")) or "info"
        message = _as_text(parameters.get("message"))[:MAX_MESSAGE_CHARS]
        # Any other parameter becomes a template field, so a template can be
        # "{timestamp} {level} {sensor}={value}" without a second action.
        extra = {key: value for key, value in parameters.items() if key not in {"message", "level"}}
        self._write(self._render(level, message, extra))

    def pinpilot_state(self) -> dict[str, Any]:
        return {
            PATH: str(self.path),
            LINE_COUNT: self.line_count,
            BYTES_WRITTEN: self.bytes_written,
            LAST_LINE: self.last_line,
            ERROR: self.error,
        }

    def close(self) -> None:
        """Nothing is held open between writes, so there is nothing to release."""


def create_file_logger(*, pins, options, on_event):
    return FileLoggerRuntime(options, on_event(PUBLISHED_READING) if on_event else None)


PLUGIN = DevicePlugin(
    plugin_id="pinpilot-file-logger",
    name="File logger",
    version="2.0.0",
    devices=(DeviceDefinition(
        kind="file_logger",
        name="File logger",
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.VIRTUAL,
        pins=0,
        description=(
            "Append automation results to a text file. Bind any source port to the "
            "log action and each event writes one line, with optional rotation so "
            "the file cannot grow without limit."
        ),
        options_schema=(
            option(PATH, "Log file", FieldType.TEXT, "",
                   help="Absolute path, or blank for logs/pinpilot.log beside the database."),
            option("template", "Line template", FieldType.TEXT, DEFAULT_TEMPLATE,
                   help="Fields: {timestamp} {epoch} {level} {message}, plus any extra action parameter."),
            option("max_bytes", "Rotate at (bytes)", FieldType.INTEGER, DEFAULT_MAX_BYTES, min=0, max=104_857_600),
            option("keep_files", "Rotated files to keep", FieldType.INTEGER, DEFAULT_KEEP_FILES, min=0, max=20),
            option("append_newline", "End each line with a newline", FieldType.BOOLEAN, True),
        ),
        actions=(
            action(LOG, "Log a line", (
                option("message", "Message", FieldType.TEXT, ""),
                option("level", "Level", FieldType.TEXT, "info"),
            )),
            action(LOG_RECORD, "Log a JSON record", (
                option("data", "Record (JSON or text)", FieldType.TEXT, ""),
                option("level", "Level", FieldType.TEXT, "info"),
            )),
            action(CLEAR, "Clear the log"),
        ),
        outputs=tuple({**port, "history_mode": "published"} for port in (
            output(PATH, "Log file", FieldType.TEXT),
            output(LINE_COUNT, "Lines written", FieldType.INTEGER),
            output(BYTES_WRITTEN, "Bytes written", FieldType.INTEGER),
            output(LAST_LINE, "Last line", FieldType.TEXT),
            output(ERROR, "Error", FieldType.TEXT),
        )),
        poll_interval_ms=2000,
        factory=create_file_logger,
    ),),
)
