"""Package installation, typed device contracts and supervised plugin workers."""

from __future__ import annotations

import io
from collections.abc import Sequence
from contextvars import ContextVar
import json
import math
import os
from pathlib import Path, PurePosixPath
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from uuid import uuid4
from urllib.parse import urlsplit
import zipfile

from backend.plugins.base import SAMPLED_READING, VALUE_CHANGED, DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldSpec, FieldType, FieldValueSpec
from backend.plugins.interfaces import declarations
from backend.plugins.sdk import PUBLISHED_READING, ResolveOverrides, ResourceClaim, script_output

ID = re.compile(r"[a-z][a-z0-9_.-]{0,79}\Z")
FIELD = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]{0,79}\Z")
TYPES = {
    FieldType.BOOLEAN, FieldType.INTEGER, FieldType.NUMBER, FieldType.TEXT,
    FieldType.STRING, FieldType.ARRAY, FieldType.OBJECT, FieldType.JSON, FieldType.SECRET,
}
LIMIT = 2_000_000
ACTION_TRACE = ContextVar("plugin_action_trace", default=(None, ()))
DRAFT_ACTION = ContextVar("plugin_draft_action", default=False)
PROJECT = Path(__file__).resolve().parents[2]


def visible(field: FieldValueSpec, values):
    condition = field.get("show_if")
    return condition is None or values.get(condition["field"]) == condition["equals"]


def fields(spec: Sequence[FieldSpec], values, *, partial=False):
    if not isinstance(values, dict):
        raise ValueError("Expected a JSON object")
    declared = {field["name"]: field for field in spec}
    if values.keys() - declared.keys():
        raise ValueError("Unexpected field: " + ", ".join(sorted(values.keys() - declared.keys())))
    candidate = {**{name: f["default"] for name, f in declared.items() if "default" in f}, **values}
    result = {}
    for name, field in declared.items():
        if not visible(field, candidate):
            continue
        if name not in candidate:
            if not partial and field.get("required", False):
                raise ValueError(f"{field.get('label', name)} is required")
            continue
        if field.get("required") and field["type"] in {"text", "string", "secret"} and candidate[name] == "":
            raise ValueError(f"{field.get('label', name)} is required")
        result[name] = field_value(field, candidate[name])
    return result


def action_inputs(spec, inputs):
    return fields([{**field, "required": field.get("required", "default" not in field)}
                   for field in spec.get("parameters", [])], inputs)


def field_value(field: FieldValueSpec, value):
    if value is None and field.get("nullable"):
        return value
    kind = field["type"]
    valid = {
        "boolean": lambda: type(value) is bool,
        "integer": lambda: type(value) is int,
        "number": lambda: type(value) in (int, float) and math.isfinite(value),
        "text": lambda: isinstance(value, str),
        "string": lambda: isinstance(value, str),
        "secret": lambda: isinstance(value, str),
        "array": lambda: isinstance(value, list),
        "object": lambda: isinstance(value, dict),
        "json": lambda: True,
    }
    if not valid[kind]():
        raise ValueError(f"{field.get('label', field.get('name', 'Value'))} must be {kind}")
    if kind in {"number", "integer"} and not field.get("min", -math.inf) <= value <= field.get("max", math.inf):
        raise ValueError(f"{field.get('name')} is outside its allowed range")
    if field.get("options") and value not in [item["value"] for item in field["options"]]:
        raise ValueError(f"{field.get('name')} is outside its allowed choices")
    if kind == "object" and "fields" in field:
        return fields(field["fields"], value)
    if kind == "array" and "items" in field:
        return [field_value(field["items"], item) for item in value]
    return value


def public_options(schema, values):
    result = dict(values)
    for field in schema:
        name = field["name"]
        if name in result:
            if field["type"] == "secret":
                del result[name]
            else:
                result[name] = _public_value(field, result[name])
    return result


def _public_value(field, value):
    if field["type"] == "secret":
        return None
    if isinstance(value, dict) and "fields" in field:
        return public_options(field["fields"], value)
    if isinstance(value, list) and "items" in field:
        return [_public_value(field["items"], item) for item in value]
    return value


