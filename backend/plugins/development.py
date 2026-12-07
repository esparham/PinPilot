"""Build and exercise an unpublished v2 package."""

from collections import deque
from io import BytesIO
import json
from pathlib import Path
import re
import tempfile
from threading import Thread
import zipfile

from pydantic import BaseModel, Field

from backend.board import validate_pin_use
from backend.diagnostics import scrub
from backend.plugins import v2


class DraftFiles(BaseModel):
    files: dict[str, str] = Field(min_length=1, max_length=128)


class DraftTest(DraftFiles):
    kind: str = Field(max_length=80)
    options: dict = Field(default_factory=dict)
    pins: list[int] = Field(default_factory=list, max_length=40)
    operation: str = Field(max_length=80)
    action: str = Field(default="", max_length=80)
    parameters: dict = Field(default_factory=dict)


def build(files):
    if "plugin.json" not in files:
        raise ValueError("Missing plugin.json")
    bundle = BytesIO()
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            if len(name) > 160 or any(
                not re.fullmatch(r"[a-zA-Z0-9_.-]+", part) or part in {".", "..", ".venv", "__pycache__"}
                for part in name.split("/")
            ):
                raise ValueError(f"Invalid file path: {name}")
            if name.endswith(".py"):
                compile(content, name, "exec")
            archive.writestr(name, content)
    return bundle.getvalue()


def stage(root, files):
    archive = build(files)
    package = v2.stage(root, archive)
    for key in ("name", "version"):
        if not isinstance(package.metadata[key], str) or not package.metadata[key].strip():
            raise ValueError(f"{key} must be a non-empty string")
    v2.attribution(package.metadata, strict=True)
    return package, archive


def validate(files, *, export=False):
    with tempfile.TemporaryDirectory(prefix="pinpilot-draft-") as directory:
        _, archive = stage(Path(directory), files)
        return archive if export else {"ok": True}


def issue(error):
    if isinstance(error, SyntaxError):
        return {"message": error.msg, "file": error.filename, "line": error.lineno}
    if isinstance(error, json.JSONDecodeError):
        return {"message": error.msg, "file": "plugin.json", "line": error.lineno}
    return {"message": scrub(str(error))[:4096], "file": "plugin.json"}


def run_test(draft, board):
    with tempfile.TemporaryDirectory(prefix="pinpilot-draft-") as directory:
        package, _ = stage(Path(directory), draft.files)
        if draft.kind not in package.devices:
            raise ValueError(f"Unknown device kind: {draft.kind}")
        if draft.operation not in {"open", "action", "poll"}:
            raise ValueError("Unknown test operation")

        schema = package.public_schema(draft.kind)
        options = draft.options
        parameter_schema = next((item.get("parameters", []) for item in package.devices[draft.kind].get("actions", [])
                                 if item["name"] == draft.action), [])
        chunks = deque(maxlen=32)
        events = deque(maxlen=50)
        result = state = error = None
        worker = v2.Worker(package.root, draft=True)
        package.worker = worker

        def capture():
            with worker.process.stderr as stream:
                while chunk := stream.read1(1024):
                    chunks.append(chunk)

        def callback(name):
            def receive(payload=None, **_):
                if name != "__worker_stopped":
                    events.append({"name": name, "payload": payload})
            return receive

        reader = Thread(target=capture, daemon=True)
        reader.start()
        try:
            options, definition, resources = package.resolve(draft.kind, options, worker)
            if len(set(draft.pins)) != definition.pins or len(draft.pins) != definition.pins:
                raise ValueError(f"Provide exactly {definition.pins} distinct BCM pin(s)")
            for pin, role in zip(draft.pins, definition.pin_roles):
                validate_pin_use(board, pin, role)
            parameter_schema = next((item.get("parameters", []) for item in definition.actions
                                     if item["name"] == draft.action), [])
            instance = v2.Instance(package, definition, "draft", options, draft.pins, resources, True, callback)
            try:
                if draft.operation == "action":
                    result = instance.pinpilot_action(draft.action, draft.parameters)
                elif draft.operation == "poll":
                    result = instance.call("poll")
                    if result is not None:
                        result = instance.event_values(definition.outputs, result)
                        instance.notification({"state": result})
            finally:
                state = instance.state
                instance.close()
        except (KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
            error = str(exc)
        finally:
            package.close()
            reader.join(timeout=1)

        logs = b"".join(chunks.copy()).decode(errors="replace").replace(f"{directory}/", "")
        data = {"result": result, "state": state, "events": list(events), "logs": logs, "error": error}
        data = v2.redact(parameter_schema, draft.parameters, v2.redact(schema, options, data))
        data["logs"] = scrub(data["logs"])
        if data["error"]:
            data["error"] = scrub(data["error"])
        return data
