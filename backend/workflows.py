"""Workflow drafts, published revisions, and execution over configured devices."""

from __future__ import annotations

import asyncio
import json
import operator
import time
from collections import OrderedDict
from contextlib import closing
from typing import Any, Literal
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from backend.auth import require_user
from backend.db import connect, device_name_keys
from backend.javascript import JS_MAX_SOURCE_CHARS, run_js_function
from backend.plugins.base import SAMPLED_READING
from backend.plugins.v2 import TYPES, field_value, redact as redact_options
from backend.sensor_history import RECORD, RECORD_SPEC, numeric_ports
from backend.mqtt_bridge import MQTT_ACTION, MQTT_PUBLISH, MQTT_TRIGGER, topic_name
from backend.timed_triggers import SCHEDULE, THRESHOLD, interval_seconds, next_occurrence, trigger_config, validate_schedule, validate_threshold

WEBHOOK_TRIGGER = "__webhook_received"
WEBHOOK_SEND = "__webhook_send"
WEBHOOK_ACTION = {
    "name": WEBHOOK_SEND,
    "parameters": [
        {"name": "url", "type": "text", "required": True},
        {"name": "body", "type": "json", "required": False, "nullable": True},
        {"name": "headers", "type": "object", "required": False},
        {"name": "credential_id", "type": "text", "required": False},
    ],
}

MAX_STEPS = 50
MAX_BYTES = 256_000
MAX_RUN_BYTES = 2_000_000
MAX_LOOP_ITEMS = 100
MAX_STEP_EXECUTIONS = 1000
MAX_TRIGGER_SAMPLES = 64
Comparison = Literal["eq", "ne", "gt", "ge", "lt", "le"]
COMPARISONS = {"eq": operator.eq, "ne": operator.ne, "gt": operator.gt,
               "ge": operator.ge, "lt": operator.lt, "le": operator.le}
SENSITIVE_KEYS = {"password", "secret", "token", "authorization", "proxy_authorization",
                  "cookie", "set_cookie", "api_key", "api_key_value", "x_api_key", "x_pinpilot_token"}


def valid_webhook_url(url):
    try:
        parts = urlsplit(url)
        return parts.scheme in {"http", "https"} and bool(parts.hostname) and parts.username is None
    except ValueError:
        return False


class Case(BaseModel):
    id: str = Field(pattern=r"^case_[1-9][0-9]{0,5}$")
    name: str = Field(default="", max_length=60)
    comparison: Comparison = "eq"


class Rule(BaseModel):
    id: str = Field(pattern=r"^rule_[1-9][0-9]{0,5}$")
    comparison: Comparison = "eq"


class StepPosition(BaseModel):
    x: int = Field(ge=0, le=20_000)
    y: int = Field(ge=0, le=20_000)