def merge_options(schema, saved, draft):
    result = dict(draft)
    for field in schema:
        name = field["name"]
        if name not in saved:
            continue
        if field["type"] == "secret" and name not in result:
            result[name] = saved[name]
        elif "fields" in field and isinstance(saved[name], dict) and isinstance(result.get(name), dict):
            result[name] = merge_options(field["fields"], saved[name], result[name])
    return result


def configuration_options(kind, options):
    retired = {"script_source": "input", "http_json_source": "interval_seconds", "file_reader_v2": "poll_interval_ms"}
    name = retired.get(kind)
    if name and isinstance(options, dict) and name in options:
        return {key: value for key, value in options.items() if key != name}
    return options


def _named(items, location, schemas=()):
    if not isinstance(items, list):
        raise ValueError(f"{location}: expected a list of declarations")
    seen = set()
    for entry in items:
        name = entry["name"]
        if not isinstance(name, str) or not FIELD.fullmatch(name):
            raise ValueError(f"{location}: invalid declaration name {name!r}. Use 1–80 letters, digits or underscores, starting with a letter or underscore.")
        if name in seen:
            raise ValueError(f"{location}: duplicate declaration {name!r}")
        seen.add(name)
        for key in schemas:
            _field_specs(entry.get(key, []), f"{location}.{name}.{key}")
    return items


def _field_specs(items, location):
    for field in _named(items, location):
        _field_spec(field, f"{location}.{field['name']}")
    return items


def _field_spec(field, location):
    if field["type"] not in TYPES:
        raise ValueError(f"Unknown field type: {field['type']}")
    if "fields" in field:
        _field_specs(field["fields"], f"{location}.fields")
    if "items" in field:
        _field_spec(field["items"], f"{location}.items")
    if "default" in field:
        if field["type"] == "secret":
            raise ValueError("Secret fields cannot declare defaults")
        field_value(field, field["default"])


def _status_output(spec, outputs, location, *, plural=False):
    if not isinstance(spec, dict) or spec.keys() - {"output", "labels", "format"}:
        raise ValueError(f"{location}: expected an output name or an output declaration")
    output = next((field for field in outputs if field["name"] == spec.get("output")), None)
    if output is None or output["type"] == "secret" or output.get("hidden") or output.get("workflow_only"):
        raise ValueError(f"{location}: output must name a visible output")
    labels = spec.get("labels", {})
    if (not isinstance(labels, dict) or labels.keys() - {"true", "false"}
            or any(not isinstance(value, str) or not value.strip() for value in labels.values())):
        raise ValueError(f"{location}: labels must map true and false to non-empty text")
    if "labels" in spec and output["type"] != "boolean":
        raise ValueError(f"{location}: labels require a boolean output")
    format_name = spec.get("format", "text")
    if format_name not in ("percent", "rgb", "text", "count") or (format_name == "count" and not plural):
        raise ValueError(f"{location}: invalid format")
    if format_name in ("percent", "count") and output["type"] not in ("number", "integer"):
        raise ValueError(f"{location}: percent and count require a numeric output")
    if format_name == "rgb" and output["type"] != "array":
        raise ValueError(f"{location}: rgb requires an array output")
    return output["name"]


def _status_spec(status, outputs, location):
    if not isinstance(status, dict):
        raise ValueError(f"{location}: invalid status declaration")
    text_keys = {"message", "waiting", "error"}
    texts = [status[key] for key in status.keys() & text_keys]
    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError(f"{location}: status text must be a non-empty string")
    if "outputs" in status:
        entries = status["outputs"]
        if status.keys() - text_keys - {"outputs"} or not isinstance(entries, list) or not entries:
            raise ValueError(f"{location}: outputs must be a non-empty list and replace the single-output fields")
        names = [
            _status_output({"output": entry} if isinstance(entry, str) else entry, outputs, f"{location}.outputs[{index}]")
            for index, entry in enumerate(entries)
        ]
        if len(set(names)) != len(names):
            raise ValueError(f"{location}: outputs must be unique")
    else:
        _status_output({key: value for key, value in status.items() if key not in text_keys}, outputs, location, plural=True)
    return status


