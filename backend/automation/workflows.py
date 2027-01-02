"""Workflow drafts, published revisions, and execution over configured devices."""

from __future__ import annotations

from backend.sql import statement

import asyncio
import json
import logging
import secrets
import time
from collections import Counter, OrderedDict
from contextlib import closing, contextmanager
from dataclasses import dataclass
from functools import wraps
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from starlette.concurrency import run_in_threadpool

from backend.plugins.core.contracts import credential_id

from backend.automation.models import (
    Step, Draft, SaveDraft, Publish, TestRun, SUBWORKFLOW_TRIGGER, WEBHOOK_TRIGGER, WEBHOOK_SEND, WEBHOOK_ACTION,
    MAX_BYTES as MAX_BYTES, MAX_TRIGGER_SAMPLES, SENSITIVE_KEYS as SENSITIVE_KEYS,
    STATE_MACHINE_EVENT, STATE_MACHINE_ACTION,
)
from backend.automation.values import (
    coerce_binding as coerce_binding, dump, is_manual_trigger, lookup as lookup, map_values, recorded,
    redact, reference, resolve_action_input as resolve_action_input,
)
from backend.automation.graph import ancestors, check_reference_cycles, graph, iteration_owners, step_name, validate_logic
from backend.automation.execution import execute_run, save_run
from backend.automation.forms import FORM_TRIGGER, FormDesign, delete_checkpoint, public_form_origin, published_form, save_checkpoint
from backend.security.credentials import cipher
from cryptography.fernet import InvalidToken
from backend.security.auth import require_user
from backend.storage.db import connect, device_name_keys
from backend.plugins.base import SAMPLED_READING
from backend.plugins.v2 import TYPES, field_value
from backend.storage.sensor_history import RECORD, RECORD_SPEC, numeric_ports
from backend.runtime.mqtt_bridge import MQTT_ACTION, MQTT_PUBLISH, MQTT_TRIGGER, topic_name
from backend.automation.timed_triggers import (
    SCHEDULE, THRESHOLD, interval_seconds, next_occurrence, trigger_config, validate_schedule,
    validate_threshold,
)


def valid_webhook_url(url):
    try:
        parts = urlsplit(url)
        return parts.scheme in {"http", "https"} and bool(parts.hostname) and parts.username is None
    except ValueError:
        return False


