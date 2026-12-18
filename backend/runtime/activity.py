"""In-memory activity log for PinPilot.

The thing you want at 2am when an automation silently did not run. Every event,
workflow run and webhook send lands here with a timestamp and enough
context to see what happened.

Deliberately a bounded ring buffer in memory, not a table: this is operational
telemetry for the last few hundred things that happened, and it should not grow
the SQLite file forever. Restarting the service clears it, which is the right
trade for a local-first tool.
"""

from __future__ import annotations

import time
from collections import deque
from typing import Any, Iterable
from uuid import uuid4

MAX_ENTRIES = 500

# Severity ordering for filtering. "info" is normal traffic, "warn" is something
# that degraded, "error" is something that failed.
LEVELS = ("info", "warn", "error")


class ActivityLog:
    def __init__(self, max_entries: int = MAX_ENTRIES):
        self._entries: deque[dict[str, Any]] = deque(maxlen=max_entries)
        self._sequence = 0

    def record(
        self,
        kind: str,
        message: str,
        *,
        level: str = "info",
        device_id: str | None = None,
        device_name: str | None = None,
        detail: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self._sequence += 1
        entry = {
            "id": str(uuid4()),
            "seq": self._sequence,
            "at": time.time(),
            "kind": kind,
            "level": level if level in LEVELS else "info",
            "message": message,
            "device_id": device_id,
            "device_name": device_name,
            "detail": detail or {},
        }
        self._entries.append(entry)
        return entry

    def recent(
        self,
        limit: int = 100,
        *,
        level: str | None = None,
        kind: str | None = None,
        device_id: str | None = None,
        since: float | None = None,
    ) -> list[dict[str, Any]]:
        """Newest first, filtered."""
        items: Iterable[dict[str, Any]] = reversed(self._entries)
        result: list[dict[str, Any]] = []
        for entry in items:
            if level and entry["level"] != level:
                continue
            if kind and entry["kind"] != kind:
                continue
            if device_id and entry["device_id"] != device_id:
                continue
            if since is not None and entry["at"] < since:
                continue
            result.append(entry)
            if len(result) >= max(1, min(limit, MAX_ENTRIES)):
                break
        return result

    def clear(self) -> None:
        self._entries.clear()

    def __len__(self) -> int:
        return len(self._entries)


activity = ActivityLog()