def _control_specs(controls, actions, outputs, location):
    if not isinstance(controls, list):
        raise ValueError(f"{location}: expected a list of controls")
    for control in controls:
        if not isinstance(control, dict):
            raise ValueError(f"{location}: expected a control object")
        kind = control.get("type", "action")
        if kind not in ("action", "toggle", "hold", "range", "color"):
            raise ValueError(f"{location}: unknown control type")
        action = next((item for item in actions if item["name"] == control.get("action")), None)
        if action is None:
            raise ValueError(f"{location}: control must reference a declared action")
        if kind in ("toggle", "range", "color"):
            output = next((item for item in outputs if item["name"] == control.get("output")), None)
            if output is None or output["type"] == "secret" or output.get("hidden") or output.get("workflow_only"):
                raise ValueError(f"{location}: control must reference a visible output")
        if kind == "action":
            continue
        parameter = control.get("parameter")
        if kind == "toggle" and parameter is None:
            off = next((item for item in actions if item["name"] == control.get("off_action")), None)
            if off is None:
                raise ValueError(f"{location}: toggle needs a boolean parameter or an off action")
            action_inputs(off, {})
        else:
            expected = {"toggle": ("boolean",), "hold": ("boolean",),
                        "range": ("number", "integer"), "color": ("text", "string")}[kind]
            field = next((item for item in action.get("parameters", []) if item["name"] == parameter), None)
            if field is None or field["type"] not in expected:
                raise ValueError(f"{location}: control parameter must have type {' or '.join(expected)}")
        if any(field.get("required", "default" not in field) for field in action.get("parameters", [])
               if field["name"] != parameter):
            raise ValueError(f"{location}: quick control cannot supply extra required parameters")
    return tuple(controls)


def _pin_ui(spec, count, location):
    if not isinstance(spec, dict):
        raise ValueError(f"{location}: expected an object")
    labels = spec.get("labels", [])
    if not isinstance(labels, list) or len(labels) > count or any(not isinstance(label, str) for label in labels):
        raise ValueError(f"{location}: expected a label list in pin order")
    if "hint" in spec and not isinstance(spec["hint"], str):
        raise ValueError(f"{location}: hint must be text")
    warnings = spec.get("warnings", {})
    if not isinstance(warnings, dict) or any(not pin.isdecimal() or not isinstance(label, str)
                                            for pin, label in warnings.items()):
        raise ValueError(f"{location}: warnings must map BCM pin numbers to text")
    return spec


