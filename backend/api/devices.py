"""Devices API routes."""

from __future__ import annotations

from backend.sql import statement
import asyncio
import logging
import json
from contextlib import closing
from typing import Any
from uuid import uuid4
from fastapi import Depends, HTTPException
from backend.security.auth import require_user
from backend.storage.db import connect, device_name_keys
from backend.runtime.diagnostics import scrub
from backend.runtime.errors import error_message
from backend.plugins import device_catalog
from backend.plugins import v2
from fastapi import APIRouter
from backend.runtime import service
from backend.api.models import BusTransaction, DeviceAction, DeviceCommand, DeviceConfig, DeviceCreate

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/api/devices", dependencies=[Depends(require_user)])
async def devices() -> list[dict[str, Any]]:
    return await asyncio.to_thread(service.device_listing)


def checked_device_name(db, name, existing=None):
    name = name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Enter a device or data source name.")
    key = name.lower()
    if existing is not None and key == existing["name"].strip().lower():
        return name
    if key in device_name_keys(db):
        raise HTTPException(status_code=409, detail="A device or data source already uses this name.")
    return name


@router.post("/api/devices", status_code=201, dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def create_device(payload: DeviceCreate) -> dict[str, Any]:
    catalog = {device["kind"]: device for device in device_catalog()}
    if payload.kind not in catalog: raise HTTPException(status_code=400, detail="Unsupported device kind")
    pins = list(payload.pins) if payload.pins is not None else ([payload.pin] if payload.pin is not None else [])
    if len(pins) != (0 if payload.connection else catalog[payload.kind]["pins"]):
        raise HTTPException(status_code=422, detail=f"{payload.kind} requires {catalog[payload.kind]['pins']} pin(s)")
    options = v2.configuration_options(payload.kind, payload.options)
    package = v2.KINDS.get(payload.kind)
    with closing(connect()) as db:
        name = checked_device_name(db, payload.name)
        if payload.copy_source_id:
            if not payload.workflow_only:
                raise HTTPException(status_code=422, detail="A source copy must be workflow-local.")
            source = db.execute(statement("api_devices.create_device_select"), (payload.copy_source_id,)).fetchone()
            if not source or source["kind"] != payload.kind:
                raise HTTPException(status_code=422, detail="The original source is unavailable or has changed type.")
            saved = json.loads(source["config_json"]).get("options", {})
            if package:
                options = v2.merge_options(package.public_schema(payload.kind), saved, options)
    device_id = str(uuid4())
    config = {"pins": pins, "options": options}
    if payload.workflow_only: config["workflow_only"] = True
    if payload.connection: config["connection"] = payload.connection.model_dump()
    if pins: config["pin"] = pins[0]
    cb = lambda event: service.button_callback(device_id, event)
    try:
        state = await asyncio.to_thread(service.manager.add_device, device_id, payload.kind, config, cb)
        with connect() as db:
            db.execute(statement("api_devices.create_device_insert"), (device_id, name, payload.kind, json.dumps(config), json.dumps(state)))
    except (ValueError, OSError, ImportError, RuntimeError, TypeError, KeyError) as exc:
        detail = v2.redact(package.public_schema(payload.kind), options, error_message(exc)) if package else error_message(exc)
        logger.warning("Could not add device %r (%s): %s", name, payload.kind, scrub(detail))
        await asyncio.to_thread(service.manager.remove, device_id)
        raise HTTPException(status_code=409, detail=detail) from exc
    state.update(name=name, workflow_only=config.get("workflow_only", False))
    await service.sio.emit("device_state", {"device": state})
    return state


@router.post("/api/devices/result-viewer", dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def ensure_result_viewer() -> dict[str, Any]:
    devices = await asyncio.to_thread(service.device_listing)
    viewer = next((device for device in devices if device["kind"] == "result_viewer" and device["available"]), None)
    if viewer is not None:
        return viewer
    return await create_device(DeviceCreate(name="Result Viewer", kind="result_viewer", workflow_only=True))


@router.put("/api/devices/{device_id}", dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def update_device(device_id: str, payload: DeviceConfig) -> dict[str, Any]:
    catalog = {device["kind"]: device for device in device_catalog()}
    if payload.kind not in catalog:
        raise HTTPException(status_code=400, detail="Unsupported device kind")
    pins = list(payload.pins) if payload.pins is not None else ([payload.pin] if payload.pin is not None else [])
    if len(pins) != (0 if payload.connection else catalog[payload.kind]["pins"]):
        raise HTTPException(status_code=422, detail=f"{payload.kind} requires {catalog[payload.kind]['pins']} pin(s)")
    with closing(connect()) as db:
        row = db.execute(statement("api_devices.update_device_select"), (device_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Device not found")
        name = checked_device_name(db, payload.name, row)

    if row["kind"] != payload.kind:
        service.require_disconnected(device_id)
    old_config = json.loads(row["config_json"] or "{}")
    config = {"pins": pins, "options": v2.configuration_options(payload.kind, payload.options)}
    if old_config.get("workflow_only"): config["workflow_only"] = True
    if payload.connection: config["connection"] = payload.connection.model_dump()
    if pins: config["pin"] = pins[0]
    package = v2.KINDS.get(payload.kind)
    if package and row["kind"] == payload.kind:
        config["options"] = v2.merge_options(package.public_schema(payload.kind), old_config.get("options", {}), config["options"])
    try:
        if package:
            await asyncio.to_thread(package.resolve, payload.kind, config["options"])
    except (ValueError, RuntimeError, TypeError, KeyError) as exc:
        detail = v2.redact(package.public_schema(payload.kind), config["options"], error_message(exc)) if package else error_message(exc)
        logger.warning("Could not configure device %r (%s): %s", name, payload.kind, scrub(detail))
        raise HTTPException(status_code=422, detail=detail) from exc
    callback = lambda event: service.button_callback(device_id, event)
    try:
        previous_definition = service.manager.definition(device_id)
    except KeyError:
        previous_definition = None
    try:
        state = await asyncio.to_thread(service.manager.add_device, device_id, payload.kind, config, callback)
    except (ValueError, OSError, ImportError, RuntimeError, TypeError, KeyError) as exc:
        logger.warning("Could not update device %r (%s): %s", name, payload.kind, scrub(error_message(exc)))
        try:
            try:
                unchanged = previous_definition is not None and service.manager.definition(device_id) is previous_definition
            except KeyError:
                unchanged = False
            if not unchanged:
                await asyncio.to_thread(service.manager.add_device, device_id, row["kind"], old_config, callback)
            service.restore_errors.pop(device_id, None)
        except Exception as restore_exc:
            service.restore_errors[device_id] = error_message(restore_exc)
            logger.exception("Could not restore device %s after failed edit", device_id)
        raise HTTPException(status_code=409, detail=error_message(exc)) from exc

    with connect() as db:
        db.execute(statement("api_devices.update_device_update"), (name, payload.kind, json.dumps(config), json.dumps(state), device_id))
    service.restore_errors.pop(device_id, None)
    state.update(name=name, workflow_only=config.get("workflow_only", False))
    await service.sio.emit("device_state", {"device": state})
    return state


@router.delete("/api/devices/{device_id}", status_code=204, dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def delete_device(device_id: str) -> None:
    service.require_disconnected(device_id)
    with connect() as db:
        from backend.automation.state_machines import machine_device_ids
        if device_id in machine_device_ids(db):
            raise HTTPException(409, "Device is used by a state machine")
        cursor = db.execute(statement("api_devices.delete_device_delete"), (device_id,))
    if cursor.rowcount == 0: raise HTTPException(status_code=404, detail="Device not found")
    await service.detach_device(device_id)


@router.post("/api/devices/{device_id}/output", dependencies=[Depends(require_user)])
async def control_output(device_id: str, command: DeviceCommand) -> dict[str, Any]:
    value = command.value
    try:
        kind = service.manager.definition(device_id).kind
        if kind in {"servo", "angular_servo"}:
            action, inputs = "set_position", {"position": float(value)}
        elif kind == "rgb_led" and not isinstance(value, bool):
            action, inputs = "_rgb", {"value": value}
        elif kind == "led" and isinstance(value, (float, int)) and not isinstance(value, bool):
            action, inputs = "set_brightness", {"brightness": float(value)}
        elif kind in {"motor", "robot"}:
            action, inputs = (value if isinstance(value, str) else "forward" if value else "stop"), {}
        elif kind == "led_char_display" and isinstance(value, str):
            action, inputs = "write_text", {"text": value}
        else:
            action, inputs = ("on" if value else "off"), {}
        state, _, _ = await service.run_device_action(device_id, action, inputs)
        return state
    except (KeyError, StopIteration, TypeError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=404, detail=error_message(exc)) from exc


@router.post("/api/devices/{device_id}/actions", dependencies=[Depends(require_user)])
async def execute_device_action(device_id: str, command: DeviceAction) -> dict[str, Any]:
    try:
        state, result, spec = await service.run_device_action(device_id, command.action, command.parameters, manual=True)
    except (KeyError, StopIteration) as exc:
        raise HTTPException(status_code=404, detail=error_message(exc)) from exc
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        service.log_activity("action", f"{command.action} failed: {exc}", level="error", device_id=device_id)
        raise HTTPException(status_code=422, detail=error_message(exc)) from exc
    return {**state, "action_result": result, "execution_output": service.action_output(state, result, spec)}


@router.post("/api/devices/{device_id}/simulate", dependencies=[Depends(require_user)])
async def simulate_button(device_id: str, command: DeviceCommand) -> dict[str, Any]:
    try:
        state, _, _ = await service.run_device_action(device_id, "_simulate", {"pressed": bool(command.value)})
        return state
    except (RuntimeError, ValueError) as exc: raise HTTPException(status_code=400, detail=error_message(exc)) from exc
    except KeyError as exc: raise HTTPException(status_code=404, detail=error_message(exc)) from exc


@router.post("/api/devices/{device_id}/transaction", dependencies=[Depends(require_user)])
async def bus_transaction(device_id: str, command: BusTransaction) -> dict[str, Any]:
    try:
        definition = service.manager.definition(device_id)
        if definition.bundled:
            names = {"read": "read_register", "write": "write_register", "transfer": "transfer_register"}
            params = {"register": command.register_address}
            if command.operation == "read":
                params["length"] = command.length
            elif command.operation == "write" and command.value is None:
                raise ValueError("A value is required to write a register")
            elif command.value is not None:
                params["value"] = command.value
            state = await execute_device_action(device_id, DeviceAction(action=names[command.operation], parameters=params))
            result = state["action_result"]
            return {"result": result.get("data", result)}
        result = await asyncio.to_thread(service.manager.bus_transaction, device_id, command.operation, command.register_address, command.value, command.length)
        return {"result": result}
    except (ValueError, KeyError, OSError, ImportError) as exc: raise HTTPException(status_code=400, detail=error_message(exc)) from exc
