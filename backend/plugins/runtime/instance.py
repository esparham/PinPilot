"""Open device instances and worker notifications."""

from __future__ import annotations

import threading
import time
from backend.plugins.base import VALUE_CHANGED
from backend.plugins.sdk import PUBLISHED_READING, ResourceClaim, script_output
from backend.plugins.core.state import ACTION_TRACE, DRAFT_ACTION, READ_STATE
from backend.plugins.core.contracts import action_inputs, field_value, fields, redact
from backend.plugins.core.interfaces import exchange_pin_reading, validate_pin_snapshot


class Instance:
    def __init__(self, package, definition, ident, options, pins, resources: list[ResourceClaim], mock, callback, *, interface_call=None, terminal_capabilities=None):
        self.package = package
        self.definition = definition
        self.args = dict(id=ident, kind=definition.kind, options=options, pins=pins, resources=resources, mock=mock)
        if definition.hardware_interface and definition.hardware_interface.get("pin_state") is True:
            self.args["pin_state"] = True
        self.callback = callback
        self.interface_call = interface_call
        # A stacked provider can call another instance of its own package while opening or handling a request.
        self.dedicated_worker = bool(interface_call and definition.hardware_interface)
        if interface_call:
            self.args["terminals"] = [terminal["id"] for terminal in definition.terminals]
            self.args["terminal_capabilities"] = terminal_capabilities or {}
        self.interface_pin_cache = {}
        self.state = None
        self.state_at = None
        self.observed_at = None
        self.status = {}
        self.worker = None
        self.worker_error = None
        self.lock = threading.RLock()
        self.closed = False
        self.ensure_open()

    def notification(self, message):
        if "worker_stopped" in message:
            self.worker_error = "Plugin worker stopped. PinPilot will reopen this instance."
            if self.callback:
                self.callback("__worker_stopped")()
            return
        try:
            if "status" in message:
                status = {key: value for key, value in message["status"].items()
                          if key in {"value", "available", "error", "status_code", "sampled_at", "ok", "field_errors", "unit", "event",
                                     "steps", "brightness", "angle", "bus", "threshold", "channel", "light"}}
                self.status = redact(self.definition.options_schema, self.args["options"], status)
            elif "reading" in message:
                if self.callback and not DRAFT_ACTION.get():
                    readings = redact(self.definition.options_schema, self.args["options"], message["reading"])
                    if not isinstance(readings, dict):
                        raise ValueError("Expected a JSON object")
                    values = {field["name"]: field_value(field, readings[field["name"]])
                              for field in self.definition.outputs
                              if field.get("history_mode") == "published" and field["name"] in readings}
                    if values:
                        self.callback(PUBLISHED_READING)(values, _pinpilot_history=True)
            elif "state" in message:
                values = self.event_values(self.definition.outputs, message["state"])
                previous = self.state
                self.state = values
                self.state_at = time.monotonic()
                self.observed_at = time.time()
                if previous is not None and previous != values:
                    self.emit(VALUE_CHANGED, values)
            elif "event" in message and not message["event"].startswith("completed_"):
                self.emit(message["event"], message.get("payload", {}))
        except (ValueError, KeyError, TypeError):
            import logging
            logging.getLogger(__name__).warning("Invalid event or state from %s", self.definition.kind)

    def event_values(self, schema, payload, *, allow_extra=False):
        clean = redact(self.definition.options_schema, self.args["options"], payload)
        if isinstance(clean, dict) and (allow_extra or self.definition.dynamic_outputs):
            names = {field["name"] for field in schema}
            return {**fields(schema, {key: value for key, value in clean.items() if key in names}),
                    **{key: value for key, value in clean.items() if key not in names}}
        return fields(schema, clean)

    def emit(self, name, payload):
        spec = next((item for item in self.definition.events if item["name"] == name), None)
        if spec is None:
            raise ValueError(f"Unknown event: {name}")
        values = self.event_values(spec.get("payload", []), payload)
        if self.callback:
            self.callback(name)(values, _pinpilot_trace=ACTION_TRACE.get(), _pinpilot_draft=DRAFT_ACTION.get())

    def ensure_open(self):
        if self.closed:
            raise RuntimeError("Device has been closed")
        if self.worker and self.worker.process.poll() is None:
            return
        self.interface_pin_cache.clear()
        package = self.package
        if self.dedicated_worker:
            worker = package.make_worker()
        else:
            worker_attr = "interface_worker" if self.definition.hardware_interface else "worker"
            with package.lock:
                worker = getattr(package, worker_attr)
                if worker is None or worker.process.poll() is not None:
                    worker = package.make_worker()
                    setattr(package, worker_attr, worker)
        ident = self.args["id"]
        with worker.lock:
            worker.listeners[ident] = self.notification
            if self.interface_call:
                worker.interface_calls[ident] = self.interface_call
        try:
            worker.call("open", **self.args)
        except (ValueError, RuntimeError) as exc:
            with worker.lock:
                worker.listeners.pop(ident, None)
                worker.interface_calls.pop(ident, None)
            if self.dedicated_worker:
                worker.close()
            raise type(exc)(redact(self.definition.options_schema, self.args["options"], str(exc))) from None
        self.worker = worker
        self.worker_error = None

    def call(self, method, *, action_schema=(), action_timeout=None, **args):
        diagnostics = script_output.get()
        start = len(diagnostics) if diagnostics is not None else 0
        try:
            timeout = action_timeout or self.package.operation_timeout(self.definition.kind, self.args["options"])
            result = self.worker.call(method, id=self.args["id"], response_timeout=timeout, **args)
            if method in {"run", "exchange"}:
                for message in result["notifications"]:
                    if action_schema:
                        message = redact(action_schema, args["parameters"], message)
                    self.notification(message)
                if "error" in result:
                    raise ValueError(result["error"])
                return result["value"]
            return result
        except (ValueError, RuntimeError) as exc:
            raise type(exc)(redact(self.definition.options_schema, self.args["options"], str(exc))) from None
        finally:
            if diagnostics is not None:
                clean = redact(self.definition.options_schema, self.args["options"], diagnostics[start:])
                diagnostics[start:] = redact(action_schema, args["parameters"], clean) if action_schema else clean

    def exchange(self, capability, values, *, extension_revision=None):
        with self.lock:
            self.ensure_open()
            endpoints = {endpoint["id"]: endpoint["pin"] for endpoint in self.definition.hardware_interface["endpoints"]}
            # Invalidate affected pins even if a transaction fails after a partial write.
            for endpoint in values:
                if endpoint in endpoints:
                    self.interface_pin_cache.pop(endpoints[endpoint], None)
            args = {"extension_revision": extension_revision} if extension_revision else {}
            result = self.call("exchange", capability=capability, values=values, draft=DRAFT_ACTION.get(), **args)
            for endpoint, value in values.items():
                reading = exchange_pin_reading(capability, value, result.get(endpoint) if isinstance(result, dict) else None)
                if reading is not None and endpoint in endpoints:
                    self.interface_pin_cache[endpoints[endpoint]] = reading
            return result

    def read_interface_pins(self):
        with self.lock:
            declared = self.definition.hardware_interface.get("pin_state")
            snapshot = self.call("interface_pin_states") if declared is not False else None
            if snapshot is None:
                if declared is True:
                    raise ValueError("Declared read_pin_states() must return a pin snapshot")
                if self.status.get("available") is False:
                    self.interface_pin_cache.clear()
                    return {"pins": {}, "status": "unavailable"}
                return {"pins": self.interface_pin_cache.copy(), "status": "ready"}
            return validate_pin_snapshot(self.definition.hardware_interface, snapshot)

    def pinpilot_action(self, name, parameters):
        with self.lock:
            spec = next((item for item in self.definition.actions if item["name"] == name), None)
            if spec is None:
                raise ValueError(f"Unknown action: {name}")
            parameters = action_inputs(spec, parameters)
            if name == READ_STATE and not spec.get("inspection_only"):
                return self.state
            self.ensure_open()
            if self.definition.hardware_interface and not spec.get("inspection_only"):
                self.interface_pin_cache.clear()
            try:
                result = self.call("run", name=name, parameters=parameters, draft=DRAFT_ACTION.get(),
                                   action_schema=spec.get("parameters", ()),
                                   action_timeout=spec.get("timeout_seconds"))
            except (ValueError, RuntimeError) as exc:
                raise type(exc)(redact(spec.get("parameters", ()), parameters, str(exc))) from None
            if "result" in spec:
                allow_extra = spec.get("dynamic_result", False)
                result = redact(spec.get("parameters", ()), parameters, result)
                values = self.event_values(spec["result"], result, allow_extra=allow_extra)
                if spec.get("publish_result") and not DRAFT_ACTION.get():
                    self.state = self.event_values(self.definition.outputs, values, allow_extra=allow_extra)
                    self.state_at = time.monotonic()
                    self.observed_at = time.time()
                return values
            return None

    def close(self):
        with self.lock:
            self.closed = True
            if self.worker:
                with self.worker.lock:
                    self.worker.listeners.pop(self.args["id"], None)
                if self.worker.process.poll() is None:
                    try:
                        self.worker.call("close", id=self.args["id"])
                    except (RuntimeError, ValueError):
                        self.worker.close()
                with self.worker.lock:
                    self.worker.interface_calls.pop(self.args["id"], None)
                if self.dedicated_worker:
                    self.worker.close()
