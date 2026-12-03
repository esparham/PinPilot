"""Bounded application diagnostics for authenticated administrators."""

import logging
import os
import re
import shutil
from collections import deque
from itertools import count
from uuid import uuid4

from fastapi import APIRouter, Depends, Query

from backend.auth import require_user

router = APIRouter(prefix="/api/diagnostics", dependencies=[Depends(require_user)])
entries = deque(maxlen=500)
sequence = count(1)
instance = uuid4().hex
_credentials = re.compile(
    r"""(?im)(\b(?:(?:proxy[-_])?authorization|cookie|set[-_]cookie|password|passwd|(?:x[-_]pinpilot[-_])?secret|(?:access[-_])?token|api[-_ ]?key(?:[-_]value)?)["']?\s*[:=]\s*).*$"""
)
_urls = re.compile(r"(?i)(https?://)(?:[^\s/@]+@)?([^\s/?#]+)[^\s]*")


def scrub(text):
    return _urls.sub(r"\1\2/[redacted]", _credentials.sub(r"\1[redacted]", text))


class DiagnosticHandler(logging.Handler):
    def emit(self, record):
        if not record.name.startswith("backend."):
            return
        message = scrub(record.getMessage())[:2000]
        traceback = ""
        if record.exc_info:
            traceback = scrub(logging.Formatter().formatException(record.exc_info))[:6000]
        entries.append({"id": next(sequence), "at": record.created, "level": record.levelname,
                        "logger": record.name, "message": message, "traceback": traceback})


@router.get("/logs")
def logs(limit: int = Query(500, ge=1, le=500), after: int = Query(0, ge=0), stream: str = ""):
    snapshot = list(entries.copy())
    if stream == instance and after:
        snapshot = [entry for entry in snapshot if entry["id"] > after]
    return {"stream": instance, "entries": snapshot[-limit:]}


@router.get("/runtimes")
def runtimes():
    result = {"quickjs": "available"}
    for runtime in ("node", "python"):
        enabled = os.getenv(f"PINPILOT_ENABLE_{runtime.upper()}_SCRIPTS") == "1"
        result[runtime] = "available" if enabled else "disabled"
    if result["node"] == "available" and not shutil.which("node"):
        result["node"] = "unavailable"
    return result