def _path(root, name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or not path.parts:
        raise ValueError(f"Invalid package path: {name}")
    return root.joinpath(*path.parts)


def _https_url(value):
    if not isinstance(value, str) or any(character.isspace() or character == "\\" for character in value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme == "https" and bool(url.hostname) and url.username is None
    except ValueError:
        return False


def _localized_text(value):
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, dict) and "en" in value and all(
        isinstance(text, str) and text.strip() for text in value.values()
    )


def attribution(metadata, *, strict=False):
    result = {}
    for key in ("author", "author_url", "repository_url"):
        if key not in metadata or metadata[key] == "":
            continue
        value = metadata[key]
        valid = isinstance(value, str) and 0 < len(value.strip()) <= (120 if key == "author" else 2048)
        if valid and key.endswith("_url"):
            valid = _https_url(value)
        if valid:
            result[key] = value.strip()
        elif strict:
            raise ValueError(f"{key} must be " + ("an HTTPS URL" if key.endswith("_url") else "a name up to 120 characters"))
    return result


class Package:
    def __init__(self, root, *, builtin=False):
        self.root = root
        self.builtin = builtin
        self.metadata = json.loads((root / "plugin.json").read_text())
        meta = self.metadata
        self.id = meta["plugin_id"]
        if meta["protocol"] != 2 or not ID.fullmatch(self.id):
            raise ValueError("Expected protocol 2 and a valid plugin ID")
        if not _path(root, meta["entry"]).is_file() or not meta["entry"].endswith(".py"):
            raise ValueError("Python entry point does not exist")
        self.downloads = meta.get("downloads", {})
        if not isinstance(self.downloads, dict):
            raise ValueError("downloads must map filenames to package files")
        for filename, asset in self.downloads.items():
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,159}", filename) or not isinstance(asset, str):
                raise ValueError(f"Invalid download: {filename!r}")
            self.download_path(filename)
        self.devices = {}
        self.worker = None
        self.interface_worker = None
        self.lock = threading.RLock()
        for spec in meta["devices"]:
            kind = spec["kind"]
            if not isinstance(kind, str) or not FIELD.fullmatch(kind) or kind.lower() != kind:
                raise ValueError(f"Invalid device kind: {kind!r}. Use 1–80 lowercase letters, digits or underscores, starting with a letter or underscore.")
            if kind in self.devices:
                raise ValueError(f"Duplicate device kind: {kind!r}")
            runtime_kind = spec.get("runtime_kind", kind)
            if not isinstance(runtime_kind, str) or not FIELD.fullmatch(runtime_kind):
                raise ValueError(f"Invalid runtime kind for {kind}")
            if spec["category"] not in {"hardware", "source"}:
                raise ValueError("Category must be hardware or source")
            _field_specs(spec.get("options", []), f"{kind}.options")
            allowed_panels = {"setup", "source" if spec["category"] == "source" else "live"}
            for panel, asset in spec.get("panels", {}).items():
                if (panel not in allowed_panels
                        or not isinstance(asset, str) or not asset.endswith(".html") or not _path(root / "web", asset).is_file()):
                    raise ValueError(f"Invalid panel: {asset}")
            self.contract(kind, spec=spec)
            self.devices[kind] = spec
        if not self.devices:
            raise ValueError("A package must declare a device")

    def download_path(self, filename):
        root = self.root.resolve() / "downloads"
        path = _path(root, self.downloads[filename]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Missing package download: {filename}")
        return path

    def setup_help(self, spec, actions):
        if "setup_help" not in spec:
            return None
        help_spec = spec["setup_help"]
        location = f"{spec['kind']}.setup_help"
        if not isinstance(help_spec, dict) or not all(
            _localized_text(help_spec.get(key)) for key in ("title", "description")
        ):
            raise ValueError(f"{location}: expected a title and description")
        raw_links = help_spec.get("links", [])
        if not isinstance(raw_links, list):
            raise ValueError(f"{location}: expected a list of links")
        links = []
        for link in raw_links:
            if not isinstance(link, dict) or not _localized_text(link.get("label")):
                raise ValueError(f"{location}: each link needs a label")
            filename = link.get("download")
            if isinstance(filename, str) and filename in self.downloads and "url" not in link:
                links.append({"label": link["label"], "url": f"/api/plugin-downloads/{self.id}/{filename}",
                              "download": filename})
            elif "download" not in link and _https_url(link.get("url")):
                links.append({"label": link["label"], "url": link["url"]})
            else:
                raise ValueError(f"{location}: link must specify an HTTPS URL or a declared download")
        setup_actions = _named(help_spec.get("actions", []), f"{location}.actions")
        for action in setup_actions:
            target = next((item for item in actions if item["name"] == action["name"]), {})
            if (not target.get("hidden") or target.get("sample_interval_ms") or target.get("parameters")
                    or not all(_localized_text(action.get(key)) for key in ("label", "confirm"))):
                raise ValueError(f"{location}: setup buttons need a label, confirmation, and a hidden manual action without parameters")
        return {"title": help_spec["title"], "description": help_spec["description"], "links": links,
                "actions": setup_actions}

    def contract(self, kind, *, spec=None, overrides=None):
        spec = spec if spec is not None else self.devices[kind]
        resolved = {**spec, **(overrides or {})}
        if "poll_interval_ms" in resolved:
            raise ValueError("Replace poll_interval_ms with a Schedule workflow and a read action")
        if any(field.get("name") == "poll_interval_ms" for field in spec.get("options", [])):
            raise ValueError("Remove the poll_interval_ms option and schedule the read action in Automations")
        outputs = _field_specs(resolved.get("outputs", []), f"{kind}.outputs")
        status = _status_spec(spec["status"], outputs, f"{kind}.status") if "status" in spec else None
        if any(field.get("history_mode", "sampled") not in ("sampled", "published") for field in outputs):
            raise ValueError("Invalid output history mode")
        actions = _named(resolved.get("actions", []), f"{kind}.actions", ("parameters", "result"))
        controls = _control_specs(spec.get("controls", []), actions, outputs, f"{kind}.controls")
        events = list(_named(resolved.get("events", []), f"{kind}.events", ("payload",)))
        declared_events = {event["name"] for event in events}

        def add_host_event(name, label, payload, **options):
            if name in declared_events:
                raise ValueError(f"{kind}.events: {name!r} is generated by PinPilot. Remove it from the manifest.")
            events.append({"name": name, "label": label, "payload": payload, **options})
        for action in actions:
            if action["name"] == READ_STATE and not (action.get("inspection_only") and "result" in action):
                raise ValueError(f"{READ_STATE} must be an inspection action with a result schema")
            timeout = action.get("timeout_seconds", 15)
            if type(timeout) is not int or not 1 <= timeout <= 60:
                raise ValueError("An action timeout must be an integer between 1 and 60 seconds")
            interval = action.get("sample_interval_ms")
            if interval is not None and (type(interval) is not int or not 100 <= interval <= 3_600_000
                                         or any(f.get("required", "default" not in f) for f in action.get("parameters", []))):
                raise ValueError("A measurement action needs an interval between 100 and 3600000 ms and no required inputs")
        if sum("sample_interval_ms" in item for item in actions) > 1:
            raise ValueError("Declare only one measurement action per device")
        if not any(action["name"] == READ_STATE or not action.get("hidden") for action in actions):
            actions = [*actions, {"name": READ_STATE, "label": "Read current state", "result": outputs}]
        if outputs and not any(action.get("publish_result") for action in actions):
            add_host_event(VALUE_CHANGED, "Value changed", outputs)
        for action in actions:
            if "result" in action and action["name"] != READ_STATE and not action.get("inspection_only"):
                add_host_event(f"completed_{action['name']}", f"{action['label']} completed",
                               [field for field in action["result"] if not field.get("workflow_only")])
        pins = spec.get("pin_roles", [])
        raw_direction = spec.get("direction", DeviceDirection.BIDIRECTIONAL)
        try:
            direction = DeviceDirection.SOURCE if spec["category"] == "source" else DeviceDirection(raw_direction)
        except ValueError:
            raise ValueError(f"Invalid device direction for {kind}: {raw_direction!r}") from None
        if direction == DeviceDirection.SOURCE:
            for action in actions:
                if action.get("sample_interval_ms"):
                    payload = [field for field in action.get("result", []) if not field.get("workflow_only")]
                    if payload:
                        add_host_event(SAMPLED_READING, "Reading received", payload, sample_from_outputs=True)
                    break
        hardware_interface, terminals = declarations(spec, kind)
        disabled_endpoints = resolved.get("disabled_endpoints", [])
        disabled_capabilities = resolved.get("disabled_capabilities", [])
        if disabled_endpoints or disabled_capabilities:
            endpoints = hardware_interface["endpoints"] if hardware_interface else []
            remaining = []
            for key, disabled, known in (
                ("disabled_endpoints", disabled_endpoints, {endpoint["id"] for endpoint in endpoints}),
                ("disabled_capabilities", disabled_capabilities, {
                    capability for endpoint in endpoints for capability in endpoint["capabilities"]
                }),
            ):
                if not isinstance(disabled, list) or any(not isinstance(value, str) or value not in known for value in disabled):
                    raise ValueError(f"{kind}.{key}: expected names declared by the interface")
            for endpoint in endpoints:
                if endpoint["id"] in disabled_endpoints:
                    continue
                capabilities = [cap for cap in endpoint["capabilities"] if cap not in disabled_capabilities]
                if capabilities:
                    remaining.append({**endpoint, "capabilities": capabilities})
            hardware_interface = {**hardware_interface, "endpoints": remaining}
        return DeviceDefinition(
            hardware_interface=hardware_interface, terminals=terminals,
            setup_help=self.setup_help(spec, actions),
            kind=kind, name=spec["name"], direction=direction,
            interface=spec.get("interface", DeviceInterface.GPIO if pins else DeviceInterface.VIRTUAL),
            pins=len(pins), pin_roles=tuple(pins),
            description=spec.get("description", ""), options_schema=tuple(spec.get("options", [])),
            events=tuple(events), actions=tuple(actions), outputs=tuple(outputs),
            pin_constraints=spec.get("pin_constraints", {}), icon=spec.get("icon", ""),
            bundled=self.builtin,
            dynamic_outputs=bool(spec.get("dynamic_outputs")),
            setup_editor=spec.get("setup_editor", ""),
            status=status,
            controls=controls, pin_ui=_pin_ui(spec.get("pin_ui", {}), len(pins), f"{kind}.pin_ui"),
            protocol=2, preview=spec.get("preview", False), panels={name: f"/api/plugin-assets/{self.id}/{asset}" for name, asset in spec.get("panels", {}).items()},
        )

    def declaration(self):
        return DevicePlugin(self.id, self.metadata["name"], self.metadata["version"],
                            tuple(self.contract(kind) for kind in self.devices))

    def make_worker(self):
        gpio = any(spec.get("pin_roles") or spec.get("interface") == "spi" for spec in self.devices.values())
        return Worker(self.root, gpio=gpio)

    def public_schema(self, kind):
        return self.devices[kind].get("options", [])

    def call(self, method, **args):
        with self.lock:
            if self.worker is None or self.worker.process.poll() is not None:
                self.worker = self.make_worker()
            worker = self.worker
        return worker.call(method, **args)

    def resolve(self, kind, raw, worker=None):
        schema = self.devices[kind].get("options", [])
        raw = configuration_options(kind, raw)
        if self.builtin:
            from backend.plugins.options import coerce_options

            raw = coerce_options(schema, raw)
        options = fields(schema, raw)
        try:
            call = worker.call if worker else self.call
            overrides: ResolveOverrides = call("resolve", kind=kind, options=options) or {}
        except (RuntimeError, ValueError) as exc:
            raise type(exc)(redact(schema, options, str(exc))) from None
        if overrides.keys() - {"outputs", "actions", "events", "resources", "disabled_endpoints", "disabled_capabilities"}:
            raise ValueError("Invalid instance definition override")
        contract = self.contract(kind, overrides=overrides)
        return options, contract, overrides.get("resources", self.devices[kind].get("resources", []))

    def operation_timeout(self, kind, options):
        field = self.devices[kind].get("timeout_option")
        return max(15, min(60, float(options[field])) + 3) if field in options else 15

    def preview(self, kind, raw, **preview_args):
        worker = self.make_worker()
        try:
            options, definition, _ = self.resolve(kind, raw, worker)
            preview = worker.call("preview", kind=kind, options=options,
                                  response_timeout=self.operation_timeout(kind, options), **preview_args)
            return {"definition": definition.public_dict(), "preview": redact(definition.options_schema, options, preview)}
        finally:
            worker.close()

    def close(self):
        with self.lock:
            for attr in ("worker", "interface_worker"):
                if worker := getattr(self, attr):
                    worker.close()
                    setattr(self, attr, None)


class Worker:
    def __init__(self, root, *, gpio=False, draft=False):
        interpreter = root / ".venv" / "bin" / "python"
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "PINPILOT_PLUGIN_WORKER": "1"}
        if draft:
            env.update(
                PINPILOT_PLUGIN_DRAFT="1", PINPILOT_GPIO_MODE="mock",
                GPIOZERO_PIN_FACTORY="mock", GPIOZERO_MOCK_PIN_CLASS="mockpwmpin",
            )
        self.gpio_dir = None
        if gpio and sys.platform == "linux":
            # lgpio creates a named pipe on import. Each process needs its own writable location.
            self.gpio_dir = tempfile.TemporaryDirectory(prefix="pinpilot-gpio-")
            env["LG_WD"] = self.gpio_dir.name
        self.process = subprocess.Popen(
            [str(interpreter) if interpreter.exists() else sys.executable, "-m", "backend.plugins.worker", str(root)],
            cwd=PROJECT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE if draft else None, env=env,
        )
        self.writer = ThreadPoolExecutor(max_workers=1, thread_name_prefix="plugin-write")
        self.pending = {}
        self.interface_calls = {}
        self.interface_executor = ThreadPoolExecutor(max_workers=8, thread_name_prefix="interface-call")
        self.listeners = {}
        self.lock = threading.Lock()
        self.closed = False
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        try:
            while line := self.process.stdout.readline(LIMIT + 1):
                if len(line) > LIMIT:
                    break
                message = json.loads(line)
                if message["protocol"] != 2:
                    break
                with self.lock:
                    response = self.pending.get(message.get("id"))
                    listener = self.listeners.get(message.get("instance"))
                if "interface_request" in message:
                    self.interface_executor.submit(self.respond_interface, message)
                elif response:
                    response.put_nowait(message)
                elif listener:
                    listener(message)
        except (ValueError, OSError, KeyError, queue.Full):
            pass
        finally:
            self.close()

    def respond_interface(self, message):
        with self.lock:
            call = self.interface_calls.get(message["instance"])
        reply = {"interface_reply": message["interface_request"]}
        try:
            if call is None:
                raise ValueError("This device has no hardware interface connection")
            reply["result"] = call(message["capability"], message["values"])
            frame = json.dumps(reply, allow_nan=False).encode()
            if len(frame) >= LIMIT:
                raise ValueError("Hardware interface response exceeds 2 MB")
        except Exception as exc:
            reply.pop("result", None)
            reply["error"] = str(exc)[:4096]
            frame = json.dumps(reply).encode()
        with self.lock:
            if not self.closed:
                self.writer.submit(self.write, frame)

    def write(self, frame):
        self.process.stdin.write(frame + b"\n")
        self.process.stdin.flush()

    def call(self, method, *, response_timeout=15, **args):
        ident = uuid4().hex
        response = queue.Queue(maxsize=1)
        frame = json.dumps({"protocol": 2, "id": ident, "method": method, "args": args}, allow_nan=False).encode()
        if len(frame) >= LIMIT:
            raise ValueError("Plugin request exceeds 2 MB")
        try:
            with self.lock:
                if self.closed:
                    raise RuntimeError("Plugin worker stopped")
                self.pending[ident] = response
                write = self.writer.submit(self.write, frame)
            write.result(timeout=15)
            message = response.get(timeout=response_timeout)
            if (diagnostics := script_output.get()) is not None:
                diagnostics.extend(str(item)[:5000] for item in message.get("diagnostics", [])[:1])
            if "error" in message:
                raise ValueError(message["error"])
            return message.get("result")
        except (queue.Empty, OSError, FutureTimeout) as exc:
            self.close()
            raise RuntimeError(f"Plugin worker interrupted {method}") from exc
        finally:
            with self.lock:
                self.pending.pop(ident, None)

    def close(self):
        with self.lock:
            if self.closed:
                return
            self.closed = True
            if self.process.poll() is None:
                self.process.kill()
            if self.gpio_dir:
                self.process.wait()
                self.gpio_dir.cleanup()
            self.writer.shutdown(wait=False, cancel_futures=True)
            self.interface_executor.shutdown(wait=False, cancel_futures=True)
            self.interface_calls.clear()
            listeners = list(self.listeners.values())
            self.listeners.clear()
            for response in self.pending.values():
                if response.empty():
                    response.put_nowait({"error": "Plugin worker stopped"})
        for listener in listeners:
            listener({"worker_stopped": True})
        self.process.wait()
        self.process.stdin.close()
        if threading.current_thread() is not self.reader:
            self.reader.join(timeout=1)
        self.process.stdout.close()


