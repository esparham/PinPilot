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
from pydantic import BaseModel, Field, ValidationError
from gpiozero import DigitalInputDevice, DigitalOutputDevice

from backend.auth import (
    COOKIE_NAME, MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, SESSION_SECONDS, USERNAME_PATTERN,
    create_first_admin, create_session, hash_password, require_user, revoke_session, secret_key, session_user,
    socket_is_authenticated, verify_password, web_setup_enabled,
)
from backend.activity import activity
from backend.board import BOARD_MODELS, board_info, i2c_header_routes
from backend.db import connect, device_name_keys, initialize_database
from backend.diagnostics import DiagnosticHandler, flush_logs, persist_logs, record_log, router as diagnostics_router, scrub
from backend.hardware import HardwareManager
from backend.plugins.interfaces import InterfaceBinding, interface_order
from backend.plugins import configured_outputs, device_catalog, get_device_definition, plugin_errors, plugin_summaries
from backend.plugins import REJECTED_PACKAGES, check_package, package_directory, refresh_plugins
from backend.plugins import v2
from backend.plugins import development
from backend.plugins.base import SAMPLED_READING, VALUE_CHANGED
from backend.plugins.response_map import MappingError, build_ports, run_js_transform
from backend.plugins.sdk import PUBLISHED_READING, script_output
from backend.workflows import MAX_BYTES, WEBHOOK_SEND, WEBHOOK_TRIGGER, Workflows, coerce_binding, recorded, redact as redact_workflow_data
from backend.plugins.data_sources.ai.plugin import list_models as list_ai_models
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
plugin_test_lock = asyncio.Lock()
gpio_sessions: dict[str, dict[str, Any]] = {}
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
        schema = package.public_schema(row["kind"]) if package else ()
        result.append({**state, "name": row["name"], "direction": direction,
                       "workflow_only": config.get("workflow_only", False),
                       **({"connection": config["connection"]} if config.get("connection") else {}),
                       "options": v2.public_options(schema, options) if package else {},
                       "configured_secret_options": [field["name"] for field in schema
                                                     if field["type"] == "secret" and options.get(field["name"])],
                       "configured_outputs": state["configured_outputs"] if "configured_outputs" in state else configured_outputs(row["kind"], options)})
    return result


async def device_mutation():
    async with package_lock:
        yield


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
    record_log(at=entry["at"], level={"info": "INFO", "warn": "WARNING", "error": "ERROR"}[entry["level"]],
               logger=f"backend.activity.{kind}", message=entry["message"])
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
        if not spec.get("inspection_only") and action != v2.READ_STATE:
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

    potentiometer_reading = state["kind"] == "rotary_potentiometer" and event == VALUE_CHANGED
    await workflows.dispatch(published, payload, chain, path, sampled=potentiometer_reading)


