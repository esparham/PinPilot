"""Run the shipped Python device definitions through the v2 worker protocol."""

from dataclasses import replace
import threading

from backend.plugins.base import VALUE_CHANGED, DeviceDirection, DevicePlugin, FieldType, action, option, output
from backend.plugins.http_inputs import REQUEST_ACTION
from backend.plugins.sdk import PUBLISHED_READING, ResolveOverrides, ResourceClaim
from backend.plugins.v2 import Package, Worker, redact
from backend.plugins import gpio_identifiers as ids


HARDWARE_POLL = {"distance", "dht22", "light_sensor", "mcp3008"}
OUTPUT_TYPES = {
    "angular_servo": FieldType.NUMBER, "button": FieldType.BOOLEAN, "buzzer": FieldType.BOOLEAN, "led": FieldType.NUMBER,
    "led_board": FieldType.ARRAY, "led_bar_graph": FieldType.NUMBER, "led_char_display": FieldType.TEXT,
    "motor": FieldType.OBJECT, "pir": FieldType.BOOLEAN, "relay": FieldType.BOOLEAN, "rgb_led": FieldType.ARRAY,
    "robot": FieldType.OBJECT, "rotary_encoder": FieldType.INTEGER, "servo": FieldType.NUMBER, "traffic_lights": FieldType.ARRAY,
}
BYTE = option("register", "Register", FieldType.INTEGER, 0, min=0, max=255)
DATA = option("value", "Value", FieldType.INTEGER, 0, min=0, max=255)
BUS_ACTIONS = {
    "i2c_custom": (
        {**action(ids.READ_REGISTER, "Read register", (BYTE, option("length", "Length", FieldType.INTEGER, 1, min=1, max=32))),
         "result": [output(ids.BUS_DATA, "Data", FieldType.ARRAY)]},
        {**action(ids.WRITE_REGISTER, "Write register", (BYTE, DATA)), "result": [output(ids.BUS_WRITTEN, "Written", FieldType.INTEGER)]},
    ),
    "spi_custom": (
        {**action(ids.TRANSFER_REGISTER, "Transfer bytes", (BYTE, {**DATA, "default": None, "nullable": True})),
         "result": [output(ids.BUS_DATA, "Data", FieldType.ARRAY)]},
    ),
}
SECRET_OPTIONS = {"password", "token", "api_key_value"}


class _BundledOverrides(ResolveOverrides, total=False):
    output_actions: list[str]
    replace_outputs: bool


class BundledPackage(Package):
    """A package shipped as an importable module with the app's dependencies."""

    def __init__(self, plugin, module, path):
        self.id = plugin.plugin_id
        self.root = path.parent
        self.path = path
        self.module = module
        self.builtin = True
        self.worker = None
        self.lock = threading.RLock()
        self.name = plugin.name
        self.version = plugin.version
        self.devices = {device.kind: {"options": list(device.options_schema)} for device in plugin.devices}
        self.definitions = {device.kind: device for device in plugin.devices}

    def make_worker(self):
        gpio = any(getattr(device.factory, "gpiozero", False) for device in self.definitions.values())
        return Worker(self.root, module=self.module, gpio=gpio)

    def contract(self, kind):
        base = self.definitions[kind]
        ports = list(base.outputs)
        if not ports and kind in OUTPUT_TYPES:
            ports = [output("value", "Value", OUTPUT_TYPES[kind])]
        ports = [{**port, "nullable": True} for port in ports]
        actions = [*base.actions, *BUS_ACTIONS.get(kind, ())]
        result_source = any(item.get("publish_result") for item in actions)
        events = [{**event, "payload": ports} for event in base.events if event["name"] != VALUE_CHANGED]
        if ports and not result_source:
            events.append({"name": VALUE_CHANGED, "label": "Value changed", "payload": ports})
        events.extend({"name": f"completed_{item['name']}", "label": f"{item['label']} completed", "payload": [field for field in item["result"] if not field.get("workflow_only")]}
                      for item in actions if "result" in item and not item.get("inspection_only"))
        gpio = bool(getattr(base.factory, "gpiozero", False))
        interval = base.poll_interval_ms if not gpio or kind in HARDWARE_POLL else 0
        schema = []
        for field in base.options_schema:
            if kind == "http_json_source" and field["name"] in SECRET_OPTIONS:
                field = {**field, "type": "secret"}
                field.pop("default", None)
            schema.append(field)
        return replace(base, protocol=2, bundled=True, preview=base.preview or (base.direction == DeviceDirection.SOURCE and not result_source),
                       outputs=tuple(ports), events=tuple(events),
                       actions=tuple(actions), poll_interval_ms=interval, options_schema=tuple(schema))

    def declaration(self):
        return DevicePlugin(self.id, self.name, self.version, tuple(self.contract(kind) for kind in self.devices))

    def resolve(self, kind, raw, worker=None):
        from backend.plugins.manifest import coerce_options

        definition = self.contract(kind)
        options = coerce_options(list(self.definitions[kind].options_schema), raw)
        try:
            extra = (worker.call if worker else self.call)("resolve", kind=kind, options=options) or {}
        except (ValueError, RuntimeError) as exc:
            raise type(exc)(redact(definition.options_schema, options, str(exc))) from None
        by_name = {} if extra.get("replace_outputs") else {port["name"]: port for port in definition.outputs}
        by_name.update({port["name"]: {**port, "nullable": True} for port in extra.get("outputs", []) if port["name"] not in by_name})
        outputs = tuple(by_name.values())
        result_actions = set(extra.get("output_actions", []))
        actions = []
        for action in definition.actions:
            if action["name"] in result_actions:
                extra_result = [] if extra.get("replace_outputs") else [
                    field for field in action.get("result", []) if field["name"] not in by_name
                ]
                action = {**action, "result": [*outputs, *extra_result]}
            actions.append(action)
        completion = {f"completed_{item['name']}": [field for field in item["result"] if not field.get("workflow_only")]
                      for item in actions if "result" in item}
        events = tuple({**event, "payload": outputs if event["name"] == VALUE_CHANGED else completion[event["name"]]}
                       if event["name"] == VALUE_CHANGED or event["name"] in completion else event
                       for event in definition.events)
        return options, replace(definition, outputs=outputs, events=events, actions=tuple(actions),
                                poll_interval_ms=extra.get("poll_interval_ms", definition.poll_interval_ms)), extra.get("resources", [])

    def operation_timeout(self, kind, options):
        if kind in {"http_json_source", "ai_source"}:
            default_timeout = 30 if kind == "ai_source" else 5
            return max(15, min(60, float(options.get("timeout_seconds", default_timeout))) + 3)
        return 15

    def public_schema(self, kind):
        return self.contract(kind).options_schema