PACKAGES = {}
KINDS = {}
READ_STATE = "__read_state"


def register(package):
    previous = PACKAGES.get(package.id)
    if previous:
        for kind in previous.devices:
            KINDS.pop(kind, None)
        previous.close()
    PACKAGES[package.id] = package
    KINDS.update(dict.fromkeys(package.devices, package))


def extract_archive(root, archive):
    if len(archive) > 10_000_000:
        raise ValueError("Package exceeds 10 MB")
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        entries = bundle.infolist()
        if len(entries) > 512 or sum(entry.file_size for entry in entries) > 25_000_000:
            raise ValueError("Expanded package exceeds its limits")
        for entry in entries:
            target = _path(root, entry.filename)
            if ".venv" in PurePosixPath(entry.filename).parts:
                raise ValueError("Packages cannot include a virtual environment")
            if not entry.is_dir():
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as file:
                    file.write(bundle.read(entry))


def stage(root, archive):
    extract_archive(root, archive)
    return Package(root)


def prepare(package):
    subprocess.run([sys.executable, "-m", "venv", str(package.root / ".venv")], check=True, timeout=120)
    requirements = package.root / "requirements.txt"
    if requirements.exists():
        result = subprocess.run([str(package.root / ".venv/bin/python"), "-m", "pip", "install", "-r", str(requirements)],
                                cwd=package.root, capture_output=True, text=True, timeout=300)
        if result.returncode:
            raise ValueError(result.stderr[-3000:] or "Dependency installation failed")
    try:
        package.call("ping")
    finally:
        package.close()


