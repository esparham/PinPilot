"""Connect the stock drivers to the same package hooks as user plugins."""

import json
from pathlib import Path

from backend.plugins.core import gpio_identifiers as ids
from backend.plugins.sdk import PUBLISHED_READING


class DriverRuntime:
    def __init__(self, spec, factory, options, context, *, gpio=False):
        self.spec = spec
        self.kind = spec["kind"]
        self.options = options
        self.context = context
        self.gpio = gpio
        self.threshold_state = None
        self.driver = None
        try:
            self.driver = factory(pins=context.pins, options=options, on_event=self.callback)
            if gpio and spec.get("outputs") and not any(action.get("sample_interval_ms") for action in spec["actions"]):
                self.read_gpio()
            elif self.kind == "file_logger":
                self.publish(self.driver.pinpilot_state())
        except Exception:
            # Preserve the construction error even if releasing a partially opened
            # GPIO driver fails (for example with "GPIO busy").
            try:
                self.close()
            except Exception:
                import logging
                logging.getLogger(__name__).exception("Could not clean up failed driver")
            raise

    def callback(self, name):
        if name == PUBLISHED_READING:
            return self.context.publish_reading

        def handle(*args):
            if self.driver is not None:
                self.context.emit(name, self.read_gpio())
        return handle

    def publish(self, state):
        names = {field["name"] for field in self.spec.get("outputs", [])}
        ports = {} if self.options.get("_reference_response") else {name: value for name, value in state.items() if name in names}
        ports.update(state.get("ports", {}))
        self.context.publish_status({key: value for key, value in state.items() if key != "ports"})
        if self.spec.get("outputs", []) or ports:
            self.context.publish(ports)
        return ports

    def read_gpio(self):
        from backend.plugins.runtime.gpiozero_factory import read_driver

        state = read_driver(self.kind, self.driver, self.options)
        ports = self.publish(state)
        if self.kind == "mcp3008":
            above = state["value"] >= state["threshold"]
            previous, self.threshold_state = self.threshold_state, above
            if previous is not None and previous != above:
                self.context.emit(ids.ABOVE_THRESHOLD if above else ids.BELOW_THRESHOLD, ports)
        return ports

    def run(self, name, parameters):
        if self.gpio:
            from backend.plugins.runtime.gpiozero_factory import invoke_driver

            if name == "read":
                return self.read_gpio()
            result = invoke_driver(self.kind, self.driver, self.options, self.context.mock, name, parameters)
            self.read_gpio()
            return result
        result = self.driver.pinpilot_action(name, parameters)
        if self.kind == "http_json_source":
            self.publish(self.driver.state)
        elif self.kind == "file_logger":
            self.publish(self.driver.pinpilot_state())
        elif self.kind in {"system_clock", "cpu_temperature"}:
            self.publish(result)
        return result

    def close(self):
        close = getattr(self.driver, "close", None)
        try:
            if close:
                close()
        finally:
            if self.gpio and not self.context.resources:
                from backend.plugins.runtime.gpiozero_factory import release_gpio_pins

                release_gpio_pins(self.context.pins)


def manifest_spec(entry):
    spec, = json.loads(Path(entry).with_name("plugin.json").read_text())["devices"]
    return {**spec, "kind": spec.get("runtime_kind", spec["kind"])}


def gpio_hooks(entry):
    from backend.plugins.runtime.gpiozero_factory import factory_for

    spec = manifest_spec(entry)
    factory = factory_for(spec["kind"])
    local_spec = {**spec, "actions": [action for action in spec.get("actions", []) if not action.get("interface_only")]}

    def resolve(kind, options):
        if kind == "i2c_custom":
            if options["bus"] != 1:
                raise ValueError("The selected SDA/SCL pins are routed to I²C bus 1")
            return {"resources": [{"type": "i2c", "bus": 1, "address": options["address"]}]}
        if kind == "spi_custom" and (options["bus"], options["device"]) != (0, 0):
            raise ValueError("The selected pins are routed to SPI0 chip-select 0")
        if kind == "mcp3008" and options[ids.CHANNEL] not in range(8):
            raise ValueError("MCP3008 channel must be between 0 and 7")
        if kind in {"spi_custom", "mcp3008"}:
            return {"resources": [{"type": "spi", "bus": 0, "chip_select": 0}]}
        return {}

    def open_device(kind, options, context):
        if context.access:
            from backend.plugins.runtime.interface_drivers import open_gpio_interface

            return open_gpio_interface(spec["kind"], options, context)
        return DriverRuntime(local_spec, factory, options, context, gpio=True)

    return resolve, open_device


def source_hooks(entry, factory, *, dynamic_outputs=None):
    spec = manifest_spec(entry)

    def resolve(kind, options):
        if dynamic_outputs is None:
            return {}
        dynamic = [{**port, "nullable": True} for port in dynamic_outputs(options)]
        actions = spec["actions"]
        if options.get("_reference_response"):
            outputs = dynamic
            result = outputs
        else:
            fixed = {port["name"]: port for port in spec["outputs"]}
            outputs = [*fixed.values(), *(port for port in dynamic if port["name"] not in fixed)]
            result = list({field["name"]: field for field in [*outputs, *actions[0]["result"]]}.values())
        return {"outputs": outputs, "actions": [{**actions[0], "result": result}]}

    def open_device(kind, options, context):
        return DriverRuntime(spec, factory, options, context)

    return resolve, open_device
