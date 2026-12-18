"""System API routes."""

from __future__ import annotations

import asyncio
import json
from typing import Any
from fastapi import Depends, HTTPException, Request
from backend.security.auth import require_user
from backend.runtime.activity import activity
from backend.devices.board import i2c_header_routes
from backend.devices.board_data import BOARD_MODELS
from backend.plugins import device_catalog
from backend.storage.projects import ImportRequest, export_project, import_project, preview_project
from fastapi import APIRouter
from backend.runtime import service
from backend.api.models import BoardSelection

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


@router.get("/api/board", dependencies=[Depends(require_user)])
async def get_board() -> dict[str, Any]:
    board = service.manager.board
    routes = await asyncio.to_thread(i2c_header_routes, board, mock=service.manager.mock)
    return {**board, "i2c_routes": routes, "gpio_mode": "mock" if service.manager.mock else "real",
            "models": [{"model": k, "name": v[0]} for k, v in BOARD_MODELS.items()], "devices": device_catalog()}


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
