"""Workflow payloads, limits, and built-in capabilities."""

from __future__ import annotations

import operator
from typing import Any, Literal
from pydantic import BaseModel, Field
from backend.runtime.javascript import JS_MAX_SOURCE_CHARS

SUBWORKFLOW_TRIGGER = "__subworkflow"

WEBHOOK_TRIGGER = "__webhook_received"

WEBHOOK_SEND = "__webhook_send"

STATE_MACHINE_EVENT = "__state_machine_event"
STATE_MACHINE_ACTION = {
    "name": STATE_MACHINE_EVENT,
    "parameters": [
        {"name": "machine_id", "type": "text", "required": True},
        {"name": "event", "type": "text", "required": True},
        {"name": "payload", "type": "object", "required": False},
    ],
}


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

MAX_EVENT_WAIT_SECONDS = 300

Comparison = Literal["eq", "ne", "gt", "ge", "lt", "le"]

COMPARISONS = {"eq": operator.eq, "ne": operator.ne, "gt": operator.gt,
               "ge": operator.ge, "lt": operator.lt, "le": operator.le}

SENSITIVE_KEYS = {"password", "secret", "token", "authorization", "proxy_authorization",
                  "cookie", "set_cookie", "api_key", "api_key_value", "x_api_key", "x_pinpilot_token"}

class Case(BaseModel):
    id: str = Field(pattern=r"^case_[1-9][0-9]{0,5}$")
    name: str = Field(default="", max_length=60)
    comparison: Comparison = "eq"

class Rule(BaseModel):
    id: str = Field(pattern=r"^rule_[1-9][0-9]{0,5}$")
    comparison: Comparison = "eq"

class StepPosition(BaseModel):
    x: int = Field(ge=-20_000, le=20_000)
    y: int = Field(ge=-20_000, le=20_000)

class Step(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(default="", max_length=100)
    kind: Literal["trigger", "action", "fields", "if", "show", "switch", "transform", "foreach", "wait", "wait_event", "merge", "gap", "call", "return"]
    after: str | None = None
    merge_from: list[str] = Field(default_factory=list, max_length=MAX_STEPS - 2)
    route: str = Field(default="next", pattern=r"^(next|true|false|default|each|received|timeout|case_[1-9][0-9]{0,5})$")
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
        if self.kind == "wait_event":
            return ("received", "timeout")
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
    workflow_id: str | None = None
    mode: Literal["step", "through", "workflow"]
    step_id: str | None = None
    sample: dict[str, Any] | None = None
    fallback_sample: dict[str, Any] | None = None
    event_samples: dict[str, dict[str, Any]] = Field(default_factory=dict, max_length=MAX_STEPS)
    previous: dict[str, dict[str, Any]] = Field(default_factory=dict)
    replay: bool = False
    progress_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$")