def install(root, archive, check, activate=None):
    root.mkdir(parents=True, exist_ok=True)
    location = Path(tempfile.mkdtemp(prefix="package-", dir=root))
    try:
        package = stage(location, archive)
        check(package)
        prepare(package)
        pointer = root / f"{package.id}.active"
        temporary = location / ".activation"
        temporary.write_text(location.name)
        if activate:
            activate(package, lambda: temporary.replace(pointer))
        else:
            temporary.replace(pointer)
        return package
    except Exception:
        if "package" in locals():
            package.close()
        shutil.rmtree(location)
        raise


class Instance:
    def __init__(self, package, definition, ident, options, pins, resources: list[ResourceClaim], mock, callback, *, interface_call=None, terminal_capabilities=None):
        self.package = package
        self.definition = definition
        self.args = dict(id=ident, kind=definition.kind, options=options, pins=pins, resources=resources, mock=mock)
        self.callback = callback
        self.interface_call = interface_call
        # A stacked provider can call another instance of its own package while opening or handling a request.
        self.dedicated_worker = bool(interface_call and definition.hardware_interface)
        if interface_call:
            self.args["terminals"] = [terminal["id"] for terminal in definition.terminals]
            self.args["terminal_capabilities"] = terminal_capabilities or {}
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
            if method == "run":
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
                diagnostics[start:] = redact(self.definition.options_schema, self.args["options"], diagnostics[start:])

    def exchange(self, capability, values):
        with self.lock:
            self.ensure_open()
            return self.call("exchange", capability=capability, values=values)

    def pinpilot_action(self, name, parameters):
        with self.lock:
            spec = next((item for item in self.definition.actions if item["name"] == name), None)
            if spec is None:
                raise ValueError(f"Unknown action: {name}")
            parameters = action_inputs(spec, parameters)
            if name == READ_STATE and not spec.get("inspection_only"):
                return self.state
            self.ensure_open()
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


def redact(schema, options, value):
    """Remove configured secret values from diagnostic and preview data."""
    secrets = set()

    def collect(field, item):
        if field["type"] == "secret" and isinstance(item, str) and item:
            secrets.add(item)
        elif isinstance(item, dict):
            for child in field.get("fields", []):
                if child["name"] in item:
                    collect(child, item[child["name"]])
        elif isinstance(item, list) and "items" in field:
            for child in item:
                collect(field["items"], child)

    for field in schema:
        if field["name"] in options:
            collect(field, options[field["name"]])

    def clean(item):
        if isinstance(item, str):
            for secret in sorted(secrets, key=len, reverse=True):
                item = item.replace(secret, "[redacted]")
        elif isinstance(item, dict):
            return {clean(key): clean(value) for key, value in item.items()}
        elif isinstance(item, list):
            return [clean(child) for child in item]
        return item

    return clean(value)