def _row(ident, db):
    row = db.execute(statement("workflows.row_select"), (ident,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return row


def device_ids(snapshot):
    return _step_device_ids(json.loads(snapshot)) if snapshot else set()


def _step_device_ids(snapshot):
    steps = snapshot["steps"]
    return {step["device_id"] for step in steps if step.get("device_id")}


def enabled_workflow_names_for_device(db, device_id):
    names = []
    for (published_json,) in db.execute(statement("workflows.enabled_published_snapshots")):
        snapshot = json.loads(published_json)
        if device_id in _step_device_ids(snapshot):
            names.append(snapshot["name"])
    return sorted(names, key=str.casefold)


def subworkflow_signature(draft):
    trigger = next((step for step in draft.steps if step.kind == "trigger"), None)
    if trigger and trigger.capability == SUBWORKFLOW_TRIGGER:
        returns = next((step for step in draft.steps if step.kind == "return"), None)
        return {"inputs": redact(trigger.inputs), "outputs": list(returns.inputs) if returns else [],
                "name": draft.name}
    return None


def _public(row):
    schedule = trigger_config(row) if row["trigger_event"] == SCHEDULE else None
    next_run = next_occurrence(schedule, time.time()) if schedule and row["enabled"] else None
    return {"id": row["id"], "draft": json.loads(row["draft_json"]), "revision": row["revision"], "next_run": next_run,
            "schedule_interval_seconds": interval_seconds(schedule) if schedule and schedule["mode"] == "interval" else None,
            "schedule_timezone": schedule["timezone"] if schedule and schedule["mode"] != "interval" else None,
            "published_revision": row["published_revision"], "enabled": bool(row["enabled"]),
            "published_device_ids": sorted(device_ids(row["published_json"])),
            "subworkflow": subworkflow_signature(Draft.model_validate_json(row["published_json"])) if row["published_json"] else None,
            "form_trigger": (next((step.inputs.get("form_id") for step in Draft.model_validate_json(
                row["published_json"]).steps if step.kind == "trigger"), None)
                if row["trigger_event"] == FORM_TRIGGER else None),
            "webhook_trigger": row["trigger_event"] == WEBHOOK_TRIGGER,
            "manual_trigger": is_manual_trigger(row["trigger_device_id"], row["trigger_event"])}


MAX_EXECUTING_RUNS = 16
MAX_EVENT_RUNS = 64


@dataclass
class EventRun:
    run: dict
    task: asyncio.Task | None = None
    has_slot: bool = True
    cancel_status: str | None = None
    form_context: dict | None = None

    def check_cancelled(self):
        if self.cancel_status:
            raise asyncio.CancelledError


@dataclass
class EventWait:
    device_id: str
    event: str
    started: float
    deadline: float | None
    future: asyncio.Future


async def wait_for_payload(future, deadline, clock):
    if deadline is None:
        return await future
    while not future.done():
        remaining = deadline - clock()
        if remaining <= 0:
            future.set_result(None)
            break
        # Avoid passing multi-year delays to the event loop's timer backend.
        await asyncio.wait((future,), timeout=min(remaining, 86400))
    return future.result()


class Workflows:
    def __init__(self, definition, invoke, activity, detach_device=None, device_lock=None, on_device_renamed=None,
                 on_step_progress=None):
        self.definition = definition
        self.invoke = invoke
        self.activity = activity
        self.on_step_progress = on_step_progress
        self.captures = {}
        self.trigger_samples: OrderedDict[tuple[str, str], str] = OrderedDict()
        self.sampled_runs = {}
        self.running = 0
        self.capacity = asyncio.Event()
        self.capacity.set()
        self.live_counts = Counter()
        self.event_runs: dict[str, EventRun] = {}
        self.event_waits: dict[str, EventWait] = {}
        self.form_invites: dict[str, tuple[EventRun, asyncio.Future]] = {}
        self.stopping = False
        self.resetting = False
        self.delays: set[asyncio.Task] = set()
        self.detach_device = detach_device
        self.on_device_renamed = on_device_renamed
        self.device_lock = device_lock if device_lock is not None else asyncio.Lock()
        self.pending_cleanup: set[str] = set()
        self.router = APIRouter(prefix="/api/workflows", dependencies=[Depends(require_user)])
        for path, handler, method in (
            ("", self.list, "GET"), ("", self.create, "POST"), ("/test", self.test, "POST"),
            ("/cleanup-sources", self.discard_sources, "POST"),
            ("/capture", self.capture, "GET"), ("/{workflow_id}", self.save, "PUT"),
            ("/{workflow_id}/publish", self.publish, "POST"), ("/{workflow_id}/pause", self.pause, "POST"),
            ("/{workflow_id}/resume", self.resume, "POST"),
            ("/{workflow_id}/run", self.run_manual, "POST"),
            ("/{workflow_id}/runs", self.runs, "GET"),
            ("/{workflow_id}/active-run", self.active_run, "GET"),
            ("/{workflow_id}/runs/{run_id}/cancel", self.cancel_run, "POST"),
            ("/{workflow_id}/revisions", self.revisions, "GET"),
            ("/{workflow_id}/revisions/{revision}/restore", self.restore_revision, "POST"),
            ("/{workflow_id}", self.delete_checked, "DELETE"),
        ):
            if handler in (self.publish, self.restore_revision, self.resume):
                handler = self._with_device_lock(handler)
            self.router.add_api_route(path, handler, methods=[method])

    def _with_device_lock(self, handler):
        @wraps(handler)
        async def locked(*args, **kwargs):
            # Keep validation and commit mutually exclusive with device teardown.
            async with self.device_lock:
                return await run_in_threadpool(handler, *args, **kwargs)

        return locked

    async def capture(self, device_id: str, event: str):
        try:
            self.capability(Step(id="trigger", kind="trigger", device_id=device_id, capability=event))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        if len(self.captures) >= 32:
            raise HTTPException(status_code=429, detail="Too many event captures are waiting")
        ident = uuid4().hex
        future = asyncio.get_running_loop().create_future()
        self.captures[ident] = device_id, event, future
        try:
            payload = await asyncio.wait_for(future, timeout=20)
            return {"payload": recorded(payload)}
        except TimeoutError as exc:
            raise HTTPException(status_code=408, detail="No matching event arrived. Try again or enter a sample.") from exc
        finally:
            self.captures.pop(ident, None)

    def capture_event(self, device_id, event, payload, received_at=None):
        if received_at is None:
            received_at = time.monotonic()
        if payload:
            try:
                sample = dump(redact(payload))
            except (TypeError, ValueError):
                pass
            else:
                key = (device_id, event)
                self.trigger_samples[key] = sample
                self.trigger_samples.move_to_end(key)
                if len(self.trigger_samples) > MAX_TRIGGER_SAMPLES:
                    self.trigger_samples.popitem(last=False)
        for source, capability, future in self.captures.values():
            if (source, capability) == (device_id, event) and not future.done():
                future.set_result(payload)
        for wait in self.event_waits.values():
            if ((device_id, event) == (wait.device_id, wait.event)
                    and wait.started <= received_at and (wait.deadline is None or received_at < wait.deadline)
                    and not wait.future.done()):
                wait.future.set_result(payload)

    def sampled_devices(self):
        return (
            {source for source, event, future in self.captures.values() if event == SAMPLED_READING and not future.done()}
            | {wait.device_id for wait in self.event_waits.values()
               if wait.event == SAMPLED_READING and not wait.future.done()}
        )

    def capability(self, step, *, definition_for=None, form_available=None):
        if definition_for is None:
            definition_for = self.definition
        if step.kind == "trigger" and step.capability == FORM_TRIGGER and step.device_id is None:
            if set(step.inputs) != {"form_id"}:
                raise ValueError("Select a published form.")
            (form_available or published_form)(step.inputs["form_id"])
            return {"name": FORM_TRIGGER}
        if step.kind == "trigger" and step.capability == WEBHOOK_TRIGGER and step.device_id is None:
            return {"name": WEBHOOK_TRIGGER}
        if step.kind == "action" and step.capability == STATE_MACHINE_EVENT and step.device_id is None:
            if not isinstance(step.inputs.get("machine_id"), str):
                raise ValueError("Select a fixed state machine")
            return STATE_MACHINE_ACTION
        if step.kind == "action" and step.capability == WEBHOOK_SEND and step.device_id is None:
            url = step.inputs.get("url")
            if not isinstance(url, str) or not valid_webhook_url(url):
                raise ValueError("Enter a fixed HTTP or HTTPS webhook URL without embedded credentials")
            if not isinstance(step.inputs.get("credential_id", ""), str):
                raise ValueError("Select a saved credential for this webhook")
            return WEBHOOK_ACTION
        if step.kind == "trigger" and step.capability == MQTT_TRIGGER and step.device_id is None:
            topic_name(step.inputs.get("topic"))
            if type(step.inputs.get("retained", False)) is not bool:
                raise ValueError("Invalid retained-message preference")
            return {"name": MQTT_TRIGGER}
        if step.kind == "action" and step.capability == MQTT_PUBLISH and step.device_id is None:
            if isinstance(step.inputs.get("topic"), str):
                topic_name(step.inputs["topic"])
            return MQTT_ACTION
        if step.kind == "trigger" and step.capability == SCHEDULE and step.device_id is None:
            validate_schedule(step.inputs)
            return {"name": SCHEDULE}
        if step.kind == "trigger" and step.capability == THRESHOLD:
            validate_threshold(step.inputs)
            try:
                definition = definition_for(step.device_id)
            except (KeyError, ValueError) as exc:
                raise ValueError("Threshold device is unavailable") from exc
            if step.inputs["port"] not in numeric_ports(definition):
                raise ValueError("Select a numeric port published by the threshold device")
            return {"name": THRESHOLD}
        is_event = step.kind in {"trigger", "wait_event"}
        if not step.device_id or not step.capability:
            raise ValueError(f"Select a device and {'event' if is_event else 'action'} for '{step.name or step.id}'")
        try:
            definition = definition_for(step.device_id)
        except (KeyError, ValueError) as exc:
            raise ValueError(f"Device for '{step.name or step.id}' is unavailable") from exc
        if step.kind == "action" and step.capability == RECORD and numeric_ports(definition):
            port = step.inputs.get("port")
            if isinstance(port, str) and port not in numeric_ports(definition):
                raise ValueError("Select a numeric port to record")
            return RECORD_SPEC
        choices = definition.events if is_event else definition.actions
        spec = next((item for item in choices if item["name"] == step.capability), None)
        if spec is None:
            raise ValueError(f"'{step.name or step.id}' references an unavailable device capability")
        return spec

    def validate_references(self, draft, workflow_id=None, snapshots=None, *, check_callers=True):
        if workflow_id is None and not any(step.kind == "call" for step in draft.steps):
            return
        if snapshots is None:
            with closing(connect()) as db:
                snapshots = {row["id"]: Draft.model_validate_json(row["published_json"])
                             for row in db.execute(statement("workflows.list_select")) if row["published_json"]}
        if workflow_id:
            previous = subworkflow_signature(snapshots[workflow_id]) if workflow_id in snapshots else None
            if check_callers and previous:
                from backend.automation.state_machines import referenced_workflow
                with closing(connect()) as db:
                    if referenced_workflow(db, workflow_id, subworkflow_signature(draft)):
                        raise ValueError("A state machine depends on this subworkflow")
            if check_callers and previous and any(step.kind == "call" and step.capability == workflow_id
                                for ident, current in snapshots.items() if ident != workflow_id
                                for step in current.steps):
                updated = subworkflow_signature(draft)
                if not updated or set(previous["outputs"]) - set(updated["outputs"]):
                    raise ValueError("Published callers depend on this subworkflow's outputs")
            snapshots = {**snapshots, workflow_id: draft}
        visited = set()

        def walk(current, path):
            for step in current.steps:
                if step.kind != "call":
                    continue
                target = step.capability
                if target in path:
                    raise ValueError("Subworkflow references contain a cycle")
                signature = subworkflow_signature(snapshots[target]) if target in snapshots else None
                if signature is None:
                    raise ValueError("Select an available published subworkflow")
                if set(step.inputs) - signature["inputs"].keys():
                    raise ValueError(f"'{step_name(step)}' has unknown subworkflow inputs")
                if target not in visited:
                    walk(snapshots[target], (*path, target))
                    visited.add(target)

        walk(draft, (workflow_id,) if workflow_id else ())
        if workflow_id and check_callers:
            # Republishing a callee must preserve its published callers' contracts.
            for ident, current in snapshots.items():
                if ident != workflow_id:
                    walk(current, (ident,))

    def validate(self, draft, workflow_id=None, snapshots=None, *, check_callers=True, definition_for=None,
                 form_available=None):
        trigger, steps = graph(draft)
        manual = is_manual_trigger(trigger.device_id, trigger.capability)
        if trigger.capability == SUBWORKFLOW_TRIGGER:
            def reject_binding(source, path):
                raise ValueError("Subworkflow input defaults must be literal JSON values")
            map_values(trigger.inputs, reject_binding)
        elif not manual:
            self.capability(trigger, definition_for=definition_for, form_available=form_available)
        self.validate_references(draft, workflow_id, snapshots, check_callers=check_callers)
        for step in draft.steps:
            if manual and step.id != trigger.id:
                def check_manual_binding(source, path):
                    if source == trigger.id and len(path) > 1:
                        raise ValueError(f"'{step_name(step)}' uses a trigger field that Manual does not supply. Choose another input for this step.")

                map_values(step.active_inputs(), check_manual_binding)
            if step.kind == "action":
                action = self.capability(step, definition_for=definition_for)
                fields = {field["name"]: field for field in action.get("parameters", [])}
                extra = set(step.inputs) - fields.keys()
                if extra:
                    raise ValueError(f"'{step.name or step.id}' has an unknown input: {', '.join(sorted(extra))}")
                for name, field in fields.items():
                    if field.get("required", "default" not in field) and name not in step.inputs:
                        raise ValueError(f"'{step.name or step.id}' requires '{name}'")
                    if name in step.inputs and not reference(step.inputs[name]):
                        if field.get("type") == "secret":
                            if credential_id(step.inputs[name]):
                                continue
                            raise ValueError(f"'{step.name or step.id}' must obtain '{name}' from a binding or device configuration")
                        contains_binding = False

                        def mark_ref(_step, _path):
                            nonlocal contains_binding
                            contains_binding = True

                        map_values(step.inputs[name], mark_ref)
                        try:
                            if not contains_binding and field.get("type") in TYPES:
                                field_value(field, step.inputs[name])
                        except ValueError as exc:
                            raise ValueError(f"'{step.name or step.id}' input '{name}': {exc}") from exc
            elif step.kind == "fields" and not step.inputs:
                raise ValueError(f"'{step.name or step.id}' needs at least one field")
            else:
                try:
                    if step.kind == "wait_event":
                        self.capability(step, definition_for=definition_for)
                    validate_logic(step, step.active_inputs())
                    if step.kind == "wait_form":
                        (form_available or published_form)(step.inputs["form_id"])
                except ValueError as exc:
                    raise ValueError(f"'{step_name(step)}': {exc}") from exc
        return trigger, steps

    def draft_json(self, draft):
        clean = draft.model_dump(mode="json")
        clean["pins"] = {step: recorded(sample) for step, sample in draft.pins.items()}
        try:
            return dump(clean)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    def list(self):
        with connect() as db:
            return [_public(row) for row in db.execute(statement("workflows.list_select"))]

    def create(self, draft: Draft):
        ident = uuid4().hex
        payload = self.draft_json(draft)
        with connect() as db:
            db.execute(statement("workflows.create_insert"), (ident, payload))
            return _public(_row(ident, db))

    async def discard_sources(self, device_ids: list[str]):
        await self.cleanup_devices(device_ids)

    async def cleanup_devices(self, candidates=None):
        if candidates is None:
            with closing(connect()) as db:
                candidates = [row["id"] for row in db.execute(
                    statement("workflows.private_device_ids")
                )]
        self.pending_cleanup.update(candidates)
        if not self.pending_cleanup:
            return
        async with self.device_lock:
            if not self.pending_cleanup:
                return
            with closing(connect()) as db, db:
                db.execute(statement("workflows.cleanup_devices_begin"))
                unused = self.pending_cleanup.copy()
                for (snapshot,) in db.execute(statement("workflows.current_snapshots")):
                    unused.difference_update(device_ids(snapshot))
                    if not unused:
                        break
                from backend.automation.state_machines import machine_device_ids
                unused.difference_update(machine_device_ids(db))
                archived = set()
                if unused:
                    for (snapshot,) in db.execute(statement("workflows.archived_snapshots")):
                        archived.update(unused.intersection(device_ids(snapshot)))
                        if archived == unused:
                            break
                unreferenced = unused - archived
                parked = unreferenced and db.execute(statement("forms.has_checkpoint")).fetchone()
                deferred = unreferenced if self.running or self.event_runs or parked else set()
                removed = []
                for ident in unreferenced - deferred:
                    row = db.execute(statement("workflows.cleanup_devices_delete"), (ident,)).fetchone()
                    if row:
                        removed.append(row["id"])
                renamed = self.archive_device_names(db, archived)
            self.pending_cleanup = deferred
            if self.on_device_renamed:
                for ident, name in renamed:
                    await self.on_device_renamed(ident, name)
            if self.detach_device:
                for ident in removed:
                    await self.detach_device(ident)

    def archive_device_names(self, db, candidates):
        if not candidates:
            return []
        names = device_name_keys(db)
        renamed = []
        for ident in sorted(candidates):
            row = db.execute(statement("workflows.archive_device_names_select"), (ident,)).fetchone()
            suffix = f" (archived {ident[:8]})"
            if row is None or row["name"].endswith(suffix):
                continue
            # Revision snapshots refer to the device ID, so its original name can be reused.
            base = row["name"].strip()
            name = base[:100 - len(suffix)] + suffix
            number = 2
            while name.lower() in names:
                counter = f" {number}"
                name = base[:100 - len(suffix) - len(counter)] + counter + suffix
                number += 1
            db.execute(statement("workflows.archive_device_names_update"), (name, ident))
            names.add(name.lower())
            renamed.append((ident, name))
        return renamed

    def save(self, workflow_id: str, draft: SaveDraft, background_tasks: BackgroundTasks):
        payload = self.draft_json(Draft(name=draft.name, steps=draft.steps, pins=draft.pins))
        with connect() as db:
            db.execute(statement("workflows.save_begin"))
            previous = _row(workflow_id, db)
            drafts = {row["id"]: Draft.model_validate_json(row["draft_json"])
                      for row in db.execute(statement("workflows.list_select"))}
            drafts[workflow_id] = draft
            try:
                check_reference_cycles(drafts, (workflow_id,))
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            changed = db.execute(statement("workflows.save_draft"),
                                 (payload, workflow_id, draft.revision))
            if not changed.rowcount:
                raise HTTPException(status_code=409, detail="This draft changed elsewhere. Reload it before saving.")
            removed = (device_ids(previous["draft_json"]) | set(draft.removed_device_ids)) - {step.device_id for step in draft.steps}
            if removed:
                background_tasks.add_task(self.cleanup_devices, removed)
            return _public(_row(workflow_id, db))

    def publish(self, workflow_id: str, payload: Publish, background_tasks: BackgroundTasks):
        with connect() as db:
            db.execute(statement("workflows.publish_begin"))
            row = _row(workflow_id, db)
            if row["revision"] != payload.revision:
                raise HTTPException(status_code=409, detail="Save or reload the latest draft before publishing")
            draft = Draft.model_validate_json(row["draft_json"])
            try:
                trigger, _ = self.validate(draft, workflow_id)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            expired = self.store_published(db, workflow_id, draft, trigger, row["revision"], True)
            candidates = device_ids(row["published_json"]) - {step.device_id for step in draft.steps}
            if candidates or expired:
                background_tasks.add_task(self.cleanup_devices, candidates | expired)
            return _public(_row(workflow_id, db))

    def store_published(self, db, workflow_id, draft, trigger, revision, enabled):
        now = time.time()
        snapshot = dump(draft.model_dump(exclude={"pins"}))
        db.execute(statement("workflows.store_published_update"),
                   (snapshot, revision, enabled, trigger.device_id, trigger.capability, now, workflow_id))
        db.execute(statement("workflows.store_published_insert"), (workflow_id, revision, now, snapshot))
        expired = db.execute(statement("workflows.expire_revisions"), (workflow_id, workflow_id))
        return {ident for (snapshot,) in expired for ident in device_ids(snapshot)}

    def revisions(self, workflow_id: str):
        with connect() as db:
            _row(workflow_id, db)
            return [dict(row) for row in db.execute(statement("workflows.revisions_select"), (workflow_id,))]

    def restore_revision(self, workflow_id: str, revision: int, payload: Publish, background_tasks: BackgroundTasks):
        with connect() as db:
            db.execute(statement("workflows.restore_revision_begin"))
            row = _row(workflow_id, db)
            if row["revision"] != payload.revision:
                raise HTTPException(status_code=409, detail="Reload the latest draft before restoring")
            archived = db.execute(statement("workflows.revision_snapshot"),
                                  (workflow_id, revision)).fetchone()
            if archived is None:
                raise HTTPException(status_code=404, detail="Published revision not found")
            draft = Draft.model_validate_json(archived["draft_json"])
            try:
                trigger, _ = self.validate(draft, workflow_id)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            new_revision = max(row["revision"], row["published_revision"] or 0) + 1
            db.execute(statement("workflows.restore_revision_update"), (new_revision + 1, workflow_id))
            expired = self.store_published(db, workflow_id, draft, trigger, new_revision, bool(row["enabled"]))
            candidates = device_ids(row["published_json"]) - {step.device_id for step in draft.steps}
            if candidates or expired:
                background_tasks.add_task(self.cleanup_devices, candidates | expired)
            return _public(_row(workflow_id, db))

    def pause(self, workflow_id: str):
        with connect() as db:
            _row(workflow_id, db)
            db.execute(statement("workflows.pause_update"), (workflow_id,))
            return _public(_row(workflow_id, db))

    def resume(self, workflow_id: str):
        with connect() as db:
            db.execute(statement("workflows.resume_begin"))
            row = _row(workflow_id, db)
            if row["enabled"]:
                return _public(row)
            if row["published_json"] is None:
                raise HTTPException(status_code=409, detail="Publish this workflow before starting it.")
            draft = Draft.model_validate_json(row["published_json"])
            try:
                self.validate(draft, workflow_id)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            db.execute(statement("workflows.resume_update"), (time.time(), workflow_id))
            return _public(_row(workflow_id, db))

    async def delete_checked(self, workflow_id: str, background_tasks: BackgroundTasks,
                             device_ids_to_discard: list[str] | None = None):
        if workflow_id in self.event_runs:
            raise HTTPException(status_code=409, detail="Cancel or finish the active workflow run before deleting it.")
        return self.delete(workflow_id, background_tasks, device_ids_to_discard)

    def delete(self, workflow_id: str, background_tasks: BackgroundTasks, device_ids_to_discard: list[str] | None = None):
        with connect() as db:
            db.execute(statement("workflows.delete_begin"))
            row = _row(workflow_id, db)
            from backend.automation.state_machines import referenced_workflow
            if referenced_workflow(db, workflow_id):
                raise HTTPException(status_code=409, detail="This subworkflow is used by a state machine")
            archived = db.execute(statement("workflows.revision_snapshots"), (workflow_id,))
            candidates = device_ids(row["draft_json"]) | device_ids(row["published_json"])
            candidates.update(ident for (snapshot,) in archived for ident in device_ids(snapshot))
            candidates.update(device_ids_to_discard or ())
            for other in db.execute(statement("workflows.list_select")):
                if other["id"] == workflow_id:
                    continue
                for snapshot in (other["draft_json"], other["published_json"]):
                    if snapshot and any(step.kind == "call" and step.capability == workflow_id
                                        for step in Draft.model_validate_json(snapshot).steps):
                        raise HTTPException(status_code=409, detail="This subworkflow is used by another workflow")
            db.execute(statement("workflows.delete_delete"), (workflow_id,))
            if candidates:
                background_tasks.add_task(self.cleanup_devices, candidates)
        return {"deleted": workflow_id}

    def runs(self, workflow_id: str, limit: int = Query(default=30, ge=1, le=30)):
        with connect() as db:
            _row(workflow_id, db)
            rows = db.execute(statement("workflows.runs_select"),
                              (workflow_id, limit)).fetchall()
            return [json.loads(row["run_json"]) for row in rows]

    async def active_run(self, workflow_id: str):
        active = self.event_runs.get(workflow_id)
        if active and active.run["workflow_id"] == workflow_id:
            result = {key: active.run[key] for key in ("id", "status", "waiting") if key in active.run}
            if active.form_context and (waiting := active.form_context.get("wait")):
                if waiting["token"] in self.form_invites and not self.form_invites[waiting["token"]][1].done():
                    snapshot = active.form_context["forms"][waiting["form_id"]]["design"]
                    result.update(form_invite=waiting["token"],
                                  form_origin=public_form_origin() if snapshot["access"] == "link" else "")
            return result
        return None

    async def cancel_run(self, workflow_id: str, run_id: str):
        active = self.event_runs.get(workflow_id)
        if not active or active.run["id"] != run_id or active.run["workflow_id"] != workflow_id:
            raise HTTPException(status_code=409, detail="This workflow run is no longer active.")
        return await self.stop_event_run(active, "cancelled")

    async def test(self, request: TestRun):
        try:
            dump(request.model_dump())
            trigger, steps = graph(request.draft, check_bindings=request.mode == "workflow")
            if request.mode != "workflow" and request.step_id not in steps:
                raise ValueError("Select a workflow step")
            if request.mode == "step" and any(
                steps[ident].kind == "gap" for ident in [request.step_id, *ancestors(steps[request.step_id], steps)]
            ):
                raise ValueError("Replace or remove empty workflow steps on this path first")
            if request.mode == "step" and any(iteration_owners(steps[request.step_id], steps)):
                raise ValueError("Run to here to test a step inside a For each loop")
            if request.mode == "step" and steps[request.step_id].kind == "merge":
                raise ValueError("Run to here to test Merge branches")
            if request.mode == "workflow":
                self.validate(request.draft, request.workflow_id, check_callers=False)
            sample = request.sample
            if sample is None and not request.replay and trigger.device_id and trigger.capability:
                previous_sample = self.trigger_samples.get((trigger.device_id, trigger.capability))
                if previous_sample is not None:
                    sample = json.loads(previous_sample)
            if sample is None and not request.replay:
                sample = request.fallback_sample
            if trigger.capability == SUBWORKFLOW_TRIGGER:
                sample = {**trigger.inputs, **(sample or {})}
            return await self.execute(request.draft, trigger, steps, sample or {}, mode=request.mode,
                                      selected=request.step_id, previous=request.previous, replay=request.replay,
                                      progress_id=request.progress_id, event_samples=request.event_samples,
                                      path=(request.workflow_id,) if request.workflow_id else ())
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    async def run_manual(self, workflow_id: str):
        with connect() as db:
            row = _row(workflow_id, db)
        if not row["enabled"]:
            raise HTTPException(status_code=409, detail="Publish or start this workflow before running it.")
        if not is_manual_trigger(row["trigger_device_id"], row["trigger_event"]):
            raise HTTPException(status_code=409, detail="This workflow starts from a device event.")
        try:
            return await self.execute_published(row, {}, None, ())
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    async def execute_published(self, row, payload, chain, path):
        ident = row["id"]
        if ident in self.event_runs:
            return {"status": "skipped"}
        draft = Draft.model_validate_json(row["published_json"])
        trigger, steps = graph(draft)
        options = dict(mode="live", selected=None, previous=None, workflow_id=ident,
                       revision=row["published_revision"], chain=chain, path=(*path, ident),
                       replay=False, progress_id=None)
        if any(step.kind == "wait_form" for step in draft.steps):
            return self.start_form_run(ident, row["published_revision"], draft, payload, chain, path).run.copy()
        if self.waits_for_events(draft):
            if self.live_counts[ident]:
                return {"status": "skipped"}
            active = self.start_event_run(
                row, draft, lambda run: execute_run(self, draft, trigger, steps, payload, event_run=run, **options)
            )
            return {**active.run}
        return await self.execute(draft, trigger, steps, payload, **options)

    def triggered(self, db, device, event):
        return db.execute(statement("workflows.triggered_select"), (device, event)).fetchall()

    async def dispatch(self, rows, payload, chain, path, *, sampled=False):
        async def deliver(row, sampled=False):
            try:
                if sampled:
                    await self.dispatch_sampled(row, payload, chain, path)
                else:
                    await self.execute_published(row, payload, chain, path)
            except Exception as exc:
                self.activity("workflow", f"Workflow could not run: {exc}", level="error", detail={"workflow_id": row["id"]})

        sampled_tasks = []
        for row in rows:
            ident = row["id"]
            if ident in self.event_runs:
                continue
            if ident in path or len(path) >= 16:
                self.activity("workflow", "Workflow stopped at a cycle or chain depth limit", level="error",
                              detail={"workflow_id": ident, "chain_id": chain})
                continue
            if (sampled or row["trigger_event"] == SAMPLED_READING) and (ident in self.sampled_runs or any(
                step["kind"] == "wait" for step in json.loads(row["published_json"])["steps"]
            )):
                sampled_tasks.append(asyncio.create_task(deliver(row, sampled=True)))
            else:
                await deliver(row)
        if sampled_tasks:
            await asyncio.gather(*sampled_tasks)

    async def dispatch_sampled(self, row, payload, chain, path):
        ident = row["id"]
        if ident in self.event_runs:
            return
        if ident in self.sampled_runs:
            # Keep the latest reading while this workflow is waiting.
            self.sampled_runs[ident] = (row["published_revision"], payload, chain, path)
            return
        self.sampled_runs[ident] = None
        try:
            while row is not None:
                await self.execute_published(row, payload, chain, path)
                pending = self.sampled_runs[ident]
                if pending is None:
                    break
                self.sampled_runs[ident] = None
                revision, payload, chain, path = pending
                with closing(connect()) as db:
                    row = db.execute(
                        statement("workflows.dispatch_sampled_select"),
                        (ident, revision),
                    ).fetchone()
        finally:
            del self.sampled_runs[ident]

    def machine_action_snapshot(self, target):
        with closing(connect()) as db:
            row = db.execute(statement("workflows.row_select"), (target,)).fetchone()
        if not row or not row["published_json"] or not row["enabled"]:
            raise ValueError("Subworkflow must be published and enabled")
        return row

    async def call_machine_action(self, row, inputs, chain, path, budget):
        ident = row["id"]
        draft = Draft.model_validate_json(row["published_json"])
        if self.waits_for_events(draft):
            if ident in self.event_runs or self.live_counts[ident]:
                raise ValueError("Subworkflow already has an active run")
            active = self.start_event_run(
                row, draft, lambda run: self.execute_subworkflow(row, inputs, live=True, chain=chain,
                                                                 path=path, budget=budget, event_run=run)
            )
            try:
                return await asyncio.shield(active.task)
            except asyncio.CancelledError:
                await self.stop_event_run(active, "interrupted")
                raise
        if ident in self.event_runs:
            raise ValueError("Subworkflow already has an active run")
        self.take_slot()
        try:
            return await self.execute_subworkflow(row, inputs, live=True, chain=chain, path=path, budget=budget)
        finally:
            self.release_slot()
            await self.finish_cleanup()

    async def call_subworkflow(self, target, inputs, *, live, chain, path, budget, parent_run, output,
                               event_run=None, event_samples=None):
        if target in path or len(path) >= 16:
            raise ValueError("Subworkflow references contain a cycle or exceed the nesting limit")
        with closing(connect()) as db:
            row = db.execute(statement("workflows.row_select"), (target,)).fetchone()
        if not row or not row["published_json"] or (live and not row["enabled"]):
            raise ValueError("Subworkflow must be published and enabled")
        return await self.execute_subworkflow(row, inputs, live=live, chain=chain, path=path, budget=budget,
                                              parent_run=parent_run, output=output, event_run=event_run,
                                              event_samples=event_samples)

    async def execute_subworkflow(self, row, inputs, *, live, chain, path, budget, parent_run=None, output=None,
                                  event_run=None, event_samples=None):
        target = row["id"]
        if target in path or len(path) >= 16:
            raise ValueError("Subworkflow references contain a cycle or exceed the nesting limit")
        draft = Draft.model_validate_json(row["published_json"])
        signature = subworkflow_signature(draft)
        if not signature or set(inputs) - signature["inputs"].keys():
            raise ValueError("Subworkflow inputs no longer match its published definition")
        trigger, steps = graph(draft)
        managed_root = event_run is not None and parent_run is None
        with self.live_execution(target if live and not managed_root else None,
                                 event_run if live and not managed_root and self.waits_for_events(draft) else None):
            return await execute_run(self, draft, trigger, steps, {**trigger.inputs, **inputs},
                                     mode="live" if live else "workflow", selected=None, previous=None,
                                     workflow_id=target if live else None, revision=row["published_revision"],
                                     chain=chain, path=(*path, target), replay=False, progress_id=None,
                                     budget=budget, parent_run=parent_run, returned=output, event_run=event_run,
                                     event_samples=event_samples)

    async def execute(self, draft, trigger, steps, payload, *, mode, selected=None, previous=None,
                      workflow_id=None, revision=None, chain=None, path=(), replay=False, progress_id=None,
                      event_samples=None):
        self.take_slot()
        try:
            with self.live_execution(workflow_id if mode == "live" else None):
                return await execute_run(self, draft, trigger, steps, payload, mode=mode, selected=selected,
                                         previous=previous, workflow_id=workflow_id, revision=revision, chain=chain, path=path,
                                         replay=replay, progress_id=progress_id, event_samples=event_samples)
        finally:
            self.release_slot()
            await self.finish_cleanup()

    def take_slot(self):
        if self.running >= MAX_EXECUTING_RUNS:
            raise ValueError("Workflow run queue is full")
        self.running += 1
        if self.running == MAX_EXECUTING_RUNS:
            self.capacity.clear()

    async def delay(self, seconds):
        if self.resetting:
            raise ValueError("PinPilot is resetting")
        wait = asyncio.create_task(asyncio.sleep(seconds))
        self.delays.add(wait)
        try:
            await wait
        except asyncio.CancelledError:
            if self.resetting:
                raise ValueError("PinPilot is resetting") from None
            raise
        finally:
            self.delays.discard(wait)

    def interrupt_for_reset(self):
        self.resetting = True
        for wait in self.delays:
            wait.cancel()

    def release_slot(self):
        self.running -= 1
        self.capacity.set()

    async def finish_cleanup(self):
        if self.pending_cleanup and not self.running and not self.event_runs:
            await self.cleanup_devices(())

    @contextmanager
    def live_execution(self, workflow_id, event_run=None):
        if workflow_id is None:
            yield
            return
        if workflow_id in self.event_runs or (event_run and self.live_counts[workflow_id]):
            raise ValueError("Subworkflow already has an active run")
        self.live_counts[workflow_id] += 1
        if event_run:
            self.event_runs[workflow_id] = event_run
        try:
            yield
        finally:
            self.live_counts[workflow_id] -= 1
            if not self.live_counts[workflow_id]:
                del self.live_counts[workflow_id]
            if event_run:
                del self.event_runs[workflow_id]

    def waits_for_events(self, draft):
        visited = set()

        def walk(snapshot, db):
            if any(step.kind == "wait_event" for step in snapshot.steps):
                return True
            for step in snapshot.steps:
                if step.kind == "call" and step.capability not in visited:
                    visited.add(step.capability)
                    row = db.execute(statement("workflows.row_select"), (step.capability,)).fetchone()
                    if row and row["published_json"] and walk(Draft.model_validate_json(row["published_json"]), db):
                        return True
            return False

        if any(step.kind == "call" for step in draft.steps):
            with closing(connect()) as db:
                return walk(draft, db)
        return any(step.kind == "wait_event" for step in draft.steps)

    def start_form_run(self, workflow_id, revision, draft, payload, chain, path, *, context=None):
        if workflow_id in self.event_runs or self.live_counts[workflow_id]:
            raise ValueError("This workflow already has an active run.")
        if context is None:
            forms = {}
            for step in draft.steps:
                if step.kind == "wait_form":
                    form_id = step.inputs["form_id"]
                    try:
                        design, key = published_form(form_id)
                    except ValueError:
                        continue
                    forms[form_id] = {"design": design.model_dump(), "key": key}
            context = {"journal": {}, "forms": forms, "draft": draft.model_dump(), "payload": payload,
                       "chain": chain, "path": path}
        trigger, steps = graph(draft)
        return self.start_event_run({"id": workflow_id, "published_revision": revision}, draft,
                                    lambda active: execute_run(
                                        self, draft, trigger, steps, payload, mode="live", selected=None,
                                        previous=None, workflow_id=workflow_id, revision=revision, chain=chain,
                                        path=(*path, workflow_id), replay=False, progress_id=None, event_run=active),
                                    form_context=context)

    def start_event_run(self, row, draft, execute, *, form_context=None):
        if self.stopping:
            raise ValueError("PinPilot is stopping")
        if sum(ident == active.run["workflow_id"] for ident, active in self.event_runs.items()) >= MAX_EVENT_RUNS:
            raise ValueError("Too many workflows are waiting to finish")
        restored = form_context is not None and "run" in form_context
        if not restored:
            self.take_slot()
        workflow_id = row["id"]
        run = {"id": uuid4().hex, "workflow_id": workflow_id, "revision": row["published_revision"],
               "started_at": time.time(), "mode": "live", "status": "running", "steps": {}}
        if restored:
            run = form_context.pop("run")
        active = EventRun(run, has_slot=not restored, form_context=form_context)

        async def deliver():
            try:
                try:
                    if restored:
                        await self.acquire_wait_slot(active)
                    active.check_cancelled()
                    return await execute(active)
                except asyncio.CancelledError:
                    if active.cancel_status == "suspended":
                        return run
                    run["status"] = active.cancel_status or "interrupted"
                except Exception as exc:
                    run.update(status="failed", error=str(exc)[:1000])
                run.pop("waiting", None)
                run["duration_ms"] = round((time.time() - run["started_at"]) * 1000)
                save_run(run, clear_form_wait=active.form_context is not None)
                self.activity("workflow", f"'{draft.name}' {run['status']}",
                              level="error" if run["status"] == "failed" else "info",
                              detail={"workflow_id": workflow_id, "run_id": run["id"]})
                return run
            finally:
                if active.has_slot:
                    self.release_slot()
                del self.event_runs[workflow_id]
                await self.finish_cleanup()

        try:
            if not restored:
                save_run(run)
        except Exception:
            self.release_slot()
            raise
        self.event_runs[workflow_id] = active
        active.task = asyncio.create_task(deliver())
        return active

    async def wait_for_event(self, active, step, seconds):
        if active is None:
            raise ValueError("The published subworkflow changed during this run. Start a new run to wait for events.")
        run = active.run
        ident = run["id"]
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        started = time.monotonic()
        deadline = started + seconds if seconds is not None else None
        wait = EventWait(step.device_id, step.capability, started, deadline, future)
        self.event_waits[ident] = wait
        run.update(status="waiting", waiting={"step_id": step.id, "device_id": step.device_id,
                                              "event": step.capability,
                                              "deadline": time.time() + seconds if seconds is not None else None})
        try:
            save_run(run)
            self.release_slot()
            active.has_slot = False
            payload = await wait_for_payload(future, deadline, time.monotonic)
        finally:
            del self.event_waits[ident]
            future.cancel()
            run.pop("waiting", None)
        run["status"] = "running"
        await self.acquire_wait_slot(active)
        return payload

    async def acquire_wait_slot(self, active):
        while self.running >= MAX_EXECUTING_RUNS:
            await self.capacity.wait()
        self.take_slot()
        active.has_slot = True

    async def wait_for_form(self, active, step, visit):
        context = active.form_context
        form_id = step.inputs["form_id"]
        if form_id not in context["forms"]:
            raise ValueError("This form is unpublished.")
        run = active.run
        wait = context.get("wait")
        if wait is None:
            seconds = step.inputs["seconds"]
            wait = {"token": secrets.token_urlsafe(24),
                    "deadline": time.time() + seconds if seconds is not None else None,
                    "form_id": form_id, "visit": visit}
            context["wait"] = wait
        if wait["visit"] != visit:
            raise ValueError("Could not restore the form wait.")
        run.update(status="waiting", waiting={"step_id": step.id, "deadline": wait["deadline"]})
        token = wait["token"]
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        self.form_invites[token] = (active, future)
        try:
            save_checkpoint(run["workflow_id"], {**context, "run": run})
            save_run(run)
            self.release_slot()
            active.has_slot = False
            if "response" in wait:
                payload = wait["response"]
            else:
                payload = await wait_for_payload(future, wait["deadline"], time.time)
            await self.acquire_wait_slot(active)
            delete_checkpoint(run["workflow_id"])
            context.pop("wait")
        finally:
            self.form_invites.pop(token, None)
            future.cancel()
            run.pop("waiting", None)
        run["status"] = "running"
        return payload

    def form_invite(self, token):
        pending = self.form_invites.get(token)
        if pending is None:
            raise ValueError("This form invitation is unavailable.")
        active, future = pending
        context = active.form_context
        wait = context["wait"]
        deadline = wait["deadline"]
        if future.done() or (deadline is not None and deadline <= time.time()) or "response" in wait:
            raise ValueError("This form invitation is unavailable.")
        snapshot = context["forms"][wait["form_id"]]
        published, key = published_form(wait["form_id"])
        if key != snapshot["key"]:
            raise ValueError("This form invitation is unavailable.")
        design = FormDesign.model_validate(snapshot["design"])
        if published.access == "admin":
            design.access = "admin"
        return design, active, future

    def submit_form_invite(self, active, future, payload):
        context = active.form_context
        wait = context["wait"]
        wait["response"] = payload
        try:
            save_checkpoint(active.run["workflow_id"], {**context, "run": active.run})
        except Exception:
            wait.pop("response")
            raise
        future.set_result(payload)

    async def stop_event_run(self, active, status):
        if active.task.done():
            return active.task.result()
        if active.cancel_status is None:
            active.cancel_status = status
            # A parked run can be woken immediately. An executing step keeps its slot
            # until its action finishes and the executor reaches a cancellation check.
            if not active.has_slot:
                active.task.cancel()
        return await asyncio.shield(active.task)

    def recover(self, *, preserve_forms=False):
        self.stopping = False
        self.capacity = asyncio.Event()
        self.capacity.set()
        self.interrupt_unfinished_runs(preserve_forms=preserve_forms)

    def recover_form_waits(self):
        with closing(connect()) as db:
            rows = db.execute(statement("forms.checkpoints")).fetchall()
        for row in rows:
            workflow_id = row["workflow_id"]
            try:
                context = json.loads(cipher().decrypt(row["checkpoint"]))
                self.start_form_run(workflow_id, context["run"]["revision"], Draft.model_validate(context["draft"]),
                                    context["payload"], context["chain"], tuple(context["path"]), context=context)
            except (InvalidToken, KeyError, ValueError):
                logging.getLogger(__name__).exception("Could not restore a form wait for workflow %s", workflow_id)
                delete_checkpoint(workflow_id)
        self.interrupt_unfinished_runs()

    def interrupt_unfinished_runs(self, *, preserve_forms=False):
        with closing(connect()) as db, db:
            durable = {row["workflow_id"] for row in db.execute(statement("forms.checkpoints"))} if preserve_forms else set()
            for row in db.execute(statement("workflow_execution.unfinished_runs")).fetchall():
                run = json.loads(row["run_json"])
                if run["workflow_id"] not in self.event_runs and run["workflow_id"] not in durable:
                    run.pop("waiting", None)
                    run.update(status="interrupted", duration_ms=round((time.time() - run["started_at"]) * 1000))
                    for step in run["steps"].values():
                        if step["status"] == "waiting":
                            step["status"] = "interrupted"
                    db.execute(statement("workflow_execution.update_run"), (dump(run), run["id"]))

    async def stop(self):
        self.stopping = True
        roots = [active for ident, active in self.event_runs.items() if active.run["workflow_id"] == ident]
        await asyncio.gather(*(self.stop_event_run(
            active, "suspended" if not self.resetting and active.form_context and active.form_context.get("wait")
            else "interrupted") for active in roots))
