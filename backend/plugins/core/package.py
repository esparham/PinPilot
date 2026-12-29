"""Plugin package manifests and device contracts."""

from __future__ import annotations

import json
import re
import threading
from backend.plugins.base import (
    SAMPLED_READING, VALUE_CHANGED, DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin,
)
from backend.plugins.core.interfaces import declarations
from backend.plugins.core.compatibility import compatibility_error, parse_requirement
from backend.plugins.sdk import ResolveOverrides
from backend.plugins.core.state import READ_STATE
from backend.plugins.core.pico_extensions import parse_extensions, public_extension
from backend.plugins.core.contracts import (
    FIELD, ID, _control_specs, _field_specs, _https_url, _localized_text, _named, _path, _pin_ui,
    _status_spec, configuration_options, fields, redact, resolve_credentials,
)
from backend.plugins.runtime.supervisor import Worker
from backend.plugins.core.translations import english_text, load_translations, resolve_metadata, resolve_text


class Package:
    def __init__(self, root, *, builtin=False):
        self.root = root
        self.builtin = builtin
        self.metadata = json.loads((root / "plugin.json").read_text())
        meta = self.metadata
        self.id = meta["plugin_id"]
        if meta["protocol"] != 2 or not ID.fullmatch(self.id):
            raise ValueError("Expected protocol 2 and a valid plugin ID")
        self.requirement = parse_requirement(meta["requires_pinpilot"]) if "requires_pinpilot" in meta else None
        if not _path(root, meta["entry"]).is_file() or not meta["entry"].endswith(".py"):
            raise ValueError("Python entry point does not exist")
        self.translations = load_translations(root)
        self.texts = {}
        for locale, messages in self.translations.items():
            for key, text in messages.items():
                self.texts.setdefault(key, {})[locale] = text

        self.downloads = meta.get("downloads", {})
        if not isinstance(self.downloads, dict):
            raise ValueError("downloads must map filenames to package files")
        for filename, asset in self.downloads.items():
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,159}", filename) or not isinstance(asset, str):
                raise ValueError(f"Invalid download: {filename!r}")
            self.download_path(filename)
        self.pico_extensions = parse_extensions(root, self.id, meta.get("pico_extensions", []))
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

    def require_compatible(self):
        if error := compatibility_error(self.requirement):
            raise ValueError(error)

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
        spec = resolve_metadata(spec, self.texts)
        resolved = resolve_metadata({**spec, **(overrides or {})}, self.texts)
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
            if "always_sample" in action and type(action["always_sample"]) is not bool:
                raise ValueError("always_sample must be a boolean")
            if action.get("always_sample") and interval is None:
                raise ValueError("An always-sampled action needs a measurement interval")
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
                english_label = english_text(action["label"]) or action["name"]
                completion = self.texts.get(f"completed_{action['name']}", f"{english_label} completed")
                add_host_event(f"completed_{action['name']}", completion,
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
            pico_extensions=self.device_pico_extensions(terminals),
            setup_help=self.setup_help(spec, actions),
            kind=kind, name=resolve_text(spec["name"], self.texts), direction=direction,
            interface=spec.get("interface", DeviceInterface.GPIO if pins else DeviceInterface.VIRTUAL),
            pins=len(pins), pin_roles=tuple(pins),
            description=spec.get("description", ""), options_schema=tuple(spec.get("options", [])),
            events=tuple(events), actions=tuple(actions), outputs=tuple(outputs),
            pin_constraints=spec.get("pin_constraints", {}), icon=spec.get("icon", ""),
            bundled=self.builtin, translations=self.translations,
            dynamic_outputs=bool(spec.get("dynamic_outputs")),
            setup_editor=spec.get("setup_editor", ""),
            status=status,
            controls=controls, pin_ui=_pin_ui(spec.get("pin_ui", {}), len(pins), f"{kind}.pin_ui"),
            protocol=2, preview=spec.get("preview", False), panels={name: f"/api/plugin-assets/{self.id}/{asset}" for name, asset in spec.get("panels", {}).items()},
        )

    def device_pico_extensions(self, terminals):
        capabilities = {name for terminal in terminals
                        for name in (terminal["capability"], *terminal.get("optional_capabilities", ()))}
        return tuple(public_extension(extension) for extension in self.pico_extensions.values()
                     if capabilities.intersection(extension["capabilities"]))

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
        raw = resolve_credentials(schema, configuration_options(kind, raw))
        if self.builtin:
            from backend.plugins.core.options import coerce_options

            raw = coerce_options(schema, raw)
        options = fields(resolve_metadata(schema, self.translations.get("en", {})), raw)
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
            try:
                preview = worker.call("preview", kind=kind, options=options,
                                      response_timeout=self.operation_timeout(kind, options), **preview_args)
            except (ValueError, RuntimeError) as exc:
                raise type(exc)(redact(definition.options_schema, options, str(exc))) from None
            return {"definition": definition.public_dict(), "preview": redact(definition.options_schema, options, preview)}
        finally:
            worker.close()

    def close(self):
        with self.lock:
            for attr in ("worker", "interface_worker"):
                if worker := getattr(self, attr):
                    worker.close()
                    setattr(self, attr, None)
