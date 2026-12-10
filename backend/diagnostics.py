"""Bounded application diagnostics for authenticated administrators."""

import asyncio
import logging
import os
import re
import shutil
import sqlite3
import time
from collections import deque
from contextlib import closing
from threading import Lock
from uuid import uuid4

from fastapi import APIRouter, Depends, Query

from backend.auth import require_user
from backend.db import connect

router = APIRouter(prefix="/api/diagnostics", dependencies=[Depends(require_user)])
MAX_ENTRIES = 5000
RETENTION_SECONDS = 7 * 86400
pending = deque(maxlen=MAX_ENTRIES)
pending_lock = Lock()
storage_logger = logging.getLogger("pinpilot.diagnostics")
write_failed = False
instance = uuid4().hex
_credentials = re.compile(
    r"""(?im)(\b(?:(?:proxy[-_])?authorization|cookie|set[-_]cookie|password|passwd|(?:x[-_]pinpilot[-_])?secret|(?:access[-_])?token|api[-_ ]?key(?:[-_]value)?)["']?\s*[:=]\s*).*$"""
)
_urls = re.compile(r"(?i)(https?://)(?:[^\s/@]+@)?([^\s/?#]+)[^\s]*")


def scrub(text):
    return _urls.sub(r"\1\2/[redacted]", _credentials.sub(r"\1[redacted]", text))


def record_log(*, at, level, logger, message, traceback=""):
    message = scrub(message)[:2000]
    traceback = scrub(traceback)[:6000]
    with pending_lock:
        pending.append((at, level[:32], logger[:256], message, traceback))


def flush_logs(*, cleanup=False):
    global write_failed
    with pending_lock:
        if not pending and not cleanup:
            return True
        batch = list(pending)
        pending.clear()
    try:
        with closing(connect()) as db, db:
            db.executemany(
                "INSERT INTO diagnostic_logs (at, level, logger, message, traceback) VALUES (?, ?, ?, ?, ?)",
                batch,
            )
            db.execute("DELETE FROM diagnostic_logs WHERE at < ?", (time.time() - RETENTION_SECONDS,))
            db.execute("""DELETE FROM diagnostic_logs WHERE id <= (
                SELECT id FROM diagnostic_logs ORDER BY id DESC LIMIT 1 OFFSET ?
            )""", (MAX_ENTRIES,))
    except (OSError, sqlite3.Error):
        with pending_lock:
            # Keep newer queued records when an outage fills the buffer.
            remaining = MAX_ENTRIES - len(pending)
            if remaining:
                pending.extendleft(reversed(batch[-remaining:]))
        if not write_failed:
            storage_logger.exception("Could not save diagnostics logs")
        write_failed = True
        return False
    write_failed = False
    return True


async def persist_logs(stopping: asyncio.Event):
    last_cleanup = None
    while not stopping.is_set():
        minute = int(time.time() // 60)
        if await asyncio.to_thread(flush_logs, cleanup=minute != last_cleanup):
            last_cleanup = minute
        try:
            await asyncio.wait_for(stopping.wait(), timeout=1)
        except asyncio.TimeoutError:
            pass


class DiagnosticHandler(logging.Handler):
    def emit(self, record):
        if not record.name.startswith("backend."):
            return
        traceback = logging.Formatter().formatException(record.exc_info) if record.exc_info else ""
        record_log(at=record.created, level=record.levelname, logger=record.name,
                   message=record.getMessage(), traceback=traceback)


@router.get("/logs")
def logs(limit: int = Query(500, ge=1, le=500), after: int = Query(0, ge=0, le=2**63 - 1),
         stream: str = "", before: int | None = Query(None, ge=1, le=2**63 - 1)):
    cutoff = time.time() - RETENTION_SECONDS
    if before is not None and stream in ("", instance):
        id_filter, cursor = "id < ?", before
    else:
        id_filter, cursor = "id > ?", after if stream == instance else 0
    with closing(connect()) as db, db:
        db.execute("BEGIN")
        rows = db.execute(f"""SELECT id, at, level, logger, message, traceback
                             FROM diagnostic_logs WHERE at >= ? AND {id_filter}
                             ORDER BY id DESC LIMIT ?""", (cutoff, cursor, limit)).fetchall()
        oldest = db.execute("SELECT MIN(id) FROM diagnostic_logs WHERE at >= ?", (cutoff,)).fetchone()[0]
    return {"stream": instance, "entries": [dict(row) for row in reversed(rows)],
            "oldest_id": oldest, "retained_since": cutoff}


@router.get("/runtimes")
def runtimes():
    result = {"quickjs": "available"}
    for runtime in ("node", "python"):
        enabled = os.getenv(f"PINPILOT_ENABLE_{runtime.upper()}_SCRIPTS") == "1"
        result[runtime] = "available" if enabled else "disabled"
    if result["node"] == "available" and not shutil.which("node"):
        result["node"] = "unavailable"
    return result