async def telemetry_loop(stopping: asyncio.Event) -> None:
    previous = {}
    triggers = TimedTriggers()
    readings = {}
    last_read_started = {}
    failures = set()

    async def read(device_id, action, reading_event):
        try:
            state, result, _ = await run_device_action(device_id, action, {}, background=True)
            failures.discard(device_id)
        except (KeyError, ValueError, TypeError, OSError, RuntimeError) as exc:
            if device_id not in failures:
                log_activity("plugin", f"Background read failed: {exc}", level="error", device_id=device_id)
            failures.add(device_id)
        else:
            if reading_event and result and state.get("available", True) and not state.get("sensor_error"):
                payload = {field["name"]: result[field["name"]] for field in reading_event["payload"] if field["name"] in result}
                if payload:
                    enqueue_event(device_id, SAMPLED_READING, payload)

    try:
        while not stopping.is_set():
            devices = await asyncio.to_thread(manager.list_devices)
            now = time.monotonic()
            next_tick = now + 0.2
            watched, sampled = triggers.measurement_devices()
            sampled.update(source for source, event, future in workflows.captures.values()
                           if event == SAMPLED_READING and not future.done())
            recording = sensor_history.polling_devices()
            sampling = set()
            for device in devices:
                ident = device["id"]
                definition = device["definition"]
                if definition["direction"] == "source" and ident not in watched and ident not in sampled and ident not in recording:
                    continue
                measurement = next((action for action in definition["actions"]
                                    if action.get("sample_interval_ms")), None)
                if measurement is None:
                    continue
                sampling.add(ident)
                cadence = max(measurement["sample_interval_ms"] / 1000, 0.2)
                if ident not in recording:
                    cadence = max(cadence, watched.get(ident, 0))
                device["threshold_cadence"] = cadence
                due = last_read_started.get(ident, -cadence) + cadence
                task = readings.get(ident)
                if due > now:
                    next_tick = min(next_tick, due)
                elif (task is None or task.done()) and ident not in action_counts:
                    last_read_started[ident] = now
                    next_tick = min(next_tick, now + cadence)
                    reading_event = None
                    if ident in sampled:
                        reading_event = next((event for event in definition["events"] if event["name"] == SAMPLED_READING), None)
                    readings[ident] = asyncio.create_task(read(ident, measurement["name"], reading_event))
            readings = {ident: task for ident, task in readings.items() if not task.done()}
            last_read_started = {ident: started for ident, started in last_read_started.items() if ident in sampling}
            failures.intersection_update(sampling)
            sensor_history.poll(devices, time.time())
            for row, payload in triggers.sensor_events(
                [device for device in devices if device["id"] not in failures], now
            ):
                asyncio.create_task(workflows.dispatch([row], payload, str(uuid4()), ()))
            for device in devices:
                ident = device["id"]
                fingerprint = (device.get("reading_at"), device.get("sensor_error"), device.get("available"))
                if previous.get(ident) != fingerprint:
                    previous[ident] = fingerprint
                    await sio.emit("device_state", {"device": device})
            await asyncio.sleep(max(0, next_tick - time.monotonic()))
    finally:
        if readings:
            await asyncio.gather(*readings.values())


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
    await workflows.cleanup_devices()
    board_model = get_setting("board_model")
    if board_model:
        manager.set_board(board_model)
    sio._pinpilot_loop = asyncio.get_running_loop()
    rows = [(row, json.loads(row["config_json"])) for row in stored_devices()]
    try:
        rows = interface_order(rows, lambda pair: pair[0]["id"],
                               lambda pair: (pair[1].get("connection") or {}).get("interface_id"))
    except ValueError as exc:
        logger.error("%s", exc)
    for row, config in rows:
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
    log_writer = asyncio.create_task(persist_logs(stopping))
    logger.info("PinPilot started; GPIO mode=%s, board=%s", "mock" if manager.mock else "real", manager.board["name"])
    try:
        yield
    finally:
        # Cancelling the task would leave an in-flight poll running in its thread.
        stopping.set()
        try:
            for ident, session in list(gpio_sessions.items()):
                try:
                    session["device"].close()
                finally:
                    manager.release_resources(ident, [session["pin"]])
                    gpio_sessions.pop(ident, None)
            await log_writer
            await asyncio.gather(poller, scheduler)
        finally:
            try:
                await asyncio.to_thread(mqtt.close)
                await asyncio.to_thread(manager.close)
                for package in set(v2.KINDS.values()):
                    await asyncio.to_thread(package.close)
            finally:
                await asyncio.to_thread(flush_logs)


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
        return await asyncio.to_thread(import_project, payload, manager, workflows, button_callback)
    except (ValueError, OSError, ImportError, RuntimeError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


api.add_middleware(CORSMiddleware, allow_origins=configured_origins.split(",") if configured_origins else ["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


class SetupPayload(BaseModel):
    username: str = Field(pattern=USERNAME_PATTERN)
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)


class LoginPayload(BaseModel):
    username: str
    password: str


class DeviceConfig(BaseModel):
    connection: InterfaceBinding | None = None
    workflow_only: bool = False
    name: str = Field(min_length=1, max_length=100)
    kind: str
    pin: int | None = Field(default=None, ge=0, le=53)
    pins: list[int] | None = None
    options: dict[str, Any] = Field(default_factory=dict)


class DeviceCreate(DeviceConfig):
    copy_source_id: str | None = None


class HttpPreviewPayload(BaseModel):
    options: dict[str, Any]
    instance_id: str | None = None


class PackagePreviewPayload(HttpPreviewPayload):
    input: Any = None
    parameters: dict[str, Any] | None = None


class HttpResolvePayload(BaseModel):
    """Re-evaluate field mappings against a body the client already fetched."""

    options: dict[str, Any]
    data: Any = None


class HttpTransformPayload(BaseModel):
    """Evaluate a custom JS transform against a response the user already fetched."""

    code: str = Field(default="", max_length=20_000)
    data: Any = None


class DeviceCommand(BaseModel):
    value: Any


class GpioClaim(BaseModel):
    pin: int = Field(ge=0, le=27)
    direction: str = Field(pattern="^(input|output)$")
    value: bool = False


class GpioWrite(BaseModel):
    value: bool
    pulse_ms: int = Field(default=0, ge=0, le=5000)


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
    board = manager.board
    routes = await asyncio.to_thread(i2c_header_routes, board, mock=manager.mock)
    return {**board, "i2c_routes": routes, "gpio_mode": "mock" if manager.mock else "real",
            "models": [{"model": k, "name": v[0]} for k, v in BOARD_MODELS.items()], "devices": device_catalog()}


def owned_gpio_claim(ident, user):
    session = gpio_sessions.get(ident)
    if session is None or session["user"] != user["id"]:
        raise HTTPException(status_code=404, detail="GPIO claim not found")
    session["expires"] = time.monotonic() + 30
    return session


async def expire_gpio_claim(ident):
    while ident in gpio_sessions:
        session = gpio_sessions[ident]
        await asyncio.sleep(max(0, session["expires"] - time.monotonic()))
        if ident in gpio_sessions and session["expires"] <= time.monotonic():
            gpio_sessions.pop(ident)
            try:
                session["device"].close()
            finally:
                with manager._lock:
                    manager.release_resources(ident, [session["pin"]])


@api.post("/api/developer/gpio/claim", dependencies=[Depends(require_user)])
async def claim_developer_gpio(claim: GpioClaim, user=Depends(require_user)):
    ident = "developer-gpio-" + uuid4().hex
    try:
        with manager._lock:
            manager.allocate_pins(ident, [claim.pin], ["digital_in" if claim.direction == "input" else "digital_out"])
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    try:
        device = (DigitalInputDevice(claim.pin) if claim.direction == "input" else
                  DigitalOutputDevice(claim.pin, initial_value=claim.value))
        gpio_sessions[ident] = {"device": device, "pin": claim.pin, "direction": claim.direction,
                                "user": user["id"], "expires": time.monotonic() + 30, "lock": asyncio.Lock()}
        asyncio.create_task(expire_gpio_claim(ident))
        return {"id": ident, "pin": claim.pin, "direction": claim.direction, "gpio_mode": "mock" if manager.mock else "real",
                "value": bool(device.value) if claim.direction == "input" else claim.value}
    except Exception:
        manager.release_resources(ident, [claim.pin])
        raise


@api.put("/api/developer/gpio/{ident}", dependencies=[Depends(require_user)])
async def write_developer_gpio(ident: str, command: GpioWrite, user=Depends(require_user)):
    session = owned_gpio_claim(ident, user)
    if not session or session["direction"] != "output" or not isinstance(command.value, bool):
        raise HTTPException(status_code=404, detail="Output claim not found")
    async with session["lock"]:
        if ident not in gpio_sessions:
            raise HTTPException(status_code=404, detail="GPIO claim released")
        session["device"].value = command.value
        if command.pulse_ms:
            await asyncio.sleep(command.pulse_ms / 1000)
            if ident in gpio_sessions:
                session["device"].off()
        return {"value": bool(session["device"].value) if ident in gpio_sessions else False}


@api.get("/api/developer/gpio/{ident}", dependencies=[Depends(require_user)])
async def read_developer_gpio(ident: str, user=Depends(require_user)):
    session = owned_gpio_claim(ident, user)
    if not session:
        raise HTTPException(status_code=404, detail="GPIO claim not found")
    return {"value": bool(session["device"].value)}


@api.delete("/api/developer/gpio/{ident}", dependencies=[Depends(require_user)])
async def release_developer_gpio(ident: str, user=Depends(require_user)):
    owned_gpio_claim(ident, user)
    session = gpio_sessions.pop(ident, None)
    if session:
        try:
            session["device"].close()
        finally:
            with manager._lock:
                manager.release_resources(ident, [session["pin"]])
    return {"ok": True}


@api.get("/api/plugins", dependencies=[Depends(require_user)])
async def list_plugins() -> dict[str, Any]:
    return {"plugins": plugin_summaries(), "errors": plugin_errors(),
            "retired_timers": json.loads(get_setting("retired_plugin_timers") or "[]")}


@api.post("/api/plugins/{plugin_id}/copy", dependencies=[Depends(require_user)])
async def copy_plugin(plugin_id: str):
    async with package_lock:
        package = v2.PACKAGES.get(plugin_id)
        try:
            if package is not None:
                return await asyncio.to_thread(development.copy_package, package)
            if root := REJECTED_PACKAGES.get(plugin_id):
                return await asyncio.to_thread(development.imported_draft, root)
            raise HTTPException(status_code=404, detail="Plugin source is unavailable")
        except (ValueError, KeyError, TypeError, OSError) as exc:
            raise HTTPException(status_code=422, detail=development.issue(exc)["message"]) from exc


@api.post("/api/plugin-development/{operation}", dependencies=[Depends(require_user)])
async def develop_plugin(operation: str, request: Request):
    if operation not in {"validate", "export", "test", "resolve", "preview", "import"}:
        raise HTTPException(status_code=404, detail="Unknown plugin development operation")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > development.DRAFT_LIMIT:
            raise HTTPException(status_code=413, detail="Plugin draft exceeds 1 MB")
        body.extend(chunk)
    try:
        if operation == "import":
            return await asyncio.to_thread(development.import_archive, body)
        if operation == "resolve":
            payload = development.DraftConfiguration.model_validate_json(body)
            return await asyncio.to_thread(development.resolve_draft, payload)
        if operation == "preview":
            payload = development.DraftConfiguration.model_validate_json(body)
            return await asyncio.to_thread(development.preview_draft, payload)
        if operation == "test":
            payload = development.DraftTest.model_validate_json(body)
            if plugin_test_lock.locked():
                raise HTTPException(status_code=409, detail="Another plugin draft test is running")
            async with plugin_test_lock:
                return await asyncio.to_thread(development.run_test, payload, manager.board)
        payload = development.DraftFiles.model_validate_json(body)
        result = await asyncio.to_thread(development.validate, payload.files, export=operation == "export")
        if isinstance(result, bytes):
            return Response(result, media_type="application/zip")
        return result
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail="Invalid plugin draft request") from exc
    except (SyntaxError, ValueError, TypeError, KeyError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
        raise HTTPException(status_code=422, detail=development.issue(exc)) from exc


@api.post("/api/plugin-packages", status_code=201, dependencies=[Depends(require_user)])
async def install_package(request: Request):
    archive = bytearray()
    async for chunk in request.stream():
        if len(archive) + len(chunk) > 10_000_000:
            raise HTTPException(status_code=413, detail="Package exceeds 10 MB")
        archive.extend(chunk)

    def activate(candidate, commit):
        previous = v2.PACKAGES.get(candidate.id)
        kinds = previous.devices if previous else candidate.devices
        rows = [row for row in stored_devices() if row["kind"] in kinds]
        for row in rows:
            require_disconnected(row["id"], on_upgrade=True)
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
            for row in rows if previous else ():
                ident = row["id"]
                try:
                    manager.add_device(ident, row["kind"], json.loads(row["config_json"]),
                                       lambda event, ident=ident: button_callback(ident, event), previous)
                except Exception as exc:
                    restore_errors[ident] = str(exc)
                    logger.exception("Could not restore device after failed upgrade")
            raise
        for ident in opened:
            restore_errors.pop(ident, None)

    async with package_lock:
        try:
            package = await asyncio.to_thread(v2.install, package_directory(), archive, check_package, activate)
            previous = v2.PACKAGES.get(package.id)
            v2.register(package)
            REJECTED_PACKAGES.pop(package.id, None)
            refresh_plugins()
            if previous:
                await asyncio.to_thread(v2.shutil.rmtree, previous.root, ignore_errors=True)
        except (KeyError, ValueError, TypeError, OSError, RuntimeError, zipfile.BadZipFile, v2.subprocess.SubprocessError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"plugins": plugin_summaries(), "errors": plugin_errors(),
            "retired_timers": json.loads(get_setting("retired_plugin_timers") or "[]")}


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
        "Content-Security-Policy": "sandbox allow-scripts; default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'",
        "X-Content-Type-Options": "nosniff", "Cache-Control": "no-cache",
    })