class Step(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(default="", max_length=100)
    kind: Literal["trigger", "action", "fields", "if", "show", "switch", "transform", "foreach", "wait", "merge", "gap"]
    after: str | None = None
    merge_from: list[str] = Field(default_factory=list, max_length=MAX_STEPS - 2)
    route: str = Field(default="next", pattern=r"^(next|true|false|default|each|case_[1-9][0-9]{0,5})$")
    device_id: str | None = None
    capability: str | None = None
    inputs: dict[str, Any] = Field(default_factory=dict)
    comparison: Comparison = "eq"
    condition_mode: Literal["comparison", "javascript", "all", "any", "cases", "match"] = "comparison"
    condition_js: str = Field(default="", max_length=JS_MAX_SOURCE_CHARS)
    cases: list[Case] = Field(default_factory=list, max_length=20)
    rules: list[Rule] = Field(default_factory=list, max_length=20)
    position: StepPosition | None = None

    def uses_shared_value(self):
        return self.kind == "switch" or (self.kind == "if" and self.condition_mode == "match")

    def active_inputs(self):
        if self.kind != "if":
            return self.inputs
        grouped = {f"{rule.id}_{side}" for rule in self.rules for side in ("left", "right")}
        cases = {f"{case.id}_{side}" for case in self.cases for side in ("left", "right")}
        if self.uses_shared_value():
            inactive = grouped | cases | {"left", "right", "data"}
        elif self.condition_mode == "cases":
            inactive = grouped | {"left", "right", "data"}
        elif self.condition_mode in {"all", "any"}:
            inactive = cases | {"left", "right", "data"}
        else:
            inactive = cases | grouped | ({"left", "right"} if self.condition_mode == "javascript" else {"data"})
        if self.cases and not self.uses_shared_value():
            inactive.update(("value", *(case.id for case in self.cases)))
        return {name: value for name, value in self.inputs.items() if name not in inactive}

    def routes(self):
        if self.uses_shared_value() or (self.kind == "if" and self.condition_mode == "cases"):
            return ("default", *(case.id for case in self.cases))
        if self.kind == "if":
            return ("true", "false")
        if self.kind == "foreach":
            return ("each", "next")
        return ("next",)

    def connections(self):
        if self.after is not None:
            yield self.after, self.route
        for source in self.merge_from:
            yield source, "next"


class Draft(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    steps: list[Step] = Field(default_factory=list, max_length=MAX_STEPS)
    pins: dict[str, dict[str, Any]] = Field(default_factory=dict)


class SaveDraft(Draft):
    revision: int = Field(ge=1)
    removed_device_ids: list[str] = Field(default_factory=list)


class Publish(BaseModel):
    revision: int = Field(ge=1)


class TestRun(BaseModel):
    draft: Draft
    mode: Literal["step", "through", "workflow"]
    step_id: str | None = None
    sample: dict[str, Any] | None = None
    fallback_sample: dict[str, Any] | None = None
    previous: dict[str, dict[str, Any]] = Field(default_factory=dict)
    replay: bool = False
    progress_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$")


def dump(value):
    encoded = json.dumps(value, allow_nan=False, ensure_ascii=False)
    if len(encoded.encode()) > MAX_BYTES:
        raise ValueError("Workflow data exceeds 256 KB")
    return encoded


def redact(value):
    if isinstance(value, dict):
        return {key: "[redacted]" if key.lower().replace("-", "_") in SENSITIVE_KEYS else redact(item)
                for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def recorded(value):
    clean = redact(value)
    try:
        dump(clean)
    except ValueError:
        return {"notice": "Output exceeds the inspection limit"}
    return clean


def lookup(data, path):
    for part in path:
        if isinstance(data, list) and type(part) is int and 0 <= part < len(data):
            data = data[part]
        elif isinstance(data, dict) and isinstance(part, str) and part in data:
            data = data[part]
        else:
            raise ValueError(f"Output field is missing at '{part}'")
    return data


def coerce_binding(port, value, target_type, *, allow_null=False):
    if value is None and not allow_null:
        raise ValueError(f"Source value '{port}' is missing")
    if value is None:
        return None
    if target_type in {"text", "string"}:
        return json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value)
    if target_type in {"number", "integer"}:
        if isinstance(value, bool):
            raise ValueError(f"Source value '{port}' is not numeric")
        numeric_value = float(value)
        if target_type == "integer":
            if not numeric_value.is_integer():
                raise ValueError(f"Source value '{port}' is not an integer")
            return int(numeric_value)
        return numeric_value
    if target_type == "boolean" and not isinstance(value, bool):
        if isinstance(value, str) and value.lower() in {"true", "1", "yes", "on"}:
            return True
        if isinstance(value, str) and value.lower() in {"false", "0", "no", "off"}:
            return False
        raise ValueError(f"Source value '{port}' is not a boolean")
    return value


def resolve_action_input(field, entry, value):
    if reference(entry):
        value = coerce_binding(field["name"], value, field.get("type"),
                               allow_null=field.get("nullable", False) or field.get("type") == "json")
    if field.get("type") in TYPES:
        field_value(field, value)
    return value


def reference(value):
    return isinstance(value, dict) and set(value) == {"$ref"}


def is_manual_trigger(device_id, capability):
    return device_id is None and capability == "manual"


def map_values(value, resolve):
    if reference(value):
        ref = value["$ref"]
        if (not isinstance(ref, dict) or not isinstance(ref.get("step"), str)
                or not isinstance(ref.get("path"), list) or len(ref["path"]) > 64
                or any(type(part) not in (str, int) for part in ref["path"])):
            raise ValueError("Invalid step output binding")
        return resolve(ref["step"], ref["path"])
    if isinstance(value, dict):
        return {key: map_values(item, resolve) for key, item in value.items()}
    if isinstance(value, list):
        return [map_values(item, resolve) for item in value]
    return value


def ancestors(step, steps, *, bindings=False):
    visiting = set()
    visited = {}

    def walk(node):
        if node.id in visiting:
            raise ValueError("Workflow connections contain a cycle")
        if node.id in visited:
            return visited[node.id]
        visiting.add(node.id)
        paths = []
        for parent, _ in node.connections():
            if parent not in steps:
                raise ValueError(f"Step '{step_name(node)}' has a missing connection")
            paths.append({parent} | walk(steps[parent]))
        visiting.remove(node.id)
        visited[node.id] = (set.intersection(*paths) if bindings else set.union(*paths)) if paths else set()
        return visited[node.id]

    return walk(step)


def iteration_owners(step, steps):
    while step.after is not None:
        if step.route == "each":
            yield step.after
        step = steps[step.after]


def graph(draft, *, check_bindings=True):
    steps = {step.id: step for step in draft.steps}
    if check_bindings and any(step.kind == "gap" for step in draft.steps):
        raise ValueError("Replace or remove empty workflow steps first")
    triggers = [step for step in draft.steps if step.kind == "trigger"]
    if len(steps) != len(draft.steps) or len(triggers) != 1:
        raise ValueError("A workflow needs one trigger and unique step IDs")
    trigger = triggers[0]
    if trigger.after is not None:
        raise ValueError("The trigger must be the first step")
    for step in draft.steps:
        chain = ancestors(step, steps)
        if step.merge_from and step.kind != "merge":
            raise ValueError("Only Merge branches can connect to additional steps")
        if step.id == trigger.id:
            continue
        if trigger.id not in chain:
            raise ValueError(f"Step '{step.name or step.id}' must connect to the trigger")
        if step.after is None:
            raise ValueError(f"Step '{step_name(step)}' needs a primary connection")
        for parent_id, route in step.connections():
            parent = steps[parent_id]
            if parent.kind != "gap" and route not in parent.routes():
                raise ValueError(f"Connect '{step_name(step)}' to an available branch on '{step_name(parent)}'")
        if step.kind == "merge":
            sources = [parent for parent, _ in step.connections()]
            if len(set(sources)) != len(sources):
                raise ValueError(f"'{step_name(step)}' needs distinct branch connections")
            scope = tuple(iteration_owners(step, steps))
            if any(tuple(iteration_owners(steps[source], steps)) != scope for source in step.merge_from):
                raise ValueError(f"'{step_name(step)}' can only merge outputs within the same loop scope")
        for group in (step.cases, step.rules):
            if len({entry.id for entry in group}) != len(group):
                raise ValueError(f"'{step_name(step)}' has duplicate cases or rules")
        if step.kind == "show" and (set(step.inputs) != {"value"} or not reference(step.inputs["value"])):
            raise ValueError(f"'{step_name(step)}' requires an output from an earlier step")

        def check(source, path):
            if source not in allowed:
                raise ValueError(f"Step '{step.name or step.id}' can only use outputs from earlier steps on its path")
            origin = steps[source]
            while origin.kind == "wait":
                origin = steps[origin.after]
            available = {"trigger": {"payload"}, "action": {"result", "state"}}.get(origin.kind, {"result"})
            if path and path[0] not in available:
                raise ValueError(f"Step '{step.name or step.id}' references an unknown output section")

        if check_bindings:
            allowed = ancestors(step, steps, bindings=True)
            map_values(step.active_inputs(), check)
    return trigger, steps


def _row(ident, db):
    row = db.execute("SELECT * FROM workflows WHERE id=?", (ident,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return row


def device_ids(snapshot):
    steps = json.loads(snapshot)["steps"] if snapshot else []
    return {step["device_id"] for step in steps if step.get("device_id")}


def _public(row):
    schedule = trigger_config(row) if row["trigger_event"] == SCHEDULE else None
    next_run = next_occurrence(schedule, time.time()) if schedule and row["enabled"] else None
    return {"id": row["id"], "draft": json.loads(row["draft_json"]), "revision": row["revision"], "next_run": next_run,
            "schedule_interval_seconds": interval_seconds(schedule) if schedule and schedule["mode"] == "interval" else None,
            "schedule_timezone": schedule["timezone"] if schedule and schedule["mode"] != "interval" else None,
            "published_revision": row["published_revision"], "enabled": bool(row["enabled"]),
            "published_device_ids": sorted(device_ids(row["published_json"])),
            "webhook_trigger": row["trigger_event"] == WEBHOOK_TRIGGER,
            "manual_trigger": is_manual_trigger(row["trigger_device_id"], row["trigger_event"])}


def step_name(step: Step):
    return step.name or step.capability or {"show": "Show result", "foreach": "For each", "wait": "Wait",
                                          "merge": "Merge branches"}.get(step.kind, step.kind)


def validate_logic(step, inputs):
    keys = set(inputs)
    if step.kind == "merge":
        if not step.merge_from or keys:
            raise ValueError("Connect at least two branch outputs")
    elif step.uses_shared_value():
        if not step.cases or keys != {"value", *(case.id for case in step.cases)}:
            raise ValueError("Set a value to match and fill in each case")
    elif step.kind == "if":
        if step.condition_mode == "javascript":
            if not step.condition_js.strip() or keys - {"data"}:
                raise ValueError("Write a JavaScript condition with one optional data input")
        elif step.condition_mode in {"all", "any"}:
            if not step.rules or keys != {f"{rule.id}_{side}" for rule in step.rules for side in ("left", "right")}:
                raise ValueError("Complete both values in each comparison rule")
        elif step.condition_mode == "cases":
            if not step.cases or keys != {f"{case.id}_{side}" for case in step.cases for side in ("left", "right")}:
                raise ValueError("Complete both comparison values in each case")
        elif keys != {"left", "right"}:
            raise ValueError("A condition requires both comparison values")
    elif step.kind == "transform":
        if not step.condition_js.strip() or keys - {"data"}:
            raise ValueError("Write a JavaScript transform with one optional data input")
    elif step.kind == "foreach" and keys != {"items"}:
        raise ValueError("Choose an array for For each")
    elif step.kind == "wait":
        seconds = inputs.get("seconds")
        if keys != {"seconds"} or type(seconds) not in (int, float) or not 0 <= seconds <= 300:
            raise ValueError("Wait duration must be a number from 0 to 300 seconds")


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
        self.detach_device = detach_device
        self.on_device_renamed = on_device_renamed
        self.device_lock = device_lock if device_lock is not None else asyncio.Lock()
        self.pending_cleanup: set[str] = set()
        self.router = APIRouter(prefix="/api/workflows", dependencies=[Depends(require_user)])
        for path, handler, method in (
            ("", self.list, "GET"), ("", self.create, "POST"), ("/test", self.test, "POST"),
            ("/batch", self.create_batch, "POST"),
            ("/cleanup-sources", self.discard_sources, "POST"),
            ("/capture", self.capture, "GET"), ("/{workflow_id}", self.save, "PUT"),
            ("/{workflow_id}/publish", self.publish, "POST"), ("/{workflow_id}/pause", self.pause, "POST"),
            ("/{workflow_id}/resume", self.resume, "POST"),
            ("/{workflow_id}/run", self.run_manual, "POST"),
            ("/{workflow_id}/runs", self.runs, "GET"),
            ("/{workflow_id}/revisions", self.revisions, "GET"),
            ("/{workflow_id}/revisions/{revision}/restore", self.restore_revision, "POST"),
            ("/{workflow_id}", self.delete, "DELETE"),
        ):
            self.router.add_api_route(path, handler, methods=[method])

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

    def capture_event(self, device_id, event, payload):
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

    def capability(self, step):
        if step.kind == "trigger" and step.capability == WEBHOOK_TRIGGER and step.device_id is None:
            return {"name": WEBHOOK_TRIGGER}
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
                definition = self.definition(step.device_id)
            except (KeyError, ValueError) as exc:
                raise ValueError("Threshold device is unavailable") from exc
            if step.inputs["port"] not in numeric_ports(definition):
                raise ValueError("Select a numeric port published by the threshold device")
            return {"name": THRESHOLD}
        if not step.device_id or not step.capability:
            raise ValueError(f"Select a device and {'event' if step.kind == 'trigger' else 'action'} for '{step.name or step.id}'")
        try:
            definition = self.definition(step.device_id)
        except (KeyError, ValueError) as exc:
            raise ValueError(f"Device for '{step.name or step.id}' is unavailable") from exc
        if step.kind == "action" and step.capability == RECORD and numeric_ports(definition):
            port = step.inputs.get("port")
            if isinstance(port, str) and port not in numeric_ports(definition):
                raise ValueError("Select a numeric port to record")
            return RECORD_SPEC
        choices = definition.events if step.kind == "trigger" else definition.actions
        spec = next((item for item in choices if item["name"] == step.capability), None)
        if spec is None:
            raise ValueError(f"'{step.name or step.id}' references an unavailable device capability")
        return spec

    def validate(self, draft):
        trigger, steps = graph(draft)
        manual = is_manual_trigger(trigger.device_id, trigger.capability)
        if not manual:
            self.capability(trigger)
        for step in draft.steps:
            if manual and step.id != trigger.id:
                def check_manual_binding(source, path):
                    if source == trigger.id and len(path) > 1:
                        raise ValueError(f"'{step_name(step)}' uses a trigger field that Manual does not supply. Choose another input for this step.")

                map_values(step.active_inputs(), check_manual_binding)
            if step.kind == "action":
                action = self.capability(step)
                fields = {field["name"]: field for field in action.get("parameters", [])}
                extra = set(step.inputs) - fields.keys()
                if extra:
                    raise ValueError(f"'{step.name or step.id}' has an unknown input: {', '.join(sorted(extra))}")
                for name, field in fields.items():
                    if field.get("required", "default" not in field) and name not in step.inputs:
                        raise ValueError(f"'{step.name or step.id}' requires '{name}'")
                    if name in step.inputs and not reference(step.inputs[name]):
                        if field.get("type") == "secret":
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
                    validate_logic(step, step.active_inputs())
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
            return [_public(row) for row in db.execute("SELECT * FROM workflows ORDER BY rowid DESC")]

    def create(self, draft: Draft):
        return self.create_batch([draft])[0]

    def create_batch(self, drafts: list[Draft]):
        if not 1 <= len(drafts) <= 3:
            raise HTTPException(status_code=422, detail="Submit one to three workflow drafts")
        payloads = [(uuid4().hex, self.draft_json(draft)) for draft in drafts]
        with connect() as db:
            db.executemany("INSERT INTO workflows(id,draft_json) VALUES(?,?)", payloads)
            return [_public(_row(ident, db)) for ident, _ in payloads]

    async def discard_sources(self, device_ids: list[str]):
        await self.cleanup_devices(device_ids)

    async def cleanup_devices(self, candidates=None):
        if candidates is None:
            with closing(connect()) as db:
                candidates = [row["id"] for row in db.execute(
                    "SELECT id FROM devices WHERE json_extract(config_json, '$.workflow_only') = 1"
                )]
        self.pending_cleanup.update(candidates)
        if not self.pending_cleanup:
            return
        async with self.device_lock:
            if not self.pending_cleanup:
                return
            with closing(connect()) as db, db:
                db.execute("BEGIN IMMEDIATE")
                unused = self.pending_cleanup.copy()
                for (snapshot,) in db.execute("""SELECT draft_json FROM workflows
                                                 UNION ALL SELECT published_json FROM workflows"""):
                    unused.difference_update(device_ids(snapshot))
                    if not unused:
                        break
                archived = set()
                if unused:
                    for (snapshot,) in db.execute("SELECT draft_json FROM workflow_revisions"):
                        archived.update(unused.intersection(device_ids(snapshot)))
                        if archived == unused:
                            break
                unreferenced = unused - archived
                deferred = unreferenced if self.running else set()
                removed = []
                for ident in unreferenced - deferred:
                    row = db.execute("""DELETE FROM devices WHERE id=?
                                        AND json_extract(config_json, '$.workflow_only') = 1 RETURNING id""", (ident,)).fetchone()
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
            row = db.execute("""SELECT name FROM devices WHERE id=?
                                AND json_extract(config_json, '$.workflow_only') = 1""", (ident,)).fetchone()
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
            db.execute("UPDATE devices SET name=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (name, ident))
            names.add(name.lower())
            renamed.append((ident, name))
        return renamed

    def save(self, workflow_id: str, draft: SaveDraft, background_tasks: BackgroundTasks):
        payload = self.draft_json(Draft(name=draft.name, steps=draft.steps, pins=draft.pins))
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = _row(workflow_id, db)
            changed = db.execute("UPDATE workflows SET draft_json=?, revision=revision+1 WHERE id=? AND revision=?",
                                 (payload, workflow_id, draft.revision))
            if not changed.rowcount:
                raise HTTPException(status_code=409, detail="This draft changed elsewhere. Reload it before saving.")
            removed = (device_ids(previous["draft_json"]) | set(draft.removed_device_ids)) - {step.device_id for step in draft.steps}
            if removed:
                background_tasks.add_task(self.cleanup_devices, removed)
            return _public(_row(workflow_id, db))

    def publish(self, workflow_id: str, payload: Publish, background_tasks: BackgroundTasks):
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = _row(workflow_id, db)
            if row["revision"] != payload.revision:
                raise HTTPException(status_code=409, detail="Save or reload the latest draft before publishing")
            draft = Draft.model_validate_json(row["draft_json"])
            try:
                trigger, _ = self.validate(draft)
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
        db.execute("""UPDATE workflows SET published_json=?,published_revision=?,enabled=?,
                      trigger_device_id=?,trigger_event=?,trigger_armed_at=? WHERE id=?""",
                   (snapshot, revision, enabled, trigger.device_id, trigger.capability, now, workflow_id))
        db.execute("INSERT OR REPLACE INTO workflow_revisions VALUES(?,?,?,?)", (workflow_id, revision, now, snapshot))
        expired = db.execute("""DELETE FROM workflow_revisions WHERE workflow_id=? AND revision NOT IN
                                (SELECT revision FROM workflow_revisions WHERE workflow_id=? ORDER BY revision DESC LIMIT 10)
                                RETURNING draft_json""", (workflow_id, workflow_id))
        return {ident for (snapshot,) in expired for ident in device_ids(snapshot)}

    def revisions(self, workflow_id: str):
        with connect() as db:
            _row(workflow_id, db)
            return [dict(row) for row in db.execute("""SELECT revision,published_at FROM workflow_revisions
                        WHERE workflow_id=? ORDER BY revision DESC""", (workflow_id,))]

    def restore_revision(self, workflow_id: str, revision: int, payload: Publish, background_tasks: BackgroundTasks):
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = _row(workflow_id, db)
            if row["revision"] != payload.revision:
                raise HTTPException(status_code=409, detail="Reload the latest draft before restoring")
            archived = db.execute("SELECT draft_json FROM workflow_revisions WHERE workflow_id=? AND revision=?",
                                  (workflow_id, revision)).fetchone()
            if archived is None:
                raise HTTPException(status_code=404, detail="Published revision not found")
            draft = Draft.model_validate_json(archived["draft_json"])
            try:
                trigger, _ = self.validate(draft)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            new_revision = max(row["revision"], row["published_revision"] or 0) + 1
            db.execute("UPDATE workflows SET revision=? WHERE id=?", (new_revision + 1, workflow_id))
            expired = self.store_published(db, workflow_id, draft, trigger, new_revision, bool(row["enabled"]))
            candidates = device_ids(row["published_json"]) - {step.device_id for step in draft.steps}
            if candidates or expired:
                background_tasks.add_task(self.cleanup_devices, candidates | expired)
            return _public(_row(workflow_id, db))

    def pause(self, workflow_id: str):
        with connect() as db:
            _row(workflow_id, db)
            db.execute("UPDATE workflows SET enabled=0 WHERE id=?", (workflow_id,))
            return _public(_row(workflow_id, db))

    def resume(self, workflow_id: str):
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = _row(workflow_id, db)
            if row["enabled"]:
                return _public(row)
            if row["published_json"] is None:
                raise HTTPException(status_code=409, detail="Publish this workflow before starting it.")
            draft = Draft.model_validate_json(row["published_json"])
            try:
                self.validate(draft)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from exc
            db.execute("UPDATE workflows SET enabled=1,trigger_armed_at=? WHERE id=?", (time.time(), workflow_id))
            return _public(_row(workflow_id, db))

    def delete(self, workflow_id: str, background_tasks: BackgroundTasks, device_ids_to_discard: list[str] | None = None):
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = _row(workflow_id, db)
            archived = db.execute("SELECT draft_json FROM workflow_revisions WHERE workflow_id=?", (workflow_id,))
            candidates = device_ids(row["draft_json"]) | device_ids(row["published_json"])
            candidates.update(ident for (snapshot,) in archived for ident in device_ids(snapshot))
            candidates.update(device_ids_to_discard or ())
            db.execute("DELETE FROM workflows WHERE id=?", (workflow_id,))
            if candidates:
                background_tasks.add_task(self.cleanup_devices, candidates)
        return {"deleted": workflow_id}

    def runs(self, workflow_id: str, limit: int = Query(default=30, ge=1, le=30)):
        with connect() as db:
            _row(workflow_id, db)
            rows = db.execute("SELECT run_json FROM workflow_runs WHERE workflow_id=? ORDER BY rowid DESC LIMIT ?",
                              (workflow_id, limit)).fetchall()
            return [json.loads(row["run_json"]) for row in rows]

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
                self.validate(request.draft)
            sample = request.sample
            if sample is None and not request.replay and trigger.device_id and trigger.capability:
                previous_sample = self.trigger_samples.get((trigger.device_id, trigger.capability))
                if previous_sample is not None:
                    sample = json.loads(previous_sample)
            if sample is None and not request.replay:
                sample = request.fallback_sample
            return await self.execute(request.draft, trigger, steps, sample or {}, mode=request.mode,
                                      selected=request.step_id, previous=request.previous, replay=request.replay,
                                      progress_id=request.progress_id)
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
        draft = Draft.model_validate_json(row["published_json"])
        trigger, steps = graph(draft)
        return await self.execute(draft, trigger, steps, payload, mode="live", workflow_id=row["id"],
                                  revision=row["published_revision"], chain=chain, path=(*path, row["id"]))

    def triggered(self, db, device, event):
        return db.execute("""SELECT * FROM workflows WHERE enabled=1 AND trigger_device_id=? AND trigger_event=?
                             ORDER BY rowid""", (device, event)).fetchall()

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
                        "SELECT * FROM workflows WHERE id=? AND enabled=1 AND published_revision=?",
                        (ident, revision),
                    ).fetchone()
        finally:
            del self.sampled_runs[ident]

    async def execute(self, draft, trigger, steps, payload, *, mode, selected=None, previous=None,
                      workflow_id=None, revision=None, chain=None, path=(), replay=False, progress_id=None):
        if self.running >= 16:
            raise ValueError("Workflow run queue is full")
        self.running += 1
        try:
            return await self._execute(draft, trigger, steps, payload, mode=mode, selected=selected,
                                       previous=previous, workflow_id=workflow_id, revision=revision, chain=chain, path=path,
                                       replay=replay, progress_id=progress_id)
        finally:
            self.running -= 1
            if self.pending_cleanup and not self.running:
                await self.cleanup_devices(())

    async def _execute(self, draft, trigger, steps, payload, *, mode, selected, previous,
                       workflow_id, revision, chain, path, replay, progress_id):
        ident = uuid4().hex
        started = time.time()
        live = mode == "live"
        pins = {} if live else draft.pins
        data = {trigger.id: {"payload": payload}, **(previous or {}), **pins}
        if live or trigger.id not in pins:
            data[trigger.id] = {"payload": payload}
        statuses = {}
        inspection_steps = set()
        payload_bytes = 0
        executions = 0
        loop_scopes = {step.id: tuple(iteration_owners(step, steps)) for step in draft.steps}
        dependencies = {step.id: ancestors(step, steps) for step in draft.steps}
        binding_sources = {step.id: ancestors(step, steps, bindings=True) for step in draft.steps}
        completed_routes = {}
        children = {}
        for step in draft.steps:
            if step.kind != "merge":
                children.setdefault(step.after, []).append(step)
        run = {"id": ident, "workflow_id": workflow_id, "revision": revision, "mode": mode,
               "started_at": started, "status": "running", "steps": statuses, "trigger_id": trigger.id}
        needed = set(steps)
        if mode == "step":
            needed = {selected}
        elif mode == "through":
            needed = {selected, *dependencies[selected]}
            full_loops = {step.id for step in draft.steps if step.kind == "foreach"
                          and (step.id == selected or any((step.id, "next") in steps[ident].connections()
                                                          for ident in needed))}
            needed.update(ident for ident, owners in loop_scopes.items() if full_loops.intersection(owners))
        if any(steps[ident].kind == "gap" for ident in needed):
            raise ValueError("Replace or remove empty workflow steps on this path first")
        merges = sorted((step for step in draft.steps if step.kind == "merge" and step.id in needed),
                        key=lambda step: len(dependencies[step.id]))
        for step in merges:
            validate_logic(step, step.inputs)

        async def run_merges(owner):
            for step in merges:
                if next(iter(loop_scopes[step.id]), None) != owner:
                    continue
                if any(statuses.get(source, {}).get("status") == "failed" for source in dependencies[step.id]):
                    continue
                if any(completed_routes.get(source) == route for source, route in step.connections()):
                    await visit(step)

        async def report_step(step_id, running):
            if self.on_step_progress and (workflow_id or progress_id):
                await self.on_step_progress({
                    "workflow_id": workflow_id, "progress_id": progress_id, "run_id": ident,
                    "step_id": step_id, "running": running,
                })

        async def visit(step):
            nonlocal payload_bytes, executions
            if step.id not in needed:
                return
            stamp = time.monotonic()
            ready = False
            selected_route = "next"
            status = {"status": "succeeded", "name": step_name(step)}
            fields = []
            inputs = {}
            case_condition = step.kind == "if" and step.condition_mode == "cases"
            shared_value = step.uses_shared_value()
            statuses[step.id] = status
            try:
                await report_step(step.id, True)
                executions += 1
                if executions > MAX_STEP_EXECUTIONS:
                    raise ValueError(f"A workflow run can execute up to {MAX_STEP_EXECUTIONS} steps")
                if step.id in pins and step.kind != "foreach":
                    status["status"] = "pinned"
                elif step.kind != "trigger":
                    allowed = binding_sources[step.id]
                    action = self.capability(step) if step.kind == "action" else {}
                    inspecting = step.kind == "show" or action.get("inspection_only")
                    scripted_condition = step.kind == "if" and step.condition_mode == "javascript"
                    if inspecting:
                        inspection_steps.add(step.id)
                        status["name"] = step.name or action.get("label") or status["name"]

                    def resolve(source, pieces):
                        if source not in allowed:
                            raise ValueError("Choose an output from an earlier step on this path")
                        if source not in data:
                            earlier = steps[source]
                            name = step_name(earlier)
                            if not earlier.name and earlier.kind in {"trigger", "action"}:
                                try:
                                    name = self.capability(earlier).get("label") or name
                                except ValueError:
                                    pass
                            raise ValueError(f"Run the earlier step '{name}' to supply this input")
                        if (not live and not replay and source == trigger.id and trigger.device_id
                                and len(pieces) > 1 and pieces[0] == "payload" and data[source].get("payload") == {}):
                            raise ValueError(f"Trigger sample is missing '{pieces[1]}'. Capture an event or enter a sample.")
                        if inspecting:
                            return lookup(redact(data[source]), pieces)
                        value = lookup(data[source], pieces)
                        if not live and value == "[redacted]":
                            raise ValueError("This output is redacted. Supply a test value for this input.")
                        return value

                    active_inputs = step.active_inputs()

                    def resolve_input(field_name):
                        try:
                            inputs[field_name] = map_values(active_inputs[field_name], resolve)
                        except ValueError as exc:
                            status["input_errors"] = {field_name: str(exc)}
                            raise ValueError(f"Input '{field_name}': {exc}") from exc
                        return inputs[field_name]

                    if not case_condition:
                        for field_name in active_inputs:
                            resolve_input(field_name)
                    if not inspecting and not scripted_condition and step.kind not in {"foreach", "transform"}:
                        status["inputs"] = inputs
                    validate_logic(step, active_inputs if case_condition else inputs)
                    if step.kind == "action":
                        values = {**inputs}
                        fields = action.get("parameters", [])
                        for field in fields:
                            name = field["name"]
                            if "inputs" in status and field.get("type") == "secret" and name in inputs:
                                # Preserve the in-memory value for invocation while masking inspection.
                                status["inputs"] = {**status["inputs"], name: "[redacted]"}
                            value = values.get(name)
                            try:
                                if name in values:
                                    values[name] = resolve_action_input(field, step.inputs.get(name), value)
                            except (ValueError, TypeError) as exc:
                                status["input_errors"] = {name: str(exc)}
                                raise ValueError(f"Input '{name}': {exc}") from exc
                        if replay:
                            if step.id not in (previous or {}):
                                raise ValueError("Replay requires a recorded output or a fixture for this action")
                            data[step.id] = previous[step.id]
                        else:
                            data[step.id] = await self.invoke(step.device_id, step.capability, values, chain or ident, path, not live)
                            if diagnostic := data[step.id].pop("script_output", None):
                                status["script_output"] = redact_options(fields, inputs, diagnostic)
                    elif case_condition:
                        branch, name = "default", "Default"
                        for index, case in enumerate(step.cases, start=1):
                            left = resolve_input(f"{case.id}_left")
                            right = resolve_input(f"{case.id}_right")
                            if COMPARISONS[case.comparison](left, right):
                                branch, name = case.id, case.name.strip() or f"Case {index}"
                                break
                        data[step.id] = {"result": {"matched": branch != "default", "branch": branch, "case": name}}
                    elif shared_value:
                        value = inputs["value"]
                        encoded_value = json.dumps(value, sort_keys=True)
                        branch, name = "default", "Default"
                        for index, case in enumerate(step.cases, start=1):
                            target = inputs[case.id]
                            if case.comparison in {"eq", "ne"}:
                                equal = encoded_value == json.dumps(target, sort_keys=True)
                                matched = equal if case.comparison == "eq" else not equal
                            else:
                                matched = COMPARISONS[case.comparison](value, target)
                            if matched:
                                branch, name = case.id, case.name.strip() or f"Case {index}"
                                break
                        result = {"value": value, "branch": branch, "case": name}
                        if step.kind == "if":
                            result["matched"] = branch != "default"
                        data[step.id] = {"result": result}
                    elif step.kind == "if":
                        if scripted_condition:
                            matched = await asyncio.to_thread(run_js_function, step.condition_js, inputs.get("data"), "condition")
                        elif step.condition_mode in {"all", "any"}:
                            combine = all if step.condition_mode == "all" else any
                            matched = combine(COMPARISONS[rule.comparison](inputs[f"{rule.id}_left"], inputs[f"{rule.id}_right"])
                                              for rule in step.rules)
                        else:
                            matched = COMPARISONS[step.comparison](inputs["left"], inputs["right"])
                        data[step.id] = {"result": {"matched": matched}}
                    elif step.kind == "transform":
                        raw = await asyncio.to_thread(run_js_function, step.condition_js, inputs.get("data"), "transform",
                                                      allow_null=True)
                        if not isinstance(raw, str):
                            raise ValueError("transform(data) must return a JSON value")
                        data[step.id] = {"result": {"value": json.loads(raw)}}
                    elif step.kind == "merge":
                        branches = {source: data[source] for source, route in step.connections()
                                    if completed_routes.get(source) == route}
                        data[step.id] = {"result": {"branches": branches}}
                        status["output"] = recorded({"result": {"branches": {
                            source: statuses[source].get("output", output) for source, output in branches.items()
                        }}})
                    elif step.kind == "wait":
                        previous_output = resolve(step.after, [])
                        await asyncio.sleep(inputs["seconds"])
                        data[step.id] = previous_output
                        parent_output = statuses.get(step.after, {}).get("output")
                        status["output"] = recorded(previous_output) if parent_output is None else parent_output
                    elif step.kind == "foreach":
                        items = inputs["items"]
                        if not isinstance(items, list):
                            raise ValueError("For each needs an array")
                        if len(items) > MAX_LOOP_ITEMS:
                            raise ValueError(f"For each can process up to {MAX_LOOP_ITEMS} items")
                        inspection_steps.add(step.id)
                        iterations = []
                        body = [ident for ident, owners in loop_scopes.items() if step.id in owners and ident in needed]
                        if body:
                            completed_routes[step.id] = "each"
                            for index, item in enumerate(items):
                                for body_id in body:
                                    statuses.pop(body_id, None)
                                    completed_routes.pop(body_id, None)
                                    if body_id not in pins:
                                        data.pop(body_id, None)
                                data[step.id] = {"result": {"item": item, "index": index}}
                                for child in children.get(step.id, ()):
                                    if child.route == "each":
                                        await visit(child)
                                        if any(statuses.get(ident, {}).get("status") == "failed" for ident in body):
                                            break
                                await run_merges(step.id)
                                iteration = {
                                    body_id: {key: entry[key] for key in ("name", "status", "output", "error") if key in entry}
                                    for body_id in body if (entry := statuses.get(body_id)) is not None
                                    and loop_scopes[body_id][0] == step.id
                                }
                                iterations.append({"index": index, "steps": iteration})
                                if any(statuses.get(ident, {}).get("status") == "failed" for ident in body):
                                    status["output"] = recorded({"result": {"count": len(items), "iterations": iterations}})
                                    raise ValueError(f"For each stopped on item {index + 1}")
                        data[step.id] = {"result": {"count": len(items), "iterations": iterations}}
                    elif step.kind == "show":
                        data[step.id] = {"result": inputs["value"]}
                    else:
                        data[step.id] = {"result": inputs}
                if shared_value or case_condition:
                    selected_route = lookup(data[step.id], ["result", "branch"])
                elif step.kind == "if":
                    selected_route = "true" if lookup(data[step.id], ["result", "matched"]) else "false"
                payload_bytes += len(dump(data[step.id]).encode())
                if payload_bytes > MAX_RUN_BYTES:
                    raise ValueError("Workflow outputs exceed the run size limit")
                if "output" not in status:
                    status["output"] = recorded(redact_options(fields, inputs, data[step.id]))
                ready = True
            except Exception as exc:
                completed_routes.pop(step.id, None)
                data.pop(step.id, None)
                error = redact_options(fields, inputs, str(exc))[:1000] or type(exc).__name__
                if diagnostic := getattr(exc, "script_output", None):
                    status["script_output"] = redact_options(fields, inputs, diagnostic)
                if "input_errors" in status:
                    status["input_errors"] = redact_options(fields, inputs, status["input_errors"])
                status.update(status="failed", error=error)
            finally:
                if "inputs" in status:
                    status["inputs"] = recorded(redact_options(fields, inputs, status["inputs"]))
                status["duration_ms"] = round((time.monotonic() - stamp) * 1000)
                await report_step(step.id, False)
            if ready and mode != "step":
                completed_routes[step.id] = selected_route
                for child in children.get(step.id, ()):
                    if child.route == selected_route:
                        await visit(child)

        await visit(steps[selected] if mode == "step" else trigger)
        if mode != "step":
            await run_merges(None)
        for step in steps:
            if step in needed and step not in statuses:
                statuses[step] = {"status": "skipped", "name": step_name(steps[step])}
        run["status"] = "failed" if any(item["status"] == "failed" for item in statuses.values()) else "succeeded"
        run["duration_ms"] = round((time.time() - started) * 1000)
        if live:
            try:
                encoded = dump(run)
            except ValueError:
                # Prioritize display steps when their source outputs would duplicate the snapshot.
                summaries = {key: {k: v for k, v in item.items() if k not in {"inputs", "output"}}
                             for key, item in statuses.items()}
                displays = {key: item for key, item in statuses.items() if key in inspection_steps}
                try:
                    encoded = dump({**run, "steps": {**summaries, **displays}})
                except ValueError:
                    encoded = dump({**run, "steps": summaries})
            with connect() as db:
                inserted = db.execute("""INSERT INTO workflow_runs(id,workflow_id,run_json)
                                         SELECT ?,id,? FROM workflows WHERE id=?""", (ident, encoded, workflow_id))
                if inserted.rowcount:
                    db.execute("""DELETE FROM workflow_runs WHERE workflow_id=? AND rowid NOT IN
                                  (SELECT rowid FROM workflow_runs WHERE workflow_id=? ORDER BY rowid DESC LIMIT 30)""",
                               (workflow_id, workflow_id))
            self.activity("workflow", f"'{draft.name}' {run['status']}",
                          level="error" if run["status"] == "failed" else "info",
                          detail={"workflow_id": workflow_id, "run_id": ident})
        return run
