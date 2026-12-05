"""PinPilot API, GPIO event engine, and Socket.IO ASGI service."""

from __future__ import annotations

import asyncio
import zipfile
import json
import hmac
import logging
import os
import sqlite3
import time
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Any
from uuid import uuid4

import socketio
from fastapi import Cookie, Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.auth import (
    COOKIE_NAME, MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, SESSION_SECONDS, USERNAME_PATTERN,
    create_first_admin, create_session, hash_password, require_user, revoke_session, secret_key, session_user,
    socket_is_authenticated, verify_password, web_setup_enabled,
)
from backend.activity import activity
from backend.board import BOARD_MODELS, board_info
from backend.db import connect, device_name_keys, initialize_database
from backend.diagnostics import DiagnosticHandler, router as diagnostics_router, scrub
from backend.hardware import HardwareManager, extract_published_ports
from backend.plugins import configured_outputs, device_catalog, get_device_definition, install_plugin_file, plugin_errors, plugin_summaries, remove_plugin_file, reset_device_metadata, update_device_metadata
from backend.plugins import check_package, package_directory, refresh_plugins
from backend.plugins import v2
from backend.plugins.base import VALUE_CHANGED, DeviceDirection
from backend.plugins.response_map import MappingError, build_ports, run_js_transform
from backend.plugins.sdk import PUBLISHED_READING, script_output
from backend.workflows import MAX_BYTES, WEBHOOK_SEND, WEBHOOK_TRIGGER, Workflows, recorded, redact as redact_workflow_data
from backend.plugins.data_sources.http_json.request import request_sample
from backend.credentials import router as credentials_router
from backend.timed_triggers import TimedTriggers
from backend.sensor_history import RECORD, SensorHistory
from backend.mqtt_bridge import MQTT_PUBLISH, MqttBridge
from backend.projects import ImportRequest, export_project, import_project, preview_project

logging.basicConfig(level=os.getenv("PINPILOT_LOG_LEVEL", "INFO"))
logging.getLogger().addHandler(DiagnosticHandler())
logger = logging.getLogger(__name__)
manager = HardwareManager()
sensor_history = SensorHistory(lambda device_id: manager.definition(device_id), lambda device_id: manager.describe(device_id))
mqtt = MqttBridge()
configured_origins = os.getenv("PINPILOT_CORS_ORIGINS")
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins=configured_origins.split(",") if configured_origins else None)
login_attempts: dict[str, list[float]] = {}
restore_errors: dict[str, str] = {}
package_lock = asyncio.Lock()
action_queues: dict[str, asyncio.Lock] = {}
action_counts: dict[str, int] = {}
pending_events = 0


def stored_devices() -> list[dict[str, Any]]:
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM devices WHERE enabled=1 ORDER BY created_at").fetchall()]


def get_setting(key: str) -> str | None:
    with connect() as db:
        row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else None


def set_setting(key: str, value: str) -> None:
    with connect() as db:
        db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))


def device_listing() -> list[dict[str, Any]]:
    active = {item["id"]: item for item in manager.list_devices()}
    result = []
    for row in stored_devices():
        state = active.get(row["id"])
        if state is None:
            state = json.loads(row["state_json"] or "{}")
            state.update(id=row["id"], kind=row["kind"], available=False, error=restore_errors.get(row["id"], "Device is not active"))
        else:
            state.setdefault("available", True)
        config = json.loads(row["config_json"] or "{}")
        options = v2.configuration_options(row["kind"], config.get("options", {}))
        try:
            direction = get_device_definition(row["kind"]).direction
        except ValueError:
            direction = state.get("direction")
        # A source's mapped fields are ports, but they only exist once the device
        # is configured. Ship them with the listing so the automation builder can
        # offer them without a second round trip.
        package = v2.KINDS.get(row["kind"])
        result.append({**state, "name": row["name"], "direction": direction,
                       "workflow_only": config.get("workflow_only", False),
                       "options": v2.public_options(package.public_schema(row["kind"]), options) if package else options,
                       "configured_outputs": state.get("configured_outputs", configured_outputs(row["kind"], options))})
    return result


async def device_mutation():
    async with package_lock:
        yield


def require_options(kind: str, options: dict[str, Any]) -> None:
    """Reject a save that leaves a declared ``required`` option empty.

    ``required`` was declared in the schema but never enforced, so a plugin could
    be saved with the one input it needs left blank and only fail later, at
    runtime, with no pointer back to the form.
    """
    definition = get_device_definition(kind)
    if definition.protocol == 2:
        return
    for field in definition.options_schema:
        if not field.get("required"):
            continue
        value = options.get(field.get("name"))
        empty = value is None or (isinstance(value, str) and not value.strip()) or value == []
        if empty:
            raise ValueError(f"{field.get('label') or field.get('name')} is required")


def button_callback(device_id: str, event: str):
    def callback(*args: Any, **kwargs: Any) -> None:
        loop = getattr(sio, "_pinpilot_loop", None)
        if loop and loop.is_running():
            if event == "__worker_stopped":
                loop.call_soon_threadsafe(report_worker_stop, device_id)
                return
            if kwargs.pop("_pinpilot_draft", False) or v2.DRAFT_ACTION.get():
                return
            if event == PUBLISHED_READING and kwargs.pop("_pinpilot_history", False):
                loop.call_soon_threadsafe(record_published_reading, device_id, args[0], time.time())
                return
            chain, path = kwargs.pop("_pinpilot_trace", v2.ACTION_TRACE.get())
            payload: dict[str, Any] = dict(kwargs)
            if len(args) == 1 and isinstance(args[0], dict): payload.update(args[0])
            elif len(args) == 1 and isinstance(args[0], (str, int, float, bool, type(None))): payload["value"] = args[0]
            loop.call_soon_threadsafe(enqueue_event, device_id, event, payload, chain, path)
    return callback


