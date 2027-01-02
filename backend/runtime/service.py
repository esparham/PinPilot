"""Shared device runtime, event dispatch, and ASGI lifespan."""

from __future__ import annotations

from backend.runtime.errors import error_message
from backend.sql import statement
import asyncio
import json
import logging
import os
import sqlite3
import time
from contextlib import AsyncExitStack, asynccontextmanager, contextmanager
from typing import Any
from uuid import uuid4
import socketio
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from backend.security.auth import socket_is_authenticated
from backend.runtime.activity import activity
from backend.storage.db import connect, initialize_database
from backend.runtime.diagnostics import DiagnosticHandler, flush_logs, persist_logs, record_log, reset_log_stream, scrub
from backend.devices.hardware import HardwareManager
from backend.plugins.core.contracts import credential_id
from backend.plugins.core.translations import english_text
from backend.plugins.core.interfaces import interface_order
from backend.plugins import configured_outputs, get_device_definition, reload_packages
from backend.plugins import v2
from backend.plugins.base import SAMPLED_READING, VALUE_CHANGED
from backend.plugins.sdk import PUBLISHED_READING, script_output
from backend.automation.workflows import WEBHOOK_SEND, Workflows, redact as redact_workflow_data
from backend.plugins.data_sources.http_json.request import request_sample
from backend.automation.timed_triggers import TimedTriggers
from backend.automation.state_machines import StateMachines
from backend.automation.models import STATE_MACHINE_EVENT
from backend.storage.sensor_history import RECORD, SensorHistory
from backend.storage.factory_reset import clear_instance_data
from backend.runtime.mqtt_bridge import MQTT_PUBLISH, MqttBridge
from backend.runtime.mqtt_settings import SETTING as MQTT_SETTING, host_settings, stored_settings
from cryptography.fernet import InvalidToken

logging.basicConfig(level=os.getenv("PINPILOT_LOG_LEVEL", "INFO"))
logging.getLogger().addHandler(DiagnosticHandler())
logger = logging.getLogger(__name__)
manager = HardwareManager()
sensor_history = SensorHistory(lambda device_id: manager.definition(device_id), lambda device_id: manager.describe(device_id))
mqtt = MqttBridge()
configured_origins = os.getenv("PINPILOT_CORS_ORIGINS")
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins=configured_origins.split(",") if configured_origins else None)
restore_errors: dict[str, str] = {}
package_lock = asyncio.Lock()
plugin_test_lock = asyncio.Lock()
gpio_sessions: dict[str, dict[str, Any]] = {}
action_queues: dict[str, asyncio.Lock] = {}
action_counts: dict[str, int] = {}
pending_events = 0
scheduled_dispatches: set[asyncio.Task] = set()
resetting = False
active_requests: set[asyncio.Future] = set()
FACTORY_RESET_PATH = "/api/settings/factory-reset"


@contextmanager
def track_request():
    finished = asyncio.get_running_loop().create_future()
    active_requests.add(finished)
    try:
        yield
    finally:
        active_requests.discard(finished)
        finished.set_result(None)


class ResetRequestGate:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].startswith("/api/"):
            await self.app(scope, receive, send)
        elif resetting:
            await JSONResponse({"detail": "PinPilot is resetting."}, status_code=503)(scope, receive, send)
        elif scope["path"] == FACTORY_RESET_PATH and scope["method"] == "POST":
            await self.app(scope, receive, send)
        else:
            with track_request():
                await self.app(scope, receive, send)


def stored_devices() -> list[dict[str, Any]]:
    with connect() as db:
        return [dict(row) for row in db.execute(statement("service.stored_devices_select")).fetchall()]


def get_setting(key: str) -> str | None:
    with connect() as db:
        row = db.execute(statement("service.get_setting_select"), (key,)).fetchone()
    return row["value"] if row else None


def set_setting(key: str, value: str) -> None:
    with connect() as db:
        db.execute(statement("service.set_setting_insert"), (key, value))


