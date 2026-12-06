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
from backend.plugins.sdk import ResourceClaim
from backend.plugins.v2 import Instance, KINDS

logger = logging.getLogger(__name__)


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
        return self._devices[device_id]["definition"]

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
        if package is None:
            raise ValueError(f"Unsupported device kind: {kind}")
        return self.add_package_instance(package, device_id, kind, config, on_event)

    def bundled_command(self, device_id, action, parameters):
        obj = self._devices[device_id]["object"]
        if not obj.definition.bundled:
            raise ValueError("This control is available only for bundled drivers")
        obj.bundled_action(action, parameters)
        return self.describe(device_id)

    def set_output(self, device_id: str, value: bool) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not item or get_device_definition(item["kind"]).direction != DeviceDirection.OUTPUT:
                raise KeyError(f"No boolean output device named '{device_id}'")
            return self.bundled_command(device_id, "_power", {"enabled": value})

    def set_brightness(self, device_id: str, value: float) -> dict[str, Any]:
        if not 0 <= value <= 1:
            raise ValueError("LED brightness must be between 0 and 1")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] != "led":
                raise KeyError(f"No dimmable LED named '{device_id}'")
            return self.bundled_command(device_id, "set_brightness", {"brightness": value})

    def set_servo(self, device_id: str, value: float) -> dict[str, Any]:
        if not -1 <= value <= 1: raise ValueError("Servo position must be between -1 and 1")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] not in {"servo", "angular_servo"}: raise KeyError("Servo not found")
            return self.bundled_command(device_id, "set_position", {"position": value})

    def command_output(self, device_id: str, command: str) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not item:
                raise KeyError(f"No output device named '{device_id}'")
            if any(action["name"] == command for action in item["definition"].actions):
                return self.bundled_command(device_id, command, {})
            return self.describe(device_id)

    def set_display_text(self, device_id: str, text: str) -> dict[str, Any]:
        if len(text) != 1:
            raise ValueError("A GPIO Zero LEDCharDisplay can show one character at a time")
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] != "led_char_display":
                raise KeyError("Seven-segment character display not found")
            return self.bundled_command(device_id, "write_text", {"text": text})

    def set_rgb(self, device_id: str, value: list[float] | tuple[float, ...]) -> dict[str, Any]:
        color = gpiozero_factory.rgb_channels(value)
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] != "rgb_led": raise KeyError("RGB LED not found")
            return self.bundled_command(device_id, "_rgb", {"value": color})

    def execute_action(self, device_id: str, action: str, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run a declared plugin action or one of the built-in device actions."""
        parameters = parameters or {}
        with self._lock:
            item = self._devices.get(device_id)
            if not item:
                raise KeyError(f"Device '{device_id}' is not active")
            obj = item["object"]
        result = obj.pinpilot_action(action, parameters)
        return {**self.describe(device_id), "action_result": result}

    def bus_transaction(self, device_id: str, operation: str, register: int, value: int | None = None, length: int = 1) -> Any:
        with self._lock:
            item = self._devices.get(device_id)
            if not item or not item["definition"].bundled or item["kind"] not in {"i2c_custom", "spi_custom"}:
                raise KeyError("Custom bus device not found")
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
        shared_i2c_pins = list(dict.fromkeys(
            pin for key, lines, _ in self._resources.get(device_id, ())
            if key[0] == "i2c" for pin in lines
        ))
        if shared_i2c_pins:
            result["shared_i2c_pins"] = shared_i2c_pins
        state_at = obj.state_at
        ports = obj.state or {}
        error = item.get("plugin_state_error") or obj.worker_error
        result.update(ports=ports, value=next(iter(ports.values())) if len(ports) == 1 else ports,
                      configured_outputs=list(definition.outputs), definition=definition.public_dict(),
                      available=not error, sensor_error=error)
        result.update(obj.status)
        if item["kind"] == "rgb_led" and state_at is not None:
            result.update(value=ports.get("value"), state_at=state_at)
        if error:
            result["available"] = False
        return result

    def list_devices(self) -> list[dict[str, Any]]:
        with self._lock: return [self.describe(device_id) for device_id in self._devices]

    def poll_due_devices(self) -> list[dict[str, Any]]:
        """Poll declared plugin data outputs at each device's configured cadence."""
        now = time.monotonic()
        due = []
        with self._lock:
            for device_id, item in self._devices.items():
                if now - item["last_polled"] >= (item["poll_interval_ms"] or 1000) / 1000:
                    item["last_polled"] = now
                    due.append((device_id, item))
        updated = []
        for device_id, item in due:
            obj = item["object"]
            try:
                obj.pinpilot_state()
                item["plugin_state_error"] = None
            except Exception as exc:
                item["plugin_state_error"] = str(exc)
                logger.exception("Plugin state polling failed for device %s", device_id)
            with self._lock:
                if self._devices.get(device_id) is not item:
                    continue
                state = self.describe(device_id)
                state["poll_interval_ms"] = item["poll_interval_ms"]
                state["reading_at"] = obj.state_at
                if item["kind"] == "http_json_source" and obj.status.get("sampled_at") is not None:
                    state["reading_at"] = obj.status["sampled_at"]
                    state["poll_interval_ms"] = obj.args["options"].get("interval_seconds", 0) * 1000
            updated.append(state)
        return updated

    def simulate_button(self, device_id: str, pressed: bool) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not self.mock: raise RuntimeError("Simulation is only available in mock mode")
            if not item or item["kind"] not in {"button", "pir"}: raise KeyError("Button or motion sensor not found")
            return self.bundled_command(device_id, "_simulate", {"pressed": pressed})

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
