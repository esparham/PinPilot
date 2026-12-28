"""System API routes."""

from __future__ import annotations

import asyncio
import json
import shutil
import time
from pathlib import Path
from typing import Any
from fastapi import Depends, HTTPException, Request, Response
from cryptography.fernet import InvalidToken
from backend.security.auth import require_user
from backend.runtime.activity import activity
from backend.runtime.errors import error_message
from backend.devices.board import i2c_header_routes
from backend.devices.board_data import BOARD_MODELS
from backend.plugins import device_catalog
from backend.storage.projects import ImportRequest, export_project, import_project, preview_project
from fastapi import APIRouter
from backend.runtime import service
from backend.runtime.mqtt_bridge import test_connection
from backend.runtime.mqtt_settings import SETTING as MQTT_SETTING, MqttCredentialError, MqttSettings, encode_settings, host_settings, stored_settings
from backend.api.models import BoardSelection
from backend.storage.db import get_db_path

router = APIRouter()
router.add_api_route("/api/project/export", export_project, methods=["GET"], dependencies=[Depends(require_user)])
mqtt_settings_lock = asyncio.Lock()
mqtt_test_lock = asyncio.Lock()


@router.get("/api/diagnostics/mqtt", dependencies=[Depends(require_user)])
def mqtt_status():
    return {"status": service.mqtt.status, "error": service.mqtt.error}


def mqtt_settings():
    raw = service.get_setting(MQTT_SETTING)
    if raw:
        data = json.loads(raw)
        has_password = bool(data.pop("encrypted_password", None))
        config = MqttSettings.model_validate(data)
    else:
        try:
            config = host_settings()
        except ValueError:
            config = MqttSettings()
        has_password = False
    return {
        **config.model_dump(exclude={"password"}),
        "source": "app" if raw else "host" if config.enabled else "default",
        "has_password": has_password,
    }


@router.get("/api/settings/workflow-mqtt", dependencies=[Depends(require_user)])
async def get_mqtt_settings(response: Response):
    response.headers["Cache-Control"] = "no-store"
    return mqtt_settings()


async def read_mqtt_settings(request: Request):
    try:
        config = MqttSettings.model_validate(await request.json())
    except ValueError:
        raise HTTPException(422, "Check the broker host, port, and credentials.") from None
    if config.password_credential_id or config.password is not None:
        return config
    if raw := service.get_setting(MQTT_SETTING):
        saved = json.loads(raw)
        previous = MqttSettings.model_validate(saved)
        if config.endpoint == previous.endpoint and saved.get("encrypted_password"):
            try:
                config.password = stored_settings(raw).password
            except (InvalidToken, OSError):
                raise HTTPException(422, "Replace the saved MQTT password in Settings.") from None
    else:
        try:
            previous = host_settings()
        except ValueError:
            return config
        if config.endpoint == previous.endpoint:
            config.password = previous.password
    return config


@router.post("/api/settings/workflow-mqtt/test", dependencies=[Depends(require_user)])
async def test_mqtt_settings(request: Request):
    if mqtt_test_lock.locked():
        raise HTTPException(409, "A connection test is already running.")
    async with mqtt_test_lock:
        config = await read_mqtt_settings(request)
        if not config.enabled:
            raise HTTPException(422, "Enable workflow MQTT and enter a broker host to test.")
        try:
            failure = await asyncio.to_thread(test_connection, config)
        except MqttCredentialError as exc:
            failure = str(exc)
        except TimeoutError:
            failure = "Connection timed out."
        except OSError as exc:
            failure = exc.strerror or "Could not reach the MQTT broker."
        except (ImportError, ValueError, RuntimeError):
            failure = "Could not start the MQTT client."
        return {"ok": failure is None, "error": failure}


@router.put("/api/settings/workflow-mqtt", dependencies=[Depends(require_user)])
async def save_mqtt_settings(request: Request):
    async with mqtt_settings_lock:
        config = await read_mqtt_settings(request)
        if config.enabled and config.password_credential_id:
            try:
                config.password_value()
            except MqttCredentialError as exc:
                raise HTTPException(422, str(exc)) from None
        service.set_setting(MQTT_SETTING, encode_settings(config))
        await service.mqtt.close()
        service.start_workflow_mqtt()
        return mqtt_settings()


@router.delete("/api/settings/workflow-mqtt", dependencies=[Depends(require_user)])
async def reset_mqtt_settings():
    async with mqtt_settings_lock:
        service.set_setting(MQTT_SETTING, "")
        await service.mqtt.close()
        service.start_workflow_mqtt()
        return mqtt_settings()


@router.post("/api/project/preview", dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def project_preview(payload: ImportRequest):
    return await asyncio.to_thread(preview_project, payload, service.manager, service.workflows)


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