def record_published_reading(device_id, readings, at):
    try:
        sensor_history.publish(device_id, readings, at)
    except sqlite3.Error:
        logger.exception("Could not record published device reading for %s", device_id)


def report_worker_stop(device_id):
    log_activity("plugin", "Plugin worker stopped. PinPilot will reopen the instance.",
                 level="error", device_id=device_id)


@asynccontextmanager
async def action_slot(device_id):
    queued = action_counts.get(device_id, 0)
    if queued >= 64:
        raise RuntimeError("Device action queue full")
    action_counts[device_id] = queued + 1
    try:
        async with action_queues.setdefault(device_id, asyncio.Lock()):
            yield
    finally:
        remaining = action_counts[device_id] - 1
        if remaining:
            action_counts[device_id] = remaining
        else:
            action_counts.pop(device_id)
            action_queues.pop(device_id, None)


async def emit_activity(entry: dict[str, Any]) -> None:
    """Push an activity entry to connected clients."""
    try:
        await sio.emit("activity", entry)
    except Exception:  # noqa: BLE001 - telemetry must never break the event path
        logger.debug("Could not emit activity entry", exc_info=True)


def log_activity(
    kind: str,
    message: str,
    *,
    level: str = "info",
    device_id: str | None = None,
    device_name: str | None = None,
    detail: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Record an activity entry and schedule the socket broadcast."""
    entry = activity.record(
        kind, message, level=level, device_id=device_id, device_name=device_name,
        detail=detail,
    )
    loop = getattr(sio, "_pinpilot_loop", None)
    if loop and loop.is_running():
        asyncio.run_coroutine_threadsafe(emit_activity(entry), loop)
    return entry


def enqueue_event(device_id, event, payload, chain=None, path=()):
    global pending_events
    if pending_events >= 256:
        log_activity("event", "Event queue full", level="error", device_id=device_id)
        return
    pending_events += 1

    async def deliver():
        global pending_events
        try:
            await dispatch_event(device_id, event, payload, chain, path)
        finally:
            pending_events -= 1

    asyncio.create_task(deliver())


async def publish_action(device_id, action, state, chain=None, path=(), draft=False):
    result = state.pop("action_result", None)
    await sio.emit("device_state", {"device": state})
    if result is not None and not draft:
        try:
            definition = manager.definition(device_id)
        except KeyError:
            return result
        spec = next((item for item in definition.actions if item["name"] == action), {})
        if not spec.get("inspection_only"):
            workflow_only = {field["name"] for field in spec.get("result", []) if field.get("workflow_only")}
            event = {key: value for key, value in result.items() if key not in workflow_only}
            enqueue_event(device_id, f"completed_{action}", event, chain, path)
    return result


async def dispatch_event(device_id, event, payload=None, chain=None, path=()):
    try:
        state = manager.describe(device_id)
    except KeyError:
        return
    chain = chain or str(uuid4())
    payload = payload or {}
    state["name"] = next((d["name"] for d in stored_devices() if d["id"] == device_id), device_id)
    workflows.capture_event(device_id, event, payload)
    await sio.emit("device_event", {"device": state, "event": event, "payload": payload,
                                    "event_id": str(uuid4()), "chain_id": chain})
    await sio.emit("device_state", {"device": state})
    with connect() as db:
        published = workflows.triggered(db, device_id, event)

    await workflows.dispatch(published, payload, chain, path)


async def telemetry_loop(stopping: asyncio.Event) -> None:
    previous: dict[str, str] = {}
    triggers = TimedTriggers()
    while not stopping.is_set():
        devices = await asyncio.to_thread(manager.poll_due_devices)
        sensor_history.poll(devices, time.time())
        for row, payload in triggers.sensor_events(devices, time.monotonic()):
            asyncio.create_task(workflows.dispatch([row], payload, str(uuid4()), ()))
        for device in devices:
            fingerprint = json.dumps([device.get("ports", device.get("value")), device.get("sensor_error")], sort_keys=True, default=str)
            if previous.get(device["id"]) != fingerprint:
                changed = device["id"] in previous
                previous[device["id"]] = fingerprint
                await sio.emit("device_state", {"device": device})
                if changed and device.get("ports") and not device.get("definition"):
                    enqueue_event(device["id"], VALUE_CHANGED, device["ports"])
        await asyncio.sleep(0.2)


async def schedule_loop(stopping: asyncio.Event) -> None:
    triggers = TimedTriggers()
    while not stopping.is_set():
        mqtt.refresh()
        for row, payload in triggers.scheduled(time.time()):
            asyncio.create_task(workflows.dispatch([row], payload, str(uuid4()), ()))
        await asyncio.sleep(0.5)


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    board_model = get_setting("board_model")
    if board_model:
        manager.set_board(board_model)
    sio._pinpilot_loop = asyncio.get_running_loop()
    for row in stored_devices():
        config = json.loads(row["config_json"])
        try:
            kind = row["kind"]
            cb = lambda event, ident=row["id"]: button_callback(ident, event)
            await asyncio.to_thread(manager.add_device, row["id"], kind, config, cb)
        except Exception as exc:
            restore_errors[row["id"]] = str(exc)
            logger.exception("Could not restore device %s (%s)", row["name"], row["id"])
    stopping = asyncio.Event()
    mqtt.start(workflows.dispatch)
    poller = asyncio.create_task(telemetry_loop(stopping))
    scheduler = asyncio.create_task(schedule_loop(stopping))
    logger.info("PinPilot started; GPIO mode=%s, board=%s", "mock" if manager.mock else "real", manager.board["name"])
    try:
        yield
    finally:
        # Cancelling the task would leave an in-flight poll running in its thread.
        stopping.set()
        try:
            await asyncio.gather(poller, scheduler)
        finally:
            await asyncio.to_thread(mqtt.close)
            await asyncio.to_thread(manager.close)
            for package in set(v2.KINDS.values()):
                await asyncio.to_thread(package.close)


version_file = Path(__file__).with_name("VERSION")
api = FastAPI(
    title="PinPilot",
    version=version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else "0.2.0",
    lifespan=lifespan,
)
api.include_router(diagnostics_router)
api.include_router(credentials_router)
api.include_router(sensor_history.router)
api.add_api_route("/api/project/export", export_project, methods=["GET"], dependencies=[Depends(require_user)])


@api.get("/api/diagnostics/mqtt", dependencies=[Depends(require_user)])
def mqtt_status():
    return {"status": mqtt.status, "error": mqtt.error}


@api.post("/api/project/preview", dependencies=[Depends(require_user), Depends(device_mutation)])
async def project_preview(payload: ImportRequest):
    return await asyncio.to_thread(preview_project, payload, manager)


@api.post("/api/project/import", dependencies=[Depends(require_user), Depends(device_mutation)])
async def project_import(payload: ImportRequest):
    try:
        return await asyncio.to_thread(import_project, payload, manager, workflows, require_options, button_callback)
    except (ValueError, OSError, ImportError, RuntimeError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


api.add_middleware(CORSMiddleware, allow_origins=configured_origins.split(",") if configured_origins else ["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


class SetupPayload(BaseModel):
    username: str = Field(pattern=USERNAME_PATTERN)
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)


class LoginPayload(BaseModel):
    username: str
    password: str


class DeviceCreate(BaseModel):
    workflow_only: bool = False
    name: str = Field(min_length=1, max_length=100)
    kind: str
    pin: int | None = Field(default=None, ge=0, le=53)
    pins: list[int] | None = None
    options: dict[str, Any] = Field(default_factory=dict)


class HttpPreviewPayload(BaseModel):
    options: dict[str, Any]
    instance_id: str | None = None


class PackagePreviewPayload(HttpPreviewPayload):
    input: Any = None


class HttpResolvePayload(BaseModel):
    """Re-evaluate field mappings against a body the client already fetched."""

    options: dict[str, Any]
    data: Any = None


class SourcePreviewPayload(BaseModel):
    """Read one live sample from any virtual source plugin."""

    kind: str
    options: dict[str, Any] = Field(default_factory=dict)


class HttpTransformPayload(BaseModel):
    """Evaluate a custom JS transform against a response the user already fetched."""

    code: str = Field(default="", max_length=20_000)
    data: Any = None


class DeviceCommand(BaseModel):
    value: Any


class DeviceAction(BaseModel):
    action: str = Field(min_length=1, max_length=80)
    parameters: dict[str, Any] = Field(default_factory=dict)


class BoardSelection(BaseModel):
    model: str = Field(pattern="^(pi-zero|pi-zero-2|pi1-a|pi1-a-plus|pi1-b|pi1-b-plus|pi2-b|pi3-a-plus|pi3-b|pi3-b-plus|pi4-b|pi4-400|pi5)$")


class BusTransaction(BaseModel):
    operation: str = Field(pattern="^(read|write|transfer)$")
    register_address: int = Field(alias="register", ge=0, le=255)
    value: int | None = Field(default=None, ge=0, le=255)
    length: int = Field(default=1, ge=1, le=32)


class PluginInstallPayload(BaseModel):
    filename: str = Field(min_length=1, max_length=128, pattern="^[a-zA-Z0-9_. -]+\\.(py|json)$")
    source: str = Field(min_length=1)


class PluginMetadataPayload(BaseModel):
    options_schema: list[dict[str, Any]]
    pin_constraints: dict[str, Any]
    events: list[dict[str, Any]] | None = None
    actions: list[dict[str, Any]] | None = None
    outputs: list[dict[str, Any]] | None = None
    poll_interval_ms: int | None = Field(default=None, ge=100, le=3_600_000)


def resolve_action_parameters(action_spec: dict[str, Any], supplied: dict[str, Any]) -> dict[str, Any]:
    declared = action_spec.get("parameters", [])
    allowed = {field.get("name") for field in declared}
    if set(supplied) - allowed:
        raise ValueError("Action includes an undeclared parameter")
    values: dict[str, Any] = {}
    for field in declared:
        name, kind = field.get("name"), field.get("type", "text")
        if name in supplied:
            value = supplied[name]
        elif "default" in field:
            value = field["default"]
        else:
            raise ValueError(f"Action parameter '{name}' is required")
        if kind == "boolean" and not isinstance(value, bool):
            raise ValueError(f"Action parameter '{name}' must be a boolean")
        if kind == "text" and not isinstance(value, str):
            raise ValueError(f"Action parameter '{name}' must be text")
        if kind == "integer" and (not isinstance(value, int) or isinstance(value, bool)):
            raise ValueError(f"Action parameter '{name}' must be an integer")
        if kind == "number" and (not isinstance(value, (int, float)) or isinstance(value, bool)):
            raise ValueError(f"Action parameter '{name}' must be a number")
        if kind in {"integer", "number"}:
            if "min" in field and value < field["min"] or "max" in field and value > field["max"]:
                raise ValueError(f"Action parameter '{name}' is outside its allowed range")
        values[name] = value
    return values


@api.get("/api/health")
async def health() -> dict[str, str | bool]:
    return {"status": "ok", "gpio_mode": "mock" if manager.mock else "real", "version": api.version}


@api.get("/api/auth/session")
async def auth_session(response: Response, pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> dict[str, Any]:
    response.headers["Cache-Control"] = "no-store, private"
    response.headers["Vary"] = "Cookie"
    with connect() as db:
        row = db.execute("SELECT COUNT(*) AS n FROM users").fetchone()
    user = session_user(pinpilot_session)
    return {"setup_required": row["n"] == 0, "web_setup_enabled": web_setup_enabled(),
            "authenticated": user is not None, "user": user}


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(COOKIE_NAME, token, max_age=SESSION_SECONDS, httponly=True, secure=os.getenv("PINPILOT_COOKIE_SECURE", "0") == "1", samesite="lax", path="/")


@api.post("/api/auth/setup", status_code=201)
async def setup(payload: SetupPayload, response: Response) -> dict[str, Any]:
    if not web_setup_enabled():
        raise HTTPException(status_code=403, detail="Run sudo pinpilot admin init on the server to create the first administrator.")
    password_hash = hash_password(payload.password)
    user_id = create_first_admin(payload.username, password_hash)
    if user_id is None:
        raise HTTPException(status_code=409, detail="Initial setup is already complete")
    if token := create_session(user_id, password_hash):
        set_session_cookie(response, token)
    return {"id": user_id, "username": payload.username}


@api.post("/api/auth/login")
async def login(payload: LoginPayload, request: Request, response: Response) -> dict[str, Any]:
    host = request.client.host if request.client else "unknown"
    now = time.time()
    attempts = [item for item in login_attempts.get(host, []) if now - item < 300]
    if len(attempts) >= 12:
        raise HTTPException(status_code=429, detail="Too many login attempts; try again later")
    with connect() as db:
        user = db.execute("SELECT id,username,password_hash FROM users WHERE username=?", (payload.username,)).fetchone()
    if not user or not verify_password(payload.password, user["password_hash"]):
        attempts.append(now); login_attempts[host] = attempts
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    token = create_session(user["id"], user["password_hash"])
    if token is None:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    login_attempts.pop(host, None)
    set_session_cookie(response, token)
    return {"id": user["id"], "username": user["username"]}


@api.post("/api/auth/logout")
async def logout(response: Response, pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> dict[str, bool]:
    revoke_session(pinpilot_session)
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, samesite="lax", secure=os.getenv("PINPILOT_COOKIE_SECURE", "0") == "1")
    return {"ok": True}


@api.get("/api/board", dependencies=[Depends(require_user)])
async def get_board() -> dict[str, Any]:
    return {**manager.board, "gpio_mode": "mock" if manager.mock else "real", "models": [{"model": k, "name": v[0]} for k, v in BOARD_MODELS.items()], "devices": device_catalog()}


@api.get("/api/plugins", dependencies=[Depends(require_user)])
async def list_plugins() -> dict[str, Any]:
    return {"plugins": plugin_summaries(), "errors": plugin_errors()}


@api.post("/api/plugins", status_code=201, dependencies=[Depends(require_user)])
async def install_plugin(payload: PluginInstallPayload) -> dict[str, Any]:
    try:
        plugins = install_plugin_file(payload.filename, payload.source)
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Plugin could not be installed: {exc}") from exc
    return {"plugins": plugins, "errors": plugin_errors()}


@api.post("/api/plugin-packages", status_code=201, dependencies=[Depends(require_user)])
async def install_package(request: Request):
    archive = bytearray()
    async for chunk in request.stream():
        if len(archive) + len(chunk) > 10_000_000:
            raise HTTPException(status_code=413, detail="Package exceeds 10 MB")
        archive.extend(chunk)

    def activate(candidate, commit):
        previous = v2.PACKAGES.get(candidate.id)
        if not previous:
            commit()
            return
        rows = [row for row in stored_devices() if row["kind"] in previous.devices]
        for row in rows:
            kind = row["kind"]
            if kind not in candidate.devices:
                raise ValueError(f"Upgrade removes configured kind '{kind}'")
            options = json.loads(row["config_json"]).get("options", {})
            candidate.resolve(kind, options)
        opened = []
        try:
            for row in rows:
                manager.remove(row["id"])
            for row in rows:
                opened.append(row["id"])
                ident = row["id"]
                config = json.loads(row["config_json"])
                manager.add_device(ident, row["kind"], config, lambda event, ident=ident: button_callback(ident, event), candidate)
            commit()
        except Exception:
            candidate.close()
            for ident in opened:
                manager.remove(ident)
            for row in rows:
                ident = row["id"]
                try:
                    manager.add_device(ident, row["kind"], json.loads(row["config_json"]),
                                       lambda event, ident=ident: button_callback(ident, event), previous)
                except Exception as exc:
                    restore_errors[ident] = str(exc)
                    logger.exception("Could not restore device after failed upgrade")
            raise

    async with package_lock:
        try:
            package = await asyncio.to_thread(v2.install, package_directory(), archive, check_package, activate)
            previous = v2.PACKAGES.get(package.id)
            v2.register(package)
            refresh_plugins()
            if previous:
                await asyncio.to_thread(v2.shutil.rmtree, previous.root, ignore_errors=True)
        except (KeyError, ValueError, TypeError, OSError, RuntimeError, zipfile.BadZipFile, v2.subprocess.SubprocessError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"plugins": plugin_summaries(), "errors": plugin_errors()}


@api.get("/api/plugin-assets/{plugin_id}/{asset:path}")
async def plugin_asset(plugin_id: str, asset: str):
    package = v2.PACKAGES.get(plugin_id)
    if not package:
        raise HTTPException(status_code=404)
    try:
        root = (package.root / "web").resolve()
        path = v2._path(root, asset).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError()
    except ValueError:
        raise HTTPException(status_code=404)
    return FileResponse(path, headers={
        "Content-Security-Policy": "sandbox allow-scripts; default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'self'; base-uri 'none'; form-action 'none'",
        "X-Content-Type-Options": "nosniff", "Cache-Control": "no-cache",
    })


@api.post("/api/plugin-packages/preview/{kind}", dependencies=[Depends(require_user)])
async def preview_package(kind: str, payload: PackagePreviewPayload):
    package = v2.KINDS.get(kind)
    if not package:
        raise HTTPException(status_code=404, detail="Package device not found")
    raw_options = payload.options
    instance_id = payload.instance_id
    if instance_id:
        row = next((device for device in stored_devices() if device["id"] == instance_id and device["kind"] == kind), None)
        if not row:
            raise HTTPException(status_code=404, detail="Instance not found")
        saved = json.loads(row["config_json"]).get("options", {})
        raw_options = v2.merge_options(package.public_schema(kind), saved, raw_options)
    try:
        preview_args = {"input": payload.input} if kind == "script_source" else {}
        return await asyncio.to_thread(package.preview, kind, raw_options, **preview_args)
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=v2.redact(package.public_schema(kind), raw_options, str(exc))) from exc


@api.delete("/api/plugins/{plugin_id}", dependencies=[Depends(require_user), Depends(device_mutation)])
async def uninstall_plugin(plugin_id: str) -> dict[str, str]:
    plugin = next((item for item in plugin_summaries() if item["plugin_id"] == plugin_id), None)
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")
    if plugin["builtin"]:
        raise HTTPException(status_code=400, detail="Built-in plugins cannot be removed")
    kinds = [device["kind"] for device in plugin["devices"]]
    if kinds:
        placeholders = ",".join("?" for _ in kinds)
        with connect() as db:
            count = db.execute(f"SELECT COUNT(*) FROM devices WHERE kind IN ({placeholders})", kinds).fetchone()[0]
        if count:
            raise HTTPException(status_code=409, detail="Remove configured devices from this plugin before uninstalling it")
    if plugin_id in v2.PACKAGES:
        package = v2.PACKAGES[plugin_id]
        (package_directory() / f"{plugin_id}.active").unlink(missing_ok=True)
        v2.PACKAGES.pop(plugin_id)
        for kind in package.devices:
            v2.KINDS.pop(kind, None)
        refresh_plugins()
        await asyncio.to_thread(package.close)
        await asyncio.to_thread(v2.shutil.rmtree, package.root, ignore_errors=True)
        return {"removed": plugin_id}
    try:
        return remove_plugin_file(plugin_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api.patch("/api/plugins/{plugin_id}/devices/{kind}/metadata", dependencies=[Depends(require_user)])
async def edit_plugin_device_metadata(plugin_id: str, kind: str, payload: PluginMetadataPayload) -> dict[str, Any]:
    try:
        return update_device_metadata(plugin_id, kind, payload.options_schema, payload.pin_constraints,
                                      payload.events, payload.actions, payload.outputs, payload.poll_interval_ms)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@api.delete("/api/plugins/{plugin_id}/devices/{kind}/metadata", dependencies=[Depends(require_user)])
async def reset_plugin_device_metadata(plugin_id: str, kind: str) -> dict[str, Any]:
    try:
        return reset_device_metadata(plugin_id, kind)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@api.put("/api/board", dependencies=[Depends(require_user)])
async def select_board(payload: BoardSelection) -> dict[str, Any]:
    configured_gpio = any(json.loads(row["config_json"] or "{}").get("pins") or json.loads(row["config_json"] or "{}").get("pin") is not None for row in stored_devices())
    if configured_gpio or manager.has_physical_devices():
        raise HTTPException(status_code=409, detail="Remove configured devices before changing the board profile")
    try: board = manager.set_board(payload.model)
    except RuntimeError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc
    set_setting("board_model", payload.model)
    return board


@api.get("/api/devices", dependencies=[Depends(require_user)])
async def devices() -> list[dict[str, Any]]:
    return await asyncio.to_thread(device_listing)


@api.post("/api/sources/http/preview", dependencies=[Depends(require_user)])
async def preview_http_source(payload: HttpPreviewPayload) -> dict[str, Any]:
    """Run a one-off request so users can inspect its response before saving a source.

    Returns the decoded body, a flat path list for the picker, the ports the
    configured field mappings would publish, and any per-field errors. A broken
    mapping is reported rather than failing the whole preview, because the user
    is usually mid-edit when they hit Test.
    """
    options = payload.options
    package = v2.KINDS["http_json_source"]
    schema = package.public_schema("http_json_source")
    if payload.instance_id:
        row = next((row for row in stored_devices() if row["id"] == payload.instance_id and row["kind"] == "http_json_source"), None)
        if not row:
            raise HTTPException(status_code=404, detail="HTTP source not found")
        saved = json.loads(row["config_json"]).get("options", {})
        options = v2.merge_options(schema, saved, options)
    try:
        result = await asyncio.to_thread(package.preview, "http_json_source", options)
    except (ValueError, TypeError, RuntimeError, OSError) as exc:
        raise HTTPException(status_code=422, detail=v2.redact(schema, options, f"Request failed: {exc}")) from exc
    return result["preview"]


@api.post("/api/sources/http/resolve", dependencies=[Depends(require_user)])
async def resolve_http_fields(payload: HttpResolvePayload) -> dict[str, Any]:
    """Resolve field mappings against a response body the client already has.

    The builder re-resolves on every mapping change. Re-running the request each
    time would hammer the endpoint the user is configuring, so the body is passed
    back in and only the mapping is evaluated.
    """
    try:
        ports, field_errors = build_ports(payload.data, payload.options)
    except MappingError as exc:
        ports, field_errors = {}, {"__fields__": str(exc)}
    return {"ports": ports, "field_errors": field_errors}


@api.post("/api/sources/preview", dependencies=[Depends(require_user)])
async def preview_source(payload: SourcePreviewPayload) -> dict[str, Any]:
    """Read one live sample from any virtual source plugin, before it is saved.

    Sources are plugins, not just HTTP: a clock, a CPU sensor or a third-party
    plugin all expose a ``pinpilot_state()``. The builder uses this to show what
    a source will actually publish while the user is still configuring it, so
    every source type gets the same live preview instead of only HTTP.
    """
    try:
        definition = get_device_definition(payload.kind)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if definition.direction != DeviceDirection.SOURCE:
        raise HTTPException(status_code=400, detail=f"{definition.name} is not a data source")
    if definition.pins:
        raise HTTPException(status_code=400, detail=f"{definition.name} needs GPIO pins and cannot be previewed without hardware")
    package = v2.KINDS.get(payload.kind)
    if package and definition.bundled:
        try:
            result = await asyncio.to_thread(package.preview, payload.kind, payload.options)
        except (ValueError, RuntimeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        state = result["preview"]
        return {"ok": True, "kind": payload.kind, "ports": state.get("ports", state), "state": state,
                "declared_outputs": result["definition"]["outputs"], "poll_interval_ms": definition.poll_interval_ms}
    if definition.factory is None:
        raise HTTPException(status_code=400, detail=f"{definition.name} cannot be previewed")

    def read_once() -> dict[str, Any]:
        instance = definition.factory(pins=[], options=payload.options, on_event=None)
        try:
            reader = getattr(instance, "pinpilot_state", None)
            if not callable(reader):
                raise ValueError(f"{definition.name} does not publish any state")
            return reader()
        finally:
            close = getattr(instance, "close", None)
            if callable(close):
                close()

    try:
        state = await asyncio.to_thread(read_once)
    except Exception as exc:  # noqa: BLE001 - surfaced to the builder as a message
        raise HTTPException(status_code=422, detail=f"Could not read this source: {exc}") from exc

    if not isinstance(state, dict):
        state = {"value": state}

    ports = extract_published_ports(payload.kind, state)

    return {
        "ok": True,
        "kind": payload.kind,
        "ports": ports,
        "state": state,
        "declared_outputs": list(definition.outputs),
        "poll_interval_ms": definition.poll_interval_ms,
    }


@api.post("/api/sources/http/transform", dependencies=[Depends(require_user)])
async def evaluate_http_transform(payload: HttpTransformPayload) -> dict[str, Any]:
    """Evaluate a custom JS transform against a sample so the editor can show output live."""
    if not payload.code.strip():
        return {"ok": True, "ports": {}, "error": None}
    try:
        ports = await asyncio.to_thread(run_js_transform, payload.code, payload.data)
    except MappingError as exc:
        return {"ok": False, "ports": {}, "error": str(exc)}
    return {"ok": True, "ports": ports, "error": None}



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


@api.post("/api/devices", status_code=201, dependencies=[Depends(require_user), Depends(device_mutation)])
async def create_device(payload: DeviceCreate) -> dict[str, Any]:
    catalog = {device["kind"]: device for device in device_catalog()}
    if payload.kind not in catalog: raise HTTPException(status_code=400, detail="Unsupported device kind")
    pins = list(payload.pins) if payload.pins is not None else ([payload.pin] if payload.pin is not None else [])
    if len(pins) != catalog[payload.kind]["pins"]:
        raise HTTPException(status_code=422, detail=f"{payload.kind} requires {catalog[payload.kind]['pins']} pin(s)")
    with closing(connect()) as db:
        name = checked_device_name(db, payload.name)
    device_id = str(uuid4())
    config = {"pins": pins, "options": v2.configuration_options(payload.kind, payload.options)}
    if payload.workflow_only: config["workflow_only"] = True
    if pins: config["pin"] = pins[0]
    cb = lambda event: button_callback(device_id, event)
    try:
        require_options(payload.kind, config["options"])
        state = await asyncio.to_thread(manager.add_device, device_id, payload.kind, config, cb)
        with connect() as db:
            db.execute("INSERT INTO devices(id,name,kind,config_json,state_json) VALUES(?,?,?,?,?)", (device_id, name, payload.kind, json.dumps(config), json.dumps(state)))
    except (ValueError, OSError, ImportError, RuntimeError, TypeError, KeyError) as exc:
        await asyncio.to_thread(manager.remove, device_id)
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    state.update(name=name, workflow_only=config.get("workflow_only", False))
    await sio.emit("device_state", {"device": state})
    return state


@api.post("/api/devices/result-viewer", dependencies=[Depends(require_user), Depends(device_mutation)])
async def ensure_result_viewer() -> dict[str, Any]:
    devices = await asyncio.to_thread(device_listing)
    viewer = next((device for device in devices if device["kind"] == "result_viewer" and device["available"]), None)
    if viewer is not None:
        return viewer
    return await create_device(DeviceCreate(name="Result Viewer", kind="result_viewer", workflow_only=True))


@api.put("/api/devices/{device_id}", dependencies=[Depends(require_user), Depends(device_mutation)])
async def update_device(device_id: str, payload: DeviceCreate) -> dict[str, Any]:
    catalog = {device["kind"]: device for device in device_catalog()}
    if payload.kind not in catalog:
        raise HTTPException(status_code=400, detail="Unsupported device kind")
    pins = list(payload.pins) if payload.pins is not None else ([payload.pin] if payload.pin is not None else [])
    if len(pins) != catalog[payload.kind]["pins"]:
        raise HTTPException(status_code=422, detail=f"{payload.kind} requires {catalog[payload.kind]['pins']} pin(s)")
    with closing(connect()) as db:
        row = db.execute("SELECT * FROM devices WHERE id=?", (device_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Device not found")
        name = checked_device_name(db, payload.name, row)

    old_config = json.loads(row["config_json"] or "{}")
    config = {"pins": pins, "options": v2.configuration_options(payload.kind, payload.options)}
    if old_config.get("workflow_only"): config["workflow_only"] = True
    if pins: config["pin"] = pins[0]
    package = v2.KINDS.get(payload.kind)
    if package and row["kind"] == payload.kind:
        config["options"] = v2.merge_options(package.public_schema(payload.kind), old_config.get("options", {}), config["options"])
    try:
        require_options(payload.kind, config["options"])
        if package:
            await asyncio.to_thread(package.resolve, payload.kind, config["options"])
    except (ValueError, RuntimeError, TypeError, KeyError) as exc:
        detail = v2.redact(package.public_schema(payload.kind), config["options"], str(exc)) if package else str(exc)
        raise HTTPException(status_code=422, detail=detail) from exc
    callback = lambda event: button_callback(device_id, event)
    try:
        state = await asyncio.to_thread(manager.add_device, device_id, payload.kind, config, callback)
    except (ValueError, OSError, ImportError, RuntimeError, TypeError, KeyError) as exc:
        try:
            await asyncio.to_thread(manager.add_device, device_id, row["kind"], old_config, callback)
            restore_errors.pop(device_id, None)
        except Exception as restore_exc:
            restore_errors[device_id] = str(restore_exc)
            logger.exception("Could not restore device %s after failed edit", device_id)
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    with connect() as db:
        db.execute("UPDATE devices SET name=?,kind=?,config_json=?,state_json=?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (name, payload.kind, json.dumps(config), json.dumps(state), device_id))
    restore_errors.pop(device_id, None)
    state.update(name=name, workflow_only=config.get("workflow_only", False))
    await sio.emit("device_state", {"device": state})
    return state


@api.delete("/api/devices/{device_id}", status_code=204, dependencies=[Depends(require_user), Depends(device_mutation)])
async def delete_device(device_id: str) -> None:
    with connect() as db:
        cursor = db.execute("DELETE FROM devices WHERE id=?", (device_id,))
    if cursor.rowcount == 0: raise HTTPException(status_code=404, detail="Device not found")
    await asyncio.to_thread(manager.remove, device_id)
    restore_errors.pop(device_id, None)
    await sio.emit("device_removed", {"id": device_id})


def apply_output(device_id, value):
    kind = next(d["kind"] for d in manager.list_devices() if d["id"] == device_id)
    if kind in {"servo", "angular_servo"}: state = manager.set_servo(device_id, float(value))
    elif kind == "rgb_led" and not isinstance(value, bool): state = manager.set_rgb(device_id, value)
    elif kind == "led" and isinstance(value, (float, int)) and not isinstance(value, bool): state = manager.set_brightness(device_id, float(value))
    elif kind in {"motor", "robot"} and isinstance(value, str): state = manager.command_output(device_id, value)
    elif kind == "led_char_display" and isinstance(value, str): state = manager.set_display_text(device_id, value)
    else:
        definition = get_device_definition(kind)
        simple_action = "on" if bool(value) else "off"
        if any(item.get("name") == simple_action for item in definition.actions):
            state = manager.execute_action(device_id, simple_action)
        else:
            state = manager.set_output(device_id, bool(value))
    state.pop("action_result", None)
    return state


@api.post("/api/devices/{device_id}/output", dependencies=[Depends(require_user)])
async def control_output(device_id: str, command: DeviceCommand) -> dict[str, Any]:
    try:
        async with action_slot(device_id):
            state = await asyncio.to_thread(apply_output, device_id, command.value)
    except (KeyError, StopIteration, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    await sio.emit("device_state", {"device": state})
    return state


async def run_device_action(device_id, action, parameters, chain=None, path=(), draft=False):
    definition = manager.definition(device_id)
    action_spec = next((item for item in definition.actions if item.get("name") == action), None)
    if action_spec is None:
        raise ValueError(f"Action '{action}' is not declared for {definition.name}")
    if definition.protocol != 2:
        parameters = resolve_action_parameters(action_spec, parameters)
    if action_spec.get("publish_result"):
        parameters = redact_workflow_data(parameters)
    async with action_slot(device_id):
        chain = chain or str(uuid4())
        trace_token = v2.ACTION_TRACE.set((chain, path))
        draft_token = v2.DRAFT_ACTION.set(draft)
        try:
            state = await asyncio.to_thread(manager.execute_action, device_id, action, parameters)
        finally:
            v2.DRAFT_ACTION.reset(draft_token)
            v2.ACTION_TRACE.reset(trace_token)
        result = await publish_action(device_id, action, state, chain, path, draft=draft)
    return state, result, action_spec


async def invoke_workflow_action(device_id, action, parameters, chain, path, draft):
    if action == WEBHOOK_SEND:
        url = parameters["url"]
        options = {"url": url, "method": "POST"}
        if credential_id := parameters.get("credential_id"):
            options.update(auth_type="bearer", credential_id=credential_id)
        result = await asyncio.to_thread(request_sample, options, parameters)
        if not result["ok"]:
            raise ValueError(f"Webhook returned HTTP {result['status_code']}")
        return {"result": {"status_code": result["status_code"]}}
    if action == MQTT_PUBLISH:
        return await mqtt.publish(parameters, draft)
    if action == RECORD:
        return sensor_history.record(device_id, parameters.get("port"), draft)
    diagnostics = []
    token = script_output.set(diagnostics)
    try:
        state, result, spec = await run_device_action(device_id, action, parameters, chain, path, draft)
    except Exception as exc:
        if diagnostics:
            exc.script_output = scrub("".join(diagnostics))[:5000]
        raise
    finally:
        script_output.reset(token)
    # The action result already contains the published value. Avoid returning it twice.
    keys = ("available",) if spec.get("publish_result") else ("value", "ports", "available", "status_code")
    public_state = {key: state[key] for key in keys if key in state}
    output = {"result": result, "state": public_state}
    if diagnostics:
        output["script_output"] = scrub("".join(diagnostics))[:5000]
    return output


@api.post("/api/devices/{device_id}/actions", dependencies=[Depends(require_user)])
async def execute_device_action(device_id: str, command: DeviceAction) -> dict[str, Any]:
    try:
        state, result, _ = await run_device_action(device_id, command.action, command.parameters)
    except (KeyError, StopIteration) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        log_activity("action", f"{command.action} failed: {exc}", level="error", device_id=device_id)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {**state, "action_result": result}


@api.post("/api/devices/{device_id}/simulate", dependencies=[Depends(require_user)])
async def simulate_button(device_id: str, command: DeviceCommand) -> dict[str, Any]:
    try: return await asyncio.to_thread(manager.simulate_button, device_id, bool(command.value))
    except (RuntimeError, ValueError) as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc
    except KeyError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc


@api.post("/api/devices/{device_id}/transaction", dependencies=[Depends(require_user)])
async def bus_transaction(device_id: str, command: BusTransaction) -> dict[str, Any]:
    try:
        definition = manager.definition(device_id)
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
        result = await asyncio.to_thread(manager.bus_transaction, device_id, command.operation, command.register_address, command.value, command.length)
        return {"result": result}
    except (ValueError, KeyError, OSError, ImportError) as exc: raise HTTPException(status_code=400, detail=str(exc)) from exc


@api.get("/api/activity", dependencies=[Depends(require_user)])
async def list_activity(limit: int = 100, level: str | None = None, kind: str | None = None, device_id: str | None = None) -> list[dict[str, Any]]:
    """Recent operational events, newest first."""
    return activity.recent(limit=limit, level=level, kind=kind, device_id=device_id)



def webhook_token(workflow_id: str) -> str:
    return hmac.digest(secret_key(), f"pinpilot:webhook:{workflow_id}".encode(), "sha256").hex()


@api.get("/api/workflows/{workflow_id}/webhook", dependencies=[Depends(require_user)])
def webhook_credentials(workflow_id: str, response: Response) -> dict[str, str]:
    with connect() as db:
        row = db.execute("SELECT trigger_event FROM workflows WHERE id=?", (workflow_id,)).fetchone()
    if row is None or row["trigger_event"] != WEBHOOK_TRIGGER:
        raise HTTPException(status_code=404, detail="Publish a Webhook received trigger first")
    response.headers["Cache-Control"] = "no-store"
    return {"path": f"/api/webhooks/{workflow_id}", "token": webhook_token(workflow_id)}


@api.post("/api/webhooks/{workflow_id}", status_code=204)
async def receive_webhook(workflow_id: str, request: Request,
                          x_pinpilot_token: str | None = Header(default=None)) -> Response:
    if not x_pinpilot_token or not hmac.compare_digest(x_pinpilot_token.encode(), webhook_token(workflow_id).encode()):
        raise HTTPException(status_code=401, detail="Valid webhook token required")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BYTES:
            raise HTTPException(status_code=413, detail="Webhook body is too large")
        body.extend(chunk)
    try:
        payload = json.loads(body or b"{}")
        if not isinstance(payload, dict):
            raise ValueError("Expected a JSON object")
        json.dumps(payload, allow_nan=False, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError) as exc:
        raise HTTPException(status_code=422, detail="Webhook body must be a JSON object") from exc

    with connect() as db:
        row = db.execute("SELECT * FROM workflows WHERE id=? AND enabled=1 AND trigger_event=?",
                         (workflow_id, WEBHOOK_TRIGGER)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Webhook workflow is unavailable")

    await sio.emit("workflow_webhook_received", {
        "workflow_id": workflow_id, "received_at": time.time(), "payload": recorded(payload),
    })
    try:
        run = await workflows.execute_published(row, payload, uuid4().hex, ())
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Workflow is temporarily unavailable") from exc
    if run["status"] != "succeeded":
        raise HTTPException(status_code=500, detail="Workflow failed. See Automations run history.")
    return Response(status_code=204)


@sio.on("connect")
async def socket_connect(sid: str, environ: dict[str, Any], auth: Any = None) -> bool:
    if not socket_is_authenticated(environ):
        return False
    await sio.emit("device_snapshot", {"devices": await asyncio.to_thread(device_listing)}, to=sid)
    return True


@sio.event
async def disconnect(sid: str) -> None:
    logger.info("Socket.IO client disconnected: %s", sid)


class PinPilotStaticFiles(StaticFiles):
    """Keep HTML fresh while allowing fingerprinted Nuxt assets to cache safely."""

    async def get_response(self, path: str, scope: dict[str, Any]) -> Response:
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            if path.endswith(".html") or not Path(path).suffix:
                # HTML references hashed JS/CSS filenames that change on each build.
                response.headers["Cache-Control"] = "no-store, max-age=0"
            elif path.startswith("_nuxt/"):
                response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            else:
                response.headers["Cache-Control"] = "no-cache"
        return response


workflows = Workflows(lambda device_id: manager.definition(device_id), invoke_workflow_action,
                      log_activity)
api.include_router(workflows.router)


static_dir = Path(__file__).resolve().parent.parent / "frontend" / ".output" / "public"
if static_dir.is_dir(): api.mount("/", PinPilotStaticFiles(directory=static_dir, html=True), name="frontend")
app = socketio.ASGIApp(sio, other_asgi_app=api)
