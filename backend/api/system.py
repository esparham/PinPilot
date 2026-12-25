"""System API routes."""

from __future__ import annotations

import asyncio
import json
import shutil
import time
from pathlib import Path
from typing import Any
from fastapi import Depends, HTTPException, Request
from backend.security.auth import require_user
from backend.runtime.activity import activity
from backend.runtime.errors import error_message
from backend.devices.board import i2c_header_routes
from backend.devices.board_data import BOARD_MODELS
from backend.plugins import device_catalog
from backend.storage.projects import ImportRequest, export_project, import_project, preview_project
from fastapi import APIRouter
from backend.runtime import service
from backend.api.models import BoardSelection
from backend.storage.db import get_db_path

router = APIRouter()
router.add_api_route("/api/project/export", export_project, methods=["GET"], dependencies=[Depends(require_user)])


@router.get("/api/diagnostics/mqtt", dependencies=[Depends(require_user)])
def mqtt_status():
    return {"status": service.mqtt.status, "error": service.mqtt.error}


@router.post("/api/project/preview", dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def project_preview(payload: ImportRequest):
    return await asyncio.to_thread(preview_project, payload, service.manager)


@router.post("/api/project/import", dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def project_import(payload: ImportRequest):
    try:
        return await asyncio.to_thread(import_project, payload, service.manager, service.workflows, service.button_callback)
    except (ValueError, OSError, ImportError, RuntimeError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/api/health")
async def health(request: Request) -> dict[str, str | bool]:
    return {"status": "ok", "gpio_mode": "mock" if service.manager.mock else "real", "version": request.app.version}


def _cpu_times() -> tuple[int, int]:
    fields = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    return sum(fields), fields[3] + fields[4]


@router.get("/api/system/overview", dependencies=[Depends(require_user)])
def system_overview(request: Request) -> dict[str, Any]:
    """Host resource usage. Unavailable readings remain null on unsupported hosts."""
    result = dict(version=request.app.version, mqtt_status=service.mqtt.status,
                  cpu_percent=None, memory_percent=None, disk_percent=None,
                  temperature_c=None, uptime_seconds=None)
    try:
        total_before, idle_before = _cpu_times()
        time.sleep(0.1)
        total, idle = _cpu_times()
        if total > total_before:
            result["cpu_percent"] = round(100 * (1 - (idle - idle_before) / (total - total_before)), 1)
    except (OSError, ValueError, IndexError):
        pass
    try:
        memory = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
        total = int(memory["MemTotal"].split()[0])
        available = int(memory["MemAvailable"].split()[0])
        if total:
            result["memory_percent"] = round(100 * (1 - available / total), 1)
    except (OSError, ValueError, KeyError, IndexError):
        pass
    try:
        disk = shutil.disk_usage(get_db_path().parent)
        result["disk_percent"] = round(100 * disk.used / disk.total, 1)
    except (OSError, ZeroDivisionError):
        pass
    try:
        result["uptime_seconds"] = int(float(Path("/proc/uptime").read_text().split()[0]))
    except (OSError, ValueError, IndexError):
        pass
    for zone in sorted(Path("/sys/class/thermal").glob("thermal_zone*")):
        try:
            if any(name in (zone / "type").read_text().lower() for name in ("cpu", "package", "soc")):
                result["temperature_c"] = round(int((zone / "temp").read_text()) / 1000, 1)
                break
        except (OSError, ValueError):
            continue
    return result


@router.get("/api/board", dependencies=[Depends(require_user)])
async def get_board() -> dict[str, Any]:
    board = service.manager.board
    routes = await asyncio.to_thread(i2c_header_routes, board, mock=service.manager.mock)
    return {**board, "i2c_routes": routes, "gpio_mode": "mock" if service.manager.mock else "real",
            "models": [{"model": k, "name": v[0]} for k, v in BOARD_MODELS.items()], "devices": device_catalog()}


@router.get("/api/board/pin-state", dependencies=[Depends(require_user)])
async def board_pin_state(device_id: str | None = None):
    try:
        return await asyncio.to_thread(service.manager.pin_states, device_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=error_message(exc)) from exc


@router.put("/api/board", dependencies=[Depends(require_user)])
async def select_board(payload: BoardSelection) -> dict[str, Any]:
    configured_gpio = any(json.loads(row["config_json"] or "{}").get("pins") or json.loads(row["config_json"] or "{}").get("pin") is not None for row in service.stored_devices())
    if configured_gpio or service.manager.has_physical_devices():
        raise HTTPException(status_code=409, detail="Remove configured devices before changing the board profile")
    try: board = service.manager.set_board(payload.model)
    except RuntimeError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc
    service.set_setting("board_model", payload.model)
    return board


@router.get("/api/activity", dependencies=[Depends(require_user)])
async def list_activity(limit: int = 100, level: str | None = None, kind: str | None = None, device_id: str | None = None) -> list[dict[str, Any]]:
    """Recent operational events, newest first."""
    return activity.recent(limit=limit, level=level, kind=kind, device_id=device_id)