def start_workflow_mqtt() -> None:
    try:
        raw = get_setting(MQTT_SETTING)
        config = stored_settings(raw) if raw else host_settings()
    except (ValueError, OSError, InvalidToken):
        mqtt.status, mqtt.error = "unavailable", "Could not load workflow MQTT settings"
        return
    mqtt.start(workflows.dispatch, config)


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
                       "options": v2.public_options(schema, options, keep_references=True) if package else {},
                       "configured_secret_options": [field["name"] for field in schema
                                                     if field["type"] == "secret" and options.get(field["name"])
                                                     and not credential_id(options[field["name"]])],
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
            loop.call_soon_threadsafe(enqueue_event, device_id, event, payload, chain, path, time.monotonic())
    return callback


def record_published_reading(device_id, readings, at):
    if resetting:
        return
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


def enqueue_event(device_id, event, payload, chain=None, path=(), received_at=None):
    global pending_events
    if resetting:
        return
    if pending_events >= 256:
        log_activity("event", "Event queue full", level="error", device_id=device_id)
        return
    pending_events += 1
    received_at = time.monotonic() if received_at is None else received_at
    active_workflows = set(workflows.event_runs)

    async def deliver():
        global pending_events
        try:
            await dispatch_event(device_id, event, payload, chain, path, received_at, active_workflows)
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


async def dispatch_event(device_id, event, payload=None, chain=None, path=(), received_at=None, active_workflows=()):
    try:
        state = manager.describe(device_id)
    except KeyError:
        return
    chain = chain or str(uuid4())
    payload = payload or {}
    state["name"] = next((d["name"] for d in stored_devices() if d["id"] == device_id), device_id)
    active_workflows = set(active_workflows) | workflows.event_runs.keys()
    workflows.capture_event(device_id, event, payload, received_at)
    await sio.emit("device_event", {"device": state, "event": event, "payload": payload,
                                    "event_id": str(uuid4()), "chain_id": chain})
    await sio.emit("device_state", {"device": state})
    with connect() as db:
        published = [row for row in workflows.triggered(db, device_id, event) if row["id"] not in active_workflows]

    potentiometer_reading = state["kind"] == "rotary_potentiometer" and event == VALUE_CHANGED
    state_machines.device_event(device_id, event, payload, chain, path)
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
            sampled.update(state_machines.sampled_devices())
            sampled.update(workflows.sampled_devices())
            recording = sensor_history.sampling_intervals(devices)
            sampling = set()
            for device in devices:
                ident = device["id"]
                definition = device["definition"]
                measurement = next((action for action in definition["actions"]
                                    if action.get("sample_interval_ms")), None)
                if measurement is None:
                    continue
                requested_interval = recording.get(ident)
                if measurement.get("always_sample"):
                    requested_interval = 0
                elif definition["direction"] != "source" or ident in watched or ident in sampled:
                    workflow_interval = watched.get(ident, 0)
                    requested_interval = min(recording.get(ident, workflow_interval), workflow_interval)
                if requested_interval is None:
                    continue
                sampling.add(ident)
                cadence = max(measurement["sample_interval_ms"] / 1000, 0.2, requested_interval)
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
                if row["id"] not in workflows.event_runs:
                    schedule_dispatch(row, payload)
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
        await disconnect_revoked_sessions()
        mqtt.refresh()
        state_machines.deadlines()
        for row, payload in triggers.scheduled(time.time()):
            if row["id"] not in workflows.event_runs:
                schedule_dispatch(row, payload)
        await asyncio.sleep(0.5)


def schedule_dispatch(row, payload):
    task = asyncio.create_task(workflows.dispatch([row], payload, str(uuid4()), ()))
    scheduled_dispatches.add(task)
    task.add_done_callback(scheduled_dispatches.discard)


@asynccontextmanager
async def running_runtime():
    initialize_database()
    workflows.recover(preserve_forms=True)
    state_machines.recover()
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
            restore_errors[row["id"]] = error_message(exc)
            logger.exception("Could not restore device %s (%s)", row["name"], row["id"])
    stopping = asyncio.Event()
    workflows.recover_form_waits()
    start_workflow_mqtt()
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
            await workflows.stop()
            await state_machines.stop()
        finally:
            try:
                await mqtt.close()
                if resetting:
                    await asyncio.gather(*scheduled_dispatches)
                    while pending_events or mqtt.pending:
                        await asyncio.sleep(0.01)
                await asyncio.to_thread(manager.close)
                for package in set(v2.KINDS.values()):
                    await asyncio.to_thread(package.close)
            finally:
                await asyncio.to_thread(flush_logs)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncExitStack() as runtime:
        await runtime.enter_async_context(running_runtime())
        app.state.runtime = runtime
        app.state.reset_task = None
        try:
            yield
        finally:
            if app.state.reset_task:
                await asyncio.gather(app.state.reset_task, return_exceptions=True)