class Runtime:
    def __init__(self, definition, options, context):
        from backend.plugins import gpiozero_factory

        self.definition = definition
        self.options = options
        self.context = context
        self.gpio = getattr(definition.factory, "gpiozero", False)
        self.threshold_state = None
        self.driver = None
        try:
            self.driver = definition.factory(pins=context.pins, options=options, on_event=self.callback)
            if self.gpio and definition.kind not in HARDWARE_POLL:
                self.poll()
        except Exception:
            self.close()
            raise

    def callback(self, name):
        if name == PUBLISHED_READING:
            return self.context.publish_reading

        def handle(*args):
            if self.driver is not None:
                self.context.emit(name, self.snapshot())
        return handle

    def poll(self):
        self.snapshot()

    def snapshot(self):
        from backend.plugins import gpiozero_factory

        if self.gpio:
            state = gpiozero_factory.read_driver(self.definition.kind, self.driver, self.options)
        else:
            reader = getattr(self.driver, "pinpilot_state", None)
            if reader is None:
                return {}
            state = reader()
        names = {port["name"] for port in self.definition.outputs}
        ports = {} if self.options.get("_reference_response") else {name: value for name, value in state.items() if name in names}
        ports.update(state.get("ports", {}))
        if self.gpio and "value" in state and self.definition.kind in OUTPUT_TYPES:
            ports.setdefault("value", state["value"])
        self.context.publish_status({key: value for key, value in state.items() if key != "ports"})
        self.context.publish(ports)
        if self.definition.kind == "mcp3008":
            above = float(state.get("value") or 0) >= float(state["threshold"])
            previous, self.threshold_state = self.threshold_state, above
            if previous is not None and previous != above:
                self.context.emit(ids.ABOVE_THRESHOLD if above else ids.BELOW_THRESHOLD, ports)
        return ports

    def invoke(self, name, parameters):
        if self.gpio:
            from backend.plugins.gpiozero_factory import invoke_driver

            result = invoke_driver(self.definition.kind, self.driver, self.options, self.context.mock, name, parameters)
        else:
            result = self.driver.pinpilot_action(name, parameters)
        self.poll()
        return result

    def close(self):
        from backend.plugins.gpiozero_factory import release_gpio_pins

        close = getattr(self.driver, "close", None)
        try:
            if close:
                close()
        finally:
            if self.gpio and not self.context.resources:
                release_gpio_pins(self.context.pins)


class BundledEntrypoint:
    def __init__(self, module):
        self.module = module
        plugins = getattr(module, "PLUGINS", None) or (module.PLUGIN,)
        self.definitions = {device.kind: device for plugin in plugins for device in plugin.devices}

    def resolve(self, kind, options) -> _BundledOverrides:
        resolver = getattr(self.module, "dynamic_outputs", None)
        resources: list[ResourceClaim] = []
        if kind == "i2c_custom":
            if options.get("bus", 1) != 1:
                raise ValueError("The selected SDA/SCL pins are routed to I²C bus 1")
            resources.append({"type": "i2c", "bus": 1, "address": options.get("address", 0x48)})
        elif kind in {"spi_custom", "mcp3008"}:
            if kind == "spi_custom" and (options.get("bus", 0) != 0 or options.get("device", 0) != 0):
                raise ValueError("The selected pins are routed to SPI0 chip-select 0")
            if kind == "mcp3008" and options.get(ids.CHANNEL, 0) not in range(8):
                raise ValueError("MCP3008 channel must be between 0 and 7")
            resources.append({"type": "spi", "bus": 0, "chip_select": 0})
        result: _BundledOverrides = {"outputs": resolver(options) if resolver else [], "resources": resources}
        if kind == "http_json_source":
            result["output_actions"] = [REQUEST_ACTION]
            interval = float(options.get("interval_seconds", 10))
            result["poll_interval_ms"] = min(1000, max(100, round(interval * 1000))) if interval else 0
            result["replace_outputs"] = bool(options.get("_reference_response"))
        return result

    def preview(self, kind, options):
        preview = getattr(self.module, "preview", None)
        if preview:
            return preview(kind, options)
        definition = self.definitions[kind]
        if definition.direction != DeviceDirection.SOURCE or definition.pins:
            raise ValueError("Only pinless sources support this preview")
        driver = definition.factory(pins=[], options=options, on_event=None)
        try:
            state = driver.pinpilot_state()
            ports = {port["name"]: state[port["name"]] for port in definition.outputs if port["name"] in state}
            return {**ports, **state.get("ports", {})}
        finally:
            close = getattr(driver, "close", None)
            if close:
                close()

    def open_device(self, kind, options, context):
        return Runtime(self.definitions[kind], options, context)
