"""gpiozero hardware drivers, board-aware pin checks, and pin ownership."""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Any

from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin
from gpiozero.pins.native import NativeFactory

from backend.board import board_info, validate_pin_use
from backend.plugins import get_device_definition, gpiozero_factory
from backend.plugins.base import DeviceDirection
from backend.plugins.manifest import coerce_options
from backend.plugins.sdk import ResourceClaim
from backend.plugins.v2 import Instance, KINDS

logger = logging.getLogger(__name__)

# State-dict keys that describe how a read went rather than what it produced.
# They are surfaced as device status. A plugin may still explicitly declare one
# as an output, in which case it is also part of the published port contract.
RESERVED_STATE_KEYS = frozenset({
    "status_code", "ok", "error", "field_errors", "waiting_for_data", "available",
})


def extract_published_ports(kind: str, state: dict[str, Any]) -> dict[str, Any]:
    """Return exactly the ports a plugin state publishes.

    Plugins can either return their ports directly or nest them under ``ports``
    beside status metadata. Declared outputs remain authoritative in both forms;
    this matters for sources such as HTTP, which deliberately expose ``ok`` and
    ``status_code`` as automatable values as well as UI status.
    """
    declared = {entry.get("name") for entry in get_device_definition(kind).outputs}
    nested = state.get("ports")
    if isinstance(nested, dict):
        top_level = {name: state[name] for name in declared if name in state}
        return {**top_level, **nested}
    if declared:
        return {name: state[name] for name in declared if name in state}
    return {key: value for key, value in state.items() if key not in RESERVED_STATE_KEYS}


