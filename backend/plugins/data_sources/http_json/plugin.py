"""Built-in PinPilot HTTP request source.

Calls an HTTP endpoint on demand and publishes the parts of the response an
automation can bind to. A source can publish many named ports: field mappings
handle the common case, and a custom JavaScript transform handles everything
else. See ``backend/plugins/response_map.py`` for the engine.
"""

from __future__ import annotations

import json
import time
from typing import Any

from backend.plugins.data_sources.http_json.request import extract_paths, request_options, request_sample
from backend.plugins.core.response_map import SELECTED_VALUE, MappingError, build_ports, fields_from_options, port_definitions
from backend.plugins.runtime.driver_runtime import source_hooks
from backend.plugins.sdk import PUBLISHED_READING

STATUS_CODE = "status_code"
OK = "ok"
ERROR = "error"
RESPONSE_BODY = "response_body"
STATUS = "status"


class HttpJsonSource:
    def __init__(self, options: dict[str, Any], publish_reading=None):
        # Validate the complete request while the device is being saved. Waiting
        # for the first poll would accept broken JSON or credentials and leave a
        # source that can only report errors.
        request_options(options)
        self.options = options
        self.publish_reading = publish_reading
        self.reference_response = bool(options.get("_reference_response"))
        self.response_body = None
        self.state: dict[str, Any] = {
            STATUS_CODE: None,
            OK: False,
            ERROR: "Waiting for first request",
        }

    def sample(self, inputs):
        try:
            sample = request_sample(self.options, inputs)
        except Exception as exc:  # noqa: BLE001 - surfaced to the UI as source status
            error = str(exc)
            if token := (inputs or {}).get("bearer_token"):
                error = error.replace(token, "[redacted]")
            self.state = {
                STATUS_CODE: None,
                OK: False,
                ERROR: error[:300],
            }
            return self.state

        ports, field_errors = build_ports(sample["data"], self.options)
        data = sample["data"]
        self.response_body = data if len(json.dumps(data, ensure_ascii=False).encode("utf-8")) <= 128_000 else None
        # ``value`` is kept for anything that reads a single scalar from a source
        # (the legacy contract and generic device cards); the named ports are the
        # real interface.
        primary = ports.get(SELECTED_VALUE)
        if primary is None and len(ports) == 1:
            primary = next(iter(ports.values()))

        ok = sample[STATUS_CODE] < 400 if self.reference_response else sample[OK]
        if self.reference_response:
            ports = {STATUS: sample[STATUS_CODE], **ports}

        error: str | None = None
        if field_errors:
            error = "; ".join(f"{name}: {message}" for name, message in field_errors.items())[:300]
        elif not ok:
            error = f"HTTP {sample[STATUS_CODE]}"

        self.state = {
            STATUS_CODE: sample[STATUS_CODE],
            OK: ok and not field_errors,
            ERROR: error,
            "value": primary,
            "ports": ports,
            "field_errors": field_errors,
            "sampled_at": time.monotonic(),
        }
        if self.publish_reading:
            status = {} if self.reference_response else {key: self.state[key] for key in (STATUS_CODE, OK, ERROR)}
            self.publish_reading({**status, **ports})
        return self.state

    def pinpilot_action(self, name, parameters):
        state = self.sample(parameters)
        if not state[OK]:
            raise ValueError(state[ERROR] or "HTTP request failed")
        if self.reference_response:
            return state["ports"]
        return {RESPONSE_BODY: self.response_body,
                **{name: state[name] for name in (STATUS_CODE, OK, ERROR)}, **state["ports"]}


def create_http_json(*, pins, options, on_event):
    return HttpJsonSource(options, on_event(PUBLISHED_READING) if on_event else None)

def dynamic_outputs(options: dict[str, Any]) -> list[FieldSpec]:
    """Ports this configured source will publish, for the automation builder.

    Declared fields are known up front; JavaScript-produced ports are only known
    after a run, so the frontend unions this list with the live ``ports`` keys.
    """
    try:
        ports = port_definitions(fields_from_options(options))
        if options.get("_reference_response"):
            ports.insert(0, output(STATUS, "HTTP status", FieldType.INTEGER))
        return [{**port, "history_mode": "published"} for port in ports]
    except Exception:  # noqa: BLE001 - a half-built source should not break the catalog
        return []



def preview(kind, options):
    """Read a draft once and return the response needed by the HTTP editor."""
    sample = request_sample(options)
    fields, ports, field_errors = [], {}, {}
    try:
        fields = fields_from_options(options)
        ports, field_errors = build_ports(sample["data"], options)
    except MappingError as exc:
        field_errors = {"__fields__": str(exc)}
    return {**sample, "paths": extract_paths(sample["data"]), "fields": fields,
            "ports": ports, "field_errors": field_errors}


resolve, open_device = source_hooks(__file__, create_http_json, dynamic_outputs=dynamic_outputs)