async def factory_reset(app: FastAPI):
    global resetting
    if resetting:
        raise HTTPException(409, "PinPilot is already resetting.")
    runtime = app.state.runtime
    resetting = True
    workflows.interrupt_for_reset()
    # Finish the reset even if the initiating browser disconnects.
    app.state.reset_task = asyncio.create_task(reset_runtime(runtime))
    await asyncio.shield(app.state.reset_task)


async def reset_runtime(runtime: AsyncExitStack):
    global resetting
    try:
        await asyncio.gather(*active_requests)
        try:
            await runtime.aclose()
            await asyncio.to_thread(clear_instance_data)
        finally:
            restore_errors.clear()
            manager.set_board(None)
            workflows.captures.clear()
            workflows.trigger_samples.clear()
            workflows.pending_cleanup.clear()
            state_machines.epochs.clear()
            state_machines.locks.clear()
            state_machines.pending.clear()
            sensor_history.last_cleanup_minute = None
            activity.clear()
            reset_log_stream()
            await asyncio.to_thread(reload_packages)
            await runtime.enter_async_context(running_runtime())
            await disconnect_revoked_sessions()
    finally:
        workflows.resetting = False
        resetting = False


def require_disconnected(device_id, *, on_upgrade=False):
    if any((json.loads(row["config_json"]).get("connection") or {}).get("interface_id") == device_id
           for row in stored_devices()):
        detail = "Disconnect attached devices before changing the interface"
        if on_upgrade:
            raise ValueError(detail)
        raise HTTPException(status_code=409, detail=detail)


async def detach_device(device_id: str) -> None:
    try:
        await asyncio.to_thread(manager.remove, device_id)
    except Exception:
        logger.exception("Could not close deleted device %s", device_id)
    restore_errors.pop(device_id, None)
    await sio.emit("device_removed", {"id": device_id})


async def emit_device_rename(device_id: str, name: str) -> None:
    await sio.emit("device_state", {"device": {"id": device_id, "name": name}})


async def run_device_action(device_id, action, parameters, chain=None, path=(), draft=False, *, background=False, manual=False):
    definition = manager.definition(device_id)
    action_spec = next((item for item in definition.actions if item.get("name") == action), None)
    if action_spec is None:
        raise ValueError(f"Action '{action}' is not declared for {english_text(definition.name)}")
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
    if action == STATE_MACHINE_EVENT:
        accepted = state_machines.send_named(parameters["machine_id"], parameters["event"], parameters.get("payload", {}), chain, path, draft=draft)
        return {"result": {"accepted": accepted}}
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


@sio.on("connect")
async def socket_connect(sid: str, environ: dict[str, Any], auth: Any = None) -> bool:
    if resetting or not socket_is_authenticated(environ):
        return False
    with track_request():
        await sio.emit("device_snapshot", {"devices": await asyncio.to_thread(device_listing)}, to=sid)
    return True


async def disconnect_revoked_sessions():
    for sid, _ in list(sio.manager.get_participants("/", None)):
        environ = sio.get_environ(sid)
        if not environ or not await asyncio.to_thread(socket_is_authenticated, environ):
            await sio.disconnect(sid)


@sio.event
async def disconnect(sid: str) -> None:
    logger.info("Socket.IO client disconnected: %s", sid)


async def emit_workflow_step_progress(event):
    try:
        await sio.emit("workflow_step_progress", event)
    except Exception:
        logger.exception("Could not send workflow step progress")


workflows = Workflows(lambda device_id: manager.definition(device_id), invoke_workflow_action,
                      log_activity, detach_device=detach_device, device_lock=package_lock,
                      on_device_renamed=emit_device_rename, on_step_progress=emit_workflow_step_progress)


async def emit_state_machine(ident):
    try:
        await sio.emit("state_machine", {"id": ident})
    except Exception:
        logger.exception("Could not send state machine update")


state_machines = StateMachines(workflows, emit_state_machine)