class HardwareManager:
    def __init__(self, mode: str | None = None, selected_board: str | None = None) -> None:
        self.mode = (mode or os.getenv("PINPILOT_GPIO_MODE", "auto")).lower()
        self._devices: dict[str, dict[str, Any]] = {}
        self._pin_owners: dict[int, str] = {}
        self._lock = threading.RLock()
        self._resources: dict[str, list[tuple[tuple, tuple, tuple]]] = {}
        self.mock = self.mode == "mock"
        if self.mode not in {"auto", "mock", "real"}:
            raise ValueError("GPIO mode must be auto, mock, or real")
        if self.mock:
            Device.pin_factory = MockFactory(pin_class=MockPWMPin)
        elif self.mode == "auto":
            try:
                Device.ensure_pin_factory()
                self.mock = isinstance(Device.pin_factory, MockFactory)
            except Exception as exc:
                logger.info("Real GPIO unavailable (%s); using MockPin", exc)
                Device.pin_factory = MockFactory(pin_class=MockPWMPin)
                self.mock = True
        elif self.mode == "real":
            Device.ensure_pin_factory()
            if isinstance(Device.pin_factory, MockFactory):
                raise RuntimeError("Real GPIO mode was requested, but gpiozero selected MockPin")
        self._software_pwm = not isinstance(Device.pin_factory, NativeFactory)
        self.board = board_info(selected_board, software_pwm=self._software_pwm)

    def set_board(self, model: str | None) -> dict[str, Any]:
        with self._lock:
            if any(item["pins"] for item in self._devices.values()) or any(self._resources.values()):
                raise RuntimeError("Remove configured devices before changing the board profile")
            self.board = board_info(model, software_pwm=self._software_pwm)
            return self.board

    def has_physical_devices(self) -> bool:
        with self._lock:
            return any(item["pins"] for item in self._devices.values()) or any(self._resources.values())

    def allocate_pins(self, device_id: str, pins: list[int], roles: list[str] | None = None) -> list[int]:
        if len(set(pins)) != len(pins):
            raise ValueError("A device cannot assign the same pin to more than one signal")
        roles = roles or ["digital"] * len(pins)
        validated: list[int] = []
        for idx, pin in enumerate(pins):
            if isinstance(pin, bool) or not isinstance(pin, int):
                raise ValueError("BCM pins must be integers")
            validate_pin_use(self.board, pin, roles[idx] if idx < len(roles) else "digital")
            if any(pin in (*lines, *exclusive) for claims in self._resources.values() for _, lines, exclusive in claims):
                raise ValueError(f"BCM GPIO {pin} is reserved by a plugin resource")
            owner = self._pin_owners.get(pin)
            if owner and owner != device_id:
                raise ValueError(f"BCM GPIO {pin} is already assigned to device '{owner}'")
            validated.append(pin)
        for pin in validated:
            self._pin_owners[pin] = device_id
        return validated

    def claim_resources(self, device_id: str, resources: list[ResourceClaim]):
        if not isinstance(resources, list):
            raise ValueError("Plugin resources must be an array of claims")
        existing = [claim for claims in self._resources.values() for claim in claims]
        claims = []
        for resource in resources:
            if not isinstance(resource, dict) or "type" not in resource:
                raise ValueError("Each plugin resource must have a type")
            kind = resource["type"]
            if resource["type"] == "i2c" or resource["type"] == "spi":
                bus = resource.get("bus")
                if type(bus) is not int or bus < 0:
                    raise ValueError("Invalid bus number")
                endpoint = resource.get("address") if resource["type"] == "i2c" else resource.get("chip_select")
                if type(endpoint) is not int or not (0 <= endpoint <= (127 if kind == "i2c" else 255)):
                    raise ValueError("Invalid bus endpoint")
                group = (kind, bus)
                key = (*group, endpoint)
                default_lines = [2, 3] if kind == "i2c" else [10, 9, 11]
                lines = tuple(resource.get("lines", default_lines))
                exclusive = tuple(resource.get("exclusive", [8 - endpoint] if kind == "spi" and bus == 0 and endpoint in (0, 1) else []))
            elif resource["type"] == "os":
                path = resource.get("path")
                if not isinstance(path, str) or not os.path.isabs(path):
                    raise ValueError("OS resource paths must be absolute")
                group = key = (kind, os.path.realpath(path))
                lines = ()
                exclusive = tuple(resource.get("pins", []))
            elif resource["type"] == "gpio":
                pin = resource.get("pin")
                if type(pin) is not int:
                    raise ValueError("Resource pins must be BCM integers")
                group = key = (kind, pin)
                lines, exclusive = (), (pin,)
            else:
                raise ValueError("Unknown resource type")
            for pin in (*lines, *exclusive):
                if type(pin) is not int:
                    raise ValueError("Resource pins must be BCM integers")
                validate_pin_use(self.board, pin)
                if pin in self._pin_owners:
                    raise ValueError(f"BCM GPIO {pin} is already reserved")
            for prior_key, prior_lines, prior_exclusive in [*existing, *claims]:
                if (key == prior_key or set(exclusive).intersection((*prior_lines, *prior_exclusive))
                    or set(lines).intersection(prior_exclusive)
                    or (key[:-1] != prior_key[:-1] and set(lines).intersection(prior_lines))
                    or (lines and prior_lines and group == prior_key[:-1] and lines != prior_lines)):
                    raise ValueError(f"Resource conflict: {key}")
            claims.append((key, lines, exclusive))
        self._resources[device_id] = claims

    def definition(self, device_id):
        item = self._devices[device_id]
        definition = item["definition"]
        return definition if definition.protocol == 2 else get_device_definition(item["kind"])

    def add_package_instance(self, package, device_id, kind, config, on_event):
        options, definition, resources = package.resolve(kind, config.get("options", {}))
        pins = list(config.get("pins", []))
        if not pins and definition.pins and config.get("pin") is not None:
            pins = [config["pin"]]
        if len(pins) != definition.pins:
            raise ValueError(f"{definition.name} requires exactly {definition.pins} GPIO pin(s)")
        fixed = definition.pin_constraints.get("fixed_bcm")
        if fixed and pins != fixed:
            raise ValueError(f"{definition.name} requires BCM pins {', '.join(map(str, fixed))} in the declared signal order")
        with self._lock:
            self.remove(device_id)
            try:
                if definition.bundled and resources:
                    for pin, role in zip(pins, definition.pin_roles):
                        validate_pin_use(self.board, pin, role)
                else:
                    self.allocate_pins(device_id, pins, list(definition.pin_roles))
                self.claim_resources(device_id, resources)
            except Exception:
                self.release_resources(device_id, pins)
                raise
        try:
            obj = Instance(package, definition, device_id, options, pins, resources, self.mock, on_event)
        except Exception:
            with self._lock:
                self.release_resources(device_id, pins)
            raise
        with self._lock:
            self._devices[device_id] = {"kind": kind, "definition": definition, "pins": pins, "object": obj,
                                        "poll_interval_ms": definition.poll_interval_ms, "last_polled": 0.0}
            return self.describe(device_id)

    def release_resources(self, device_id, pins):
        self._resources.pop(device_id, None)
        for pin in pins:
            if self._pin_owners.get(pin) == device_id:
                del self._pin_owners[pin]

    def add_device(self, device_id: str, kind: str, config: dict[str, Any], on_event: Any = None, package=None) -> dict[str, Any]:
        kind = kind.lower()
        package = package or KINDS.get(kind)
        if package:
            return self.add_package_instance(package, device_id, kind, config, on_event)
        with self._lock:
            self.remove(device_id)
            definition = get_device_definition(kind)
            pins = list(config.get("pins", []))
            if not pins and definition.pins and config.get("pin") is not None:
                pins = [config["pin"]]
            if len(pins) != definition.pins:
                raise ValueError(f"{definition.name} requires exactly {definition.pins} GPIO pin(s)")
            roles = list(definition.pin_roles) or None
            if pins:
                pins = self.allocate_pins(device_id, pins, roles)
            try:
                # Pin allocation has already happened, so every subsequent
                # validation belongs inside this rollback boundary.
                options = coerce_options(list(definition.options_schema), config.get("options", {}))
                fixed_pins = definition.pin_constraints.get("fixed_bcm")
                if fixed_pins and pins != fixed_pins:
                    raise ValueError(f"{definition.name} requires BCM pins {', '.join(map(str, fixed_pins))} in the declared signal order")
                if kind == "i2c_custom" and int(options.get("bus", 1)) != 1:
                    raise ValueError("The selected SDA/SCL pins are routed to I²C bus 1")
                if kind == "spi_custom" and (int(options.get("bus", 0)) != 0 or int(options.get("device", 0)) != 0):
                    raise ValueError("The selected pins are routed to SPI0 chip-select 0")
                if kind == "mcp3008" and (pins != [10, 9, 11, 8] or int(options.get("channel", 0)) not in range(8)):
                    raise ValueError("MCP3008 currently uses the standard SPI0 pins (MOSI 10, MISO 9, SCLK 11, CE0 8) and channel 0–7")
                obj: Any
                if definition.factory:
                    obj = definition.factory(pins=pins, options=options, on_event=on_event)
                else:
                    obj = gpiozero_factory.create_driver(kind, pins, options, on_event)
                self._devices[device_id] = {"kind": kind, "definition": definition, "pins": pins, "object": obj, "options": options,
                                            "poll_interval_ms": definition.poll_interval_ms, "last_polled": 0.0,
                                            "plugin_state": None, "plugin_state_error": None, "plugin_state_polled": False}
                return self.describe(device_id)
            except Exception:
                self.release_resources(device_id, pins)
                raise

    def bundled_command(self, device_id, action, parameters):
        obj = self._devices[device_id]["object"]
        if isinstance(obj, Instance) and obj.definition.bundled:
            obj.bundled_action(action, parameters)
            return self.describe(device_id)
        return None

    def set_output(self, device_id: str, value: bool) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not item or get_device_definition(item["kind"]).direction != DeviceDirection.OUTPUT:
                raise KeyError(f"No boolean output device named '{device_id}'")
            if item["definition"].bundled:
                return self.bundled_command(device_id, "_power", {"enabled": value})
            obj = item["object"]
            if item["kind"] == "rgb_led": obj.on() if value else obj.off()
            elif item["kind"] == "motor": obj.forward() if value else obj.stop()
            elif item["kind"] == "robot": obj.forward() if value else obj.stop()
            else: obj.on() if value else obj.off()
            return self.describe(device_id)

    def set_brightness(self, device_id: str, value: float) -> dict[str, Any]:
        if not 0 <= value <= 1:
            raise ValueError("LED brightness must be between 0 and 1")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] != "led":
                raise KeyError(f"No dimmable LED named '{device_id}'")
            if item["definition"].bundled:
                return self.bundled_command(device_id, "set_brightness", {"brightness": value})
            item["object"].value = value
            return self.describe(device_id)

    def set_servo(self, device_id: str, value: float) -> dict[str, Any]:
        if not -1 <= value <= 1: raise ValueError("Servo position must be between -1 and 1")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] not in {"servo", "angular_servo"}: raise KeyError("Servo not found")
            if item["definition"].bundled:
                return self.bundled_command(device_id, "set_position", {"position": value})
            item["object"].value = value
            return self.describe(device_id)

    def command_output(self, device_id: str, command: str) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not item:
                raise KeyError(f"No output device named '{device_id}'")
            if item["definition"].bundled:
                if any(action["name"] == command for action in item["definition"].actions):
                    return self.bundled_command(device_id, command, {})
                return self.describe(device_id)
            obj = item["object"]
            if item["kind"] == "motor":
                {"forward": obj.forward, "backward": obj.backward, "reverse": obj.reverse, "stop": obj.stop}.get(command, lambda: None)()
            elif item["kind"] == "robot":
                {"forward": obj.forward, "backward": obj.backward, "left": obj.left, "right": obj.right, "stop": obj.stop}.get(command, lambda: None)()
            else:
                raise ValueError("Directional commands are supported for motors and robot drivers")
            return self.describe(device_id)

    def set_display_text(self, device_id: str, text: str) -> dict[str, Any]:
        if len(text) != 1:
            raise ValueError("A GPIO Zero LEDCharDisplay can show one character at a time")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] != "led_char_display":
                raise KeyError("Seven-segment character display not found")
            if item["definition"].bundled:
                return self.bundled_command(device_id, "write_text", {"text": text})
            item["object"].value = text.upper()
            return self.describe(device_id)

    def set_rgb(self, device_id: str, value: list[float]) -> dict[str, Any]:
        if len(value) != 3 or any(not 0 <= component <= 1 for component in value):
            raise ValueError("RGB value must contain three components between 0 and 1")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] != "rgb_led": raise KeyError("RGB LED not found")
            if item["definition"].bundled:
                return self.bundled_command(device_id, "_rgb", {"value": value})
            item["object"].value = tuple(value)
            return self.describe(device_id)

    def execute_action(self, device_id: str, action: str, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run a declared plugin action or one of the built-in device actions."""
        parameters = parameters or {}
        with self._lock:
            item = self._devices.get(device_id)
            if not item:
                raise KeyError(f"Device '{device_id}' is not active")
            obj = item["object"]
            plugin_action = getattr(obj, "pinpilot_action", None)
            if callable(plugin_action) and not isinstance(obj, Instance):
                plugin_action(action, parameters)
                return self.describe(device_id)
        if isinstance(obj, Instance):
            result = obj.pinpilot_action(action, parameters)
            return {**self.describe(device_id), "action_result": result}

        legacy_result = gpiozero_factory.invoke_special(self, device_id, action)
        if legacy_result is not None:
            return legacy_result
        if action in {"on", "off", "toggle"}:
            current = self.describe(device_id).get("value")
            active = any(current) if isinstance(current, (tuple, list)) else bool(current)
            return self.set_output(device_id, not active if action == "toggle" else action == "on")
        if action == "set_brightness":
            return self.set_brightness(device_id, float(parameters["brightness"]))
        if action == "set_color":
            import re
            match = re.fullmatch(r"#?([0-9a-fA-F]{6})", str(parameters["color"]))
            if not match:
                raise ValueError("Color must be a six-digit hex value")
            value = match.group(1)
            return self.set_rgb(device_id, [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        if action in {"servo_min", "servo_mid", "servo_max", "set_position"}:
            value = float(parameters["position"]) if action == "set_position" else {"servo_min": -1, "servo_mid": 0, "servo_max": 1}[action]
            return self.set_servo(device_id, value)
        if action == "write_text":
            text = str(parameters["text"])
            with self._lock:
                item = self._devices.get(device_id)
                if not item:
                    raise KeyError(f"Device '{device_id}' is not active")
                obj = item["object"]
                writer = getattr(obj, "pinpilot_write_text", None)
                if callable(writer):
                    writer(text)
                    return self.describe(device_id)
            return self.set_display_text(device_id, text)
        if action in {"forward", "backward", "reverse", "left", "right", "stop"}:
            return self.command_output(device_id, action)
        raise ValueError(f"Device does not implement action '{action}'")

    def bus_transaction(self, device_id: str, operation: str, register: int, value: int | None = None, length: int = 1) -> Any:
        with self._lock:
            item = self._devices.get(device_id)
            if not item or not item["kind"].endswith("_custom"): raise KeyError("Custom bus device not found")
            if item["definition"].bundled:
                names = {"read": "read_register", "write": "write_register", "transfer": "transfer_register"}
                params = {"register": register}
                if operation == "read":
                    params["length"] = length
                elif operation == "write" and value is None:
                    raise ValueError("A value is required to write a register")
                elif value is not None:
                    params["value"] = value
                result = item["object"].pinpilot_action(names[operation], params)
                return result.get("data", result)
            bus = item["object"]
            options = item["options"]
            if item["kind"] == "i2c_custom":
                address = int(options.get("address", 0x48))
                if operation == "read": return bus.read_i2c_block_data(address, register, min(max(length, 1), 32))
                if operation == "write" and value is not None:
                    bus.write_byte_data(address, register, value & 255)
                    return {"written": value & 255}
            else:
                if operation == "transfer": return bus.xfer2([register & 255] + ([value & 255] if value is not None else []))
            raise ValueError("Invalid transaction for configured bus")

    def describe(self, device_id: str) -> dict[str, Any]:
        item = self._devices[device_id]
        obj = item["object"]
        definition = self.definition(device_id)
        result: dict[str, Any] = {
            "id": device_id,
            "kind": item["kind"],
            "direction": definition.direction,
            "pin": item["pins"][0] if item["pins"] else None,
            "pins": item["pins"],
            "mock": self.mock,
        }
        if isinstance(obj, Instance):
            ports = obj.state or {}
            error = item.get("plugin_state_error") or obj.worker_error
            result.update(ports=ports, value=next(iter(ports.values())) if len(ports) == 1 else ports,
                          configured_outputs=list(definition.outputs), definition=definition.public_dict(),
                          available=not error, sensor_error=error)
            result.update(obj.status)
            if error:
                result["available"] = False
            return result
        try:
            custom_state = getattr(obj, "pinpilot_state", None)
            if callable(custom_state):
                custom_value = item.get("plugin_state")
                if isinstance(custom_value, dict):
                    result["ports"] = extract_published_ports(item["kind"], custom_value)
                    result["value"] = custom_value.get("value", next(iter(custom_value.values())) if len(custom_value) == 1 else custom_value)
                    for key in ("status_code", "ok", "error", "field_errors", "waiting_for_data", "available"):
                        if key in custom_value:
                            result[key] = custom_value[key]
                elif custom_value is not None:
                    result["value"] = custom_value
                elif not item.get("plugin_state_polled"):
                    result.update(value=None, waiting_for_data=True)
                else:
                    result["value"] = None
                if item.get("plugin_state_error"):
                    result["sensor_error"] = item["plugin_state_error"]
            else:
                result.update(gpiozero_factory.read_driver(item["kind"], obj, item["options"]))
        except Exception as exc:
            result.update(value=None, sensor_error=str(exc))
        return result

    def list_devices(self) -> list[dict[str, Any]]:
        with self._lock: return [self.describe(device_id) for device_id in self._devices]

    def has_plugin_state_reader(self, device_id: str) -> bool:
        with self._lock:
            item = self._devices.get(device_id)
            return bool(item and callable(getattr(item["object"], "pinpilot_state", None)))

    def poll_due_devices(self) -> list[dict[str, Any]]:
        """Poll declared plugin data outputs at each device's configured cadence."""
        now = time.monotonic()
        due: list[tuple[str, dict[str, Any], bool]] = []
        with self._lock:
            for device_id, item in self._devices.items():
                has_plugin_state = callable(getattr(item["object"], "pinpilot_state", None))
                pollable = has_plugin_state
                if pollable and now - item["last_polled"] >= (item["poll_interval_ms"] or 1000) / 1000:
                    item["last_polled"] = now
                    due.append((device_id, item, has_plugin_state))
        updated: list[dict[str, Any]] = []
        for device_id, item, has_plugin_state in due:
            if has_plugin_state:
                try:
                    state = item["object"].pinpilot_state()
                    if not isinstance(state, (dict, list, str, int, float, bool, type(None))):
                        raise TypeError("pinpilot_state() must return JSON-compatible data")
                    item["plugin_state"] = state
                    item["plugin_state_error"] = None
                except Exception as exc:
                    item["plugin_state_error"] = str(exc)
                    logger.exception("Plugin state polling failed for device %s", device_id)
                item["plugin_state_polled"] = True
            with self._lock:
                if self._devices.get(device_id) is not item:
                    continue
                state = self.describe(device_id)
                definition = self.definition(device_id)
                state.setdefault("configured_outputs", list(definition.outputs))
                state["poll_interval_ms"] = item["poll_interval_ms"]
                if isinstance(item["object"], Instance):
                    reading_at = item["object"].state_at
                    if (item["kind"] == "http_json_source" and item["object"].status.get("sampled_at") is not None):
                        reading_at = item["object"].status["sampled_at"]
                        state["poll_interval_ms"] = item["object"].args["options"].get("interval_seconds", 0) * 1000
                    state["reading_at"] = reading_at
            updated.append(state)
        return updated

    def simulate_button(self, device_id: str, pressed: bool) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not self.mock: raise RuntimeError("Simulation is only available in mock mode")
            if not item or item["kind"] not in {"button", "pir"}: raise KeyError("Button or motion sensor not found")
            if item["definition"].bundled:
                return self.bundled_command(device_id, "_simulate", {"pressed": pressed})
            pin = item["object"].pin
            if item["kind"] == "button": pin.drive_low() if pressed else pin.drive_high()
            else: pin.drive_high() if pressed else pin.drive_low()
            return self.describe(device_id)

    def remove(self, device_id: str) -> None:
        with self._lock:
            item = self._devices.pop(device_id, None)
            self.release_resources(device_id, item["pins"] if item else [])
            if item:
                close = getattr(item["object"], "close", None)
                if callable(close): close()

    def close(self) -> None:
        with self._lock:
            for device_id in list(self._devices): self.remove(device_id)