@api.get("/api/plugin-downloads/{plugin_id}/{filename}", dependencies=[Depends(require_user)])
async def plugin_download(plugin_id: str, filename: str):
    package = v2.PACKAGES.get(plugin_id)
    if package is None:
        raise HTTPException(status_code=404)
    try:
        path = package.download_path(filename)
    except (KeyError, ValueError):
        raise HTTPException(status_code=404) from None
    return FileResponse(path, filename=filename, media_type="application/octet-stream",
                        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"})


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
        if kind == "ai_source" and payload.parameters is not None:
            action = next(item for item in package.contract(kind).actions if item["name"] == "generate")
            parameters = dict(payload.parameters)
            if "prompt" in parameters:
                parameters["prompt"] = coerce_binding("prompt", parameters["prompt"], "text")
            preview_args["parameters"] = v2.action_inputs(action, parameters)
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
    package = v2.PACKAGES[plugin_id]
    (package_directory() / f"{plugin_id}.active").unlink(missing_ok=True)
    v2.PACKAGES.pop(plugin_id)
    for kind in package.devices:
        v2.KINDS.pop(kind, None)
    refresh_plugins()
    await asyncio.to_thread(package.close)
    await asyncio.to_thread(v2.shutil.rmtree, package.root, ignore_errors=True)
    return {"removed": plugin_id}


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


class AiModelsPayload(BaseModel):
    provider: str
    credential_id: str = Field(default="", max_length=200)
    base_url: str = Field(default="", max_length=2048)


@api.post("/api/sources/ai/models", dependencies=[Depends(require_user)])
def ai_models(payload: AiModelsPayload) -> list[str]:
    try:
        return list_ai_models(payload.provider, payload.credential_id, payload.base_url)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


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
    if len(pins) != (0 if payload.connection else catalog[payload.kind]["pins"]):
        raise HTTPException(status_code=422, detail=f"{payload.kind} requires {catalog[payload.kind]['pins']} pin(s)")
    options = v2.configuration_options(payload.kind, payload.options)
    package = v2.KINDS.get(payload.kind)
    with closing(connect()) as db:
        name = checked_device_name(db, payload.name)
        if payload.copy_source_id:
            if not payload.workflow_only:
                raise HTTPException(status_code=422, detail="A source copy must be workflow-local.")
            source = db.execute("SELECT kind,config_json FROM devices WHERE id=?", (payload.copy_source_id,)).fetchone()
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
    cb = lambda event: button_callback(device_id, event)
    try:
        state = await asyncio.to_thread(manager.add_device, device_id, payload.kind, config, cb)
        with connect() as db:
            db.execute("INSERT INTO devices(id,name,kind,config_json,state_json) VALUES(?,?,?,?,?)", (device_id, name, payload.kind, json.dumps(config), json.dumps(state)))
    except (ValueError, OSError, ImportError, RuntimeError, TypeError, KeyError) as exc:
        detail = v2.redact(package.public_schema(payload.kind), options, str(exc)) if package else str(exc)
        logger.warning("Could not add device %r (%s): %s", name, payload.kind, scrub(detail))
        await asyncio.to_thread(manager.remove, device_id)
        raise HTTPException(status_code=409, detail=detail) from exc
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


def require_disconnected(device_id, *, on_upgrade=False):
    if any((json.loads(row["config_json"]).get("connection") or {}).get("interface_id") == device_id
           for row in stored_devices()):
        detail = "Disconnect attached devices before changing the interface"
        if on_upgrade:
            raise ValueError(detail)
        raise HTTPException(status_code=409, detail=detail)


@api.put("/api/devices/{device_id}", dependencies=[Depends(require_user), Depends(device_mutation)])
async def update_device(device_id: str, payload: DeviceConfig) -> dict[str, Any]:
    catalog = {device["kind"]: device for device in device_catalog()}
    if payload.kind not in catalog:
        raise HTTPException(status_code=400, detail="Unsupported device kind")
    pins = list(payload.pins) if payload.pins is not None else ([payload.pin] if payload.pin is not None else [])
    if len(pins) != (0 if payload.connection else catalog[payload.kind]["pins"]):
        raise HTTPException(status_code=422, detail=f"{payload.kind} requires {catalog[payload.kind]['pins']} pin(s)")
    with closing(connect()) as db:
        row = db.execute("SELECT * FROM devices WHERE id=?", (device_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Device not found")
        name = checked_device_name(db, payload.name, row)

    if row["kind"] != payload.kind:
        require_disconnected(device_id)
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
        detail = v2.redact(package.public_schema(payload.kind), config["options"], str(exc)) if package else str(exc)
        logger.warning("Could not configure device %r (%s): %s", name, payload.kind, scrub(detail))
        raise HTTPException(status_code=422, detail=detail) from exc
    callback = lambda event: button_callback(device_id, event)
    try:
        previous_definition = manager.definition(device_id)
    except KeyError:
        previous_definition = None
    try:
        state = await asyncio.to_thread(manager.add_device, device_id, payload.kind, config, callback)
    except (ValueError, OSError, ImportError, RuntimeError, TypeError, KeyError) as exc:
        logger.warning("Could not update device %r (%s): %s", name, payload.kind, scrub(str(exc)))
        try:
            try:
                unchanged = previous_definition is not None and manager.definition(device_id) is previous_definition
            except KeyError:
                unchanged = False
            if not unchanged:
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
    require_disconnected(device_id)
    with connect() as db:
        cursor = db.execute("DELETE FROM devices WHERE id=?", (device_id,))
    if cursor.rowcount == 0: raise HTTPException(status_code=404, detail="Device not found")
    await detach_device(device_id)


async def detach_device(device_id: str) -> None:
    try:
        await asyncio.to_thread(manager.remove, device_id)
    except Exception:
        logger.exception("Could not close deleted device %s", device_id)
    restore_errors.pop(device_id, None)
    await sio.emit("device_removed", {"id": device_id})


async def emit_device_rename(device_id: str, name: str) -> None:
    await sio.emit("device_state", {"device": {"id": device_id, "name": name}})


@api.post("/api/devices/{device_id}/output", dependencies=[Depends(require_user)])
async def control_output(device_id: str, command: DeviceCommand) -> dict[str, Any]:
    value = command.value
    try:
        kind = manager.definition(device_id).kind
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
        state, _, _ = await run_device_action(device_id, action, inputs)
        return state
    except (KeyError, StopIteration, TypeError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


async def run_device_action(device_id, action, parameters, chain=None, path=(), draft=False, *, background=False, manual=False):
    definition = manager.definition(device_id)
    action_spec = next((item for item in definition.actions if item.get("name") == action), None)
    if action_spec is None:
        raise ValueError(f"Action '{action}' is not declared for {definition.name}")
    if not manual and any(item["name"] == action for item in (definition.setup_help or {}).get("actions", [])):
        raise ValueError(f"Action '{action}' must be run manually from hardware setup")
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
        result = state.pop("action_result", None) if background else await publish_action(
            device_id, action, state, chain, path, draft=draft,
        )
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
    output = action_output(state, result, spec)
    if diagnostics:
        output["script_output"] = scrub("".join(diagnostics))[:5000]
    return output


def action_output(state, result, spec):
    # The action result already contains the published value.
    keys = ("available", "last_read_at") if spec.get("publish_result") else (
        "value", "ports", "available", "status_code", "last_read_at"
    )
    return {"result": result, "state": {key: state[key] for key in keys if key in state}}


@api.post("/api/devices/{device_id}/actions", dependencies=[Depends(require_user)])
async def execute_device_action(device_id: str, command: DeviceAction) -> dict[str, Any]:
    try:
        state, result, spec = await run_device_action(device_id, command.action, command.parameters, manual=True)
    except (KeyError, StopIteration) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        log_activity("action", f"{command.action} failed: {exc}", level="error", device_id=device_id)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {**state, "action_result": result, "execution_output": action_output(state, result, spec)}


@api.post("/api/devices/{device_id}/simulate", dependencies=[Depends(require_user)])
async def simulate_button(device_id: str, command: DeviceCommand) -> dict[str, Any]:
    try:
        state, _, _ = await run_device_action(device_id, "_simulate", {"pressed": bool(command.value)})
        return state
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


async def emit_workflow_step_progress(event):
    try:
        await sio.emit("workflow_step_progress", event)
    except Exception:
        logger.exception("Could not send workflow step progress")


workflows = Workflows(lambda device_id: manager.definition(device_id), invoke_workflow_action,
                      log_activity, detach_device=detach_device, device_lock=package_lock,
                      on_device_renamed=emit_device_rename, on_step_progress=emit_workflow_step_progress)
api.include_router(workflows.router)


static_dir = Path(__file__).resolve().parent.parent / "frontend" / ".output" / "public"
if static_dir.is_dir(): api.mount("/", PinPilotStaticFiles(directory=static_dir, html=True), name="frontend")
app = socketio.ASGIApp(sio, other_asgi_app=api)
