"""gpiozero hardware drivers, board-aware pin checks, and pin ownership."""

from __future__ import annotations

import logging
import os
import threading
from typing import Any

from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin
from gpiozero.pins.native import NativeFactory

from backend.runtime.errors import error_message
from backend.devices.board import board_info, default_i2c_pins, validate_pin_use
from backend.plugins import get_device_definition
from backend.plugins.runtime import gpiozero_factory
from backend.plugins.base import DeviceDirection
from backend.plugins.core.translations import english_text
from backend.plugins.core.contracts import action_inputs
from backend.plugins.core.interfaces import InterfaceBinding, connected_definition, interface_order, resolve_binding
from backend.plugins.sdk import ResourceClaim
from backend.plugins.hardware_interfaces.pico_interface import PICO_KINDS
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

    def pin_states(self, device_id=None):
        """Collect read-only snapshots from active board drivers."""
        with self._lock:
            if device_id is not None:
                item = self._devices.get(device_id)
                if item is None or not item["definition"].hardware_interface:
                    raise KeyError("Hardware interface not found")
                parent_id = item.get("connection", {}).get("interface_id")
                if parent_id and (parent_id not in self._devices or not self.describe(parent_id)["available"]):
                    return {"pins": {}, "status": "unavailable", "simulated": self.mock}
                objects = [item["object"]]
            else:
                objects = [item["object"] for item in self._devices.values() if item["pins"]]
        pins = {}
        status = "ready"
        for obj in objects:
            if not obj.lock.acquire(blocking=False):
                if device_id is not None:
                    status = "busy"
                continue
            try:
                if obj.closed or not obj.worker or obj.worker.process.poll() is not None:
                    if device_id is not None:
                        status = "unavailable"
                    continue
                if device_id is None:
                    pins.update(obj.call("pin_states", pins=obj.args["pins"]))
                else:
                    return {**obj.read_interface_pins(), "simulated": self.mock}
            except (ValueError, RuntimeError, OSError):
                if device_id is not None:
                    status = "unavailable"
            finally:
                obj.lock.release()
        return {"pins": pins, "status": status, "simulated": self.mock}

    def set_board(self, model: str | None) -> dict[str, Any]:
        with self._lock:
            if self._pin_owners or any(self._resources.values()):
                raise RuntimeError("Remove configured devices before changing the board profile")
            self.board = board_info(model, software_pwm=self._software_pwm)
            return self.board

    def has_physical_devices(self) -> bool:
        with self._lock:
            return bool(self._pin_owners) or any(self._resources.values())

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
                if "lines" in resource:
                    lines = tuple(resource["lines"])
                elif kind == "i2c":
                    lines = tuple(default_i2c_pins(self.board))
                else:
                    lines = (10, 9, 11)
                if kind == "i2c" and lines and (len(lines) != 2 or None in lines or lines[0] == lines[1]):
                    raise ValueError("An I²C route requires distinct SDA and SCL GPIOs")
                exclusive = tuple(resource.get("exclusive", [8 - endpoint] if kind == "spi" and bus == 0 and endpoint in (0, 1) else []))
            elif resource["type"] == "os":
                path = resource.get("path")
                if not isinstance(path, str) or not os.path.isabs(path):
                    raise ValueError("OS resource paths must be absolute")
                group = key = (kind, os.path.realpath(path))
                lines = ()
                exclusive = tuple(resource.get("pins", []))
            elif kind == "mqtt":
                broker, port, topic = resource.get("broker"), resource.get("port"), resource.get("topic")
                if (not isinstance(broker, str) or not broker.strip() or type(port) is not int
                        or not 1 <= port <= 65535 or not isinstance(topic, str) or not topic
                        or any(char in topic for char in ("+", "#", "\x00"))):
                    raise ValueError("Invalid MQTT resource")
                group = key = (kind, broker.strip().lower(), port, topic)
                lines = exclusive = ()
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
        binding = InterfaceBinding.model_validate(config["connection"]) if config.get("connection") else None
        options, definition, resources = package.resolve(kind, config.get("options", {}))
        pins = list(config.get("pins", []))
        if not pins and definition.pins and config.get("pin") is not None:
            pins = [config["pin"]]
        if len(pins) != (0 if binding else definition.pins):
            raise ValueError(f"{english_text(definition.name)} requires exactly {definition.pins} GPIO pin(s)")
        fixed = definition.pin_constraints.get("fixed_bcm")
        if fixed and not binding and pins != fixed:
            raise ValueError(f"{english_text(definition.name)} requires BCM pins {', '.join(map(str, fixed))} in the declared signal order")
        with self._lock:
            interface_call = None
            driver_capabilities = None
            if binding:
                parent = self._devices.get(binding.interface_id)
                interface = parent["definition"].hardware_interface if parent else None
                ancestor = binding.interface_id
                while ancestor:
                    if ancestor == device_id:
                        raise ValueError("Hardware interface connections contain a cycle")
                    ancestor = self._devices.get(ancestor, {}).get("connection", {}).get("interface_id")
                if not interface:
                    raise ValueError("Select an active hardware interface")
                resources = []
                extension_revisions = {
                    capability: extension["revision"]
                    for extension in definition.pico_extensions if parent["kind"] in extension["boards"]
                    for capability in extension["capabilities"]
                }
                capabilities, endpoint_pins = resolve_binding(definition, interface, binding.terminals, parent["kind"])
                definition = connected_definition(definition, capabilities)
                bound_names = {name for names in capabilities.values() for name in names}
                runtime_names = {
                    wire: runtime
                    for extension in package.pico_extensions.values() if parent["kind"] in extension["boards"]
                    for wire, runtime in extension.get("runtime_capabilities", {}).items()
                    if wire in bound_names
                }
                wire_names = {runtime: wire for wire, runtime in runtime_names.items()}
                driver_capabilities = {
                    terminal: [runtime_names.get(name, name) for name in names]
                    for terminal, names in capabilities.items()
                }
                for ident, item in self._devices.items():
                    if (ident != device_id and item.get("connection", {}).get("interface_id") == binding.interface_id
                            and endpoint_pins.intersection(item["endpoint_pins"])):
                        raise ValueError("An interface pin is already assigned")
                def interface_call(capability, values):
                    capability = wire_names.get(capability, capability)
                    if not isinstance(values, dict) or not values or any(
                        capability not in capabilities.get(name, ()) for name in values
                    ):
                        raise ValueError("Operation exceeds the hardware interface binding")
                    active_parent = self._devices.get(binding.interface_id)
                    if not active_parent:
                        raise ValueError("Hardware interface is unavailable")
                    try:
                        result = active_parent["object"].exchange(
                            capability, {binding.terminals[name]: value for name, value in values.items()},
                            extension_revision=extension_revisions.get(capability),
                        )
                    except (ValueError, RuntimeError) as exc:
                        if item := self._devices.get(device_id):
                            item["plugin_state_error"] = str(exc)
                        raise
                    if item := self._devices.get(device_id):
                        item.pop("plugin_state_error", None)
                    if isinstance(result, dict):
                        return {name: result[binding.terminals[name]] for name in values if binding.terminals[name] in result}
                    return result
            else:
                definition = connected_definition(definition)
            for child in self._devices.values():
                connection = child.get("connection", {})
                if connection.get("interface_id") != device_id:
                    continue
                interface = definition.hardware_interface
                if not interface:
                    raise ValueError("Disconnect attached devices before removing interface capabilities")
                child_capabilities, child_pins = resolve_binding(child["definition"], interface, connection["terminals"], kind)
                if child_capabilities != child["terminal_capabilities"] or child_pins != child["endpoint_pins"]:
                    raise ValueError("Disconnect attached devices before changing their interface endpoints")
            self._remove(device_id)
            try:
                if fixed and resources:
                    for pin, role in zip(pins, definition.pin_roles):
                        validate_pin_use(self.board, pin, role)
                    self.claim_resources(device_id, resources)
                    claimed = {pin for _, shared, exclusive in self._resources[device_id] for pin in (*shared, *exclusive)}
                    if set(pins) - claimed:
                        raise ValueError("Fixed pins must be covered by the device's resource claims")
                else:
                    self.allocate_pins(device_id, pins, list(definition.pin_roles))
                    self.claim_resources(device_id, resources)
                upstream_pins = pins
                if definition.hardware_interface and "upstream_resource" in definition.hardware_interface:
                    resource_index = definition.hardware_interface["upstream_resource"]
                    claims = self._resources[device_id]
                    if resource_index < len(claims):
                        _, lines, exclusive = claims[resource_index]
                        upstream_pins = [*lines, *exclusive]
                        if upstream_pins and len(upstream_pins) != len(definition.hardware_interface["upstream"]):
                            raise ValueError("Interface upstream pins do not match its resource")
            except Exception:
                self.release_resources(device_id, pins)
                raise
        try:
            obj = Instance(package, definition, device_id, options, pins, resources, self.mock, on_event, interface_call=interface_call,
                           terminal_capabilities=driver_capabilities)
        except Exception:
            with self._lock:
                self.release_resources(device_id, pins)
            raise
        with self._lock:
            self._devices[device_id] = {"kind": kind, "definition": definition, "pins": pins, "object": obj, "upstream_pins": upstream_pins}
            if binding:
                self._devices[device_id].update(connection=binding.model_dump(), endpoint_pins=endpoint_pins,
                                                terminal_capabilities=capabilities)
            return self.describe(device_id)

    def pico_extensions(self, device_id, kind, extension_id=None):
        with self._lock:
            item = self._devices.get(device_id)
            if not item or item["kind"] not in PICO_KINDS:
                raise KeyError("Pico interface not found")
            package = KINDS.get(kind)
            if package is None:
                raise KeyError("Plugin device kind not found")
            obj = item["object"]
            extensions = {
                extension["id"]: extension
                for extension in package.contract(kind).pico_extensions
                if item["kind"] in extension["boards"]
            }
            if extension_id is not None:
                if extension_id not in extensions:
                    raise ValueError("This device kind has no matching Pico extension")
                active = next(ext for ext in package.pico_extensions.values() if ext["id"] == extension_id)
                for child in self._devices.values():
                    if child.get("connection", {}).get("interface_id") != device_id:
                        continue
                    for spec in child["definition"].pico_extensions:
                        if spec["id"] == extension_id and spec["revision"] != active["revision"]:
                            raise ValueError("The live device still uses a previous plugin version. Reload the device before updating the extension.")
            else:
                active = None
        with obj.lock:
            obj.ensure_open()
            if active is not None:
                return {"status": obj.call("run", name="_pico_extension_install",
                                          parameters=active, action_timeout=60)}
            if not extensions:
                return {"extensions": {}}
            slots = {ext["id"]: ext["slot"] for ext in package.pico_extensions.values()}
            specs = [{**spec, "slot": slots[spec["id"]]} for spec in extensions.values()]
            status = obj.call("run", name="_pico_extension_status", parameters={"extensions": specs})
            return {"extensions": status}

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
        obj.pinpilot_action(action, parameters)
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
            if not item or item["kind"] != "servo": raise KeyError("Servo not found")
        return self.execute_action(device_id, "set_position", {"position": value})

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
            return self.bundled_command(device_id, "_rgb", {"value": list(color)})

    def execute_action(self, device_id: str, action: str, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run a declared plugin action or one of the built-in device actions."""
        parameters = parameters or {}
        with self._lock:
            item = self._devices.get(device_id)
            if not item:
                raise KeyError(f"Device '{device_id}' is not active")
            obj = item["object"]
        sampled = any(spec["name"] == action and spec.get("sample_interval_ms") for spec in item["definition"].actions)
        try:
            if item["kind"] == "unipolar_stepper" and action == "move":
                with obj.lock:
                    result = obj.pinpilot_action(action, parameters)
                    parent = self._devices.get(item.get("connection", {}).get("interface_id"))
                    if parent and any(event["name"] == "movement_completed" for event in parent["definition"].events):
                        spec = next(spec for spec in item["definition"].actions if spec["name"] == action)
                        payload = {"steps": action_inputs(spec, parameters)["steps"], "position": obj.state["position"]}
                        parent["object"].emit("movement_completed", payload)
            else:
                result = obj.pinpilot_action(action, parameters)
        except (ValueError, RuntimeError, OSError) as exc:
            if sampled:
                with self._lock:
                    item["read_error"] = error_message(exc)
            raise
        with self._lock:
            if sampled:
                item.pop("read_error", None)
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
        if definition.hardware_interface:
            result["upstream_pins"] = item["upstream_pins"]
        if "connection" in item:
            result["connection"] = item["connection"]
        shared_i2c_pins = list(dict.fromkeys(
            pin for key, lines, _ in self._resources.get(device_id, ())
            if key[0] == "i2c" for pin in lines
        ))
        if shared_i2c_pins:
            result["shared_i2c_pins"] = shared_i2c_pins
        state_at = obj.state_at
        ports = obj.state or {}
        error = item.get("plugin_state_error") or obj.worker_error
        parent_id = item.get("connection", {}).get("interface_id")
        while not error and parent_id:
            parent = self._devices.get(parent_id)
            if not parent:
                error = "Hardware interface is unavailable"
                break
            ancestor = parent["object"]
            error = parent.get("plugin_state_error") or ancestor.worker_error
            if not error and ancestor.status.get("available") is False:
                error = ancestor.status.get("error") or "Hardware interface is unavailable"
            parent_id = parent.get("connection", {}).get("interface_id")
        result.update(ports=ports, value=next(iter(ports.values())) if len(ports) == 1 else ports,
                      configured_outputs=list(definition.outputs), definition=definition.public_dict(),
                      available=not error, sensor_error=item.get("read_error") or error, reading_at=state_at,
                      last_read_at=obj.observed_at, state_at=state_at)
        result.update(obj.status)
        if item["kind"] == "rgb_led" and state_at is not None:
            result.update(value=ports.get("value"), state_at=state_at)
        if error:
            result["available"] = False
        return result

    def list_devices(self) -> list[dict[str, Any]]:
        with self._lock: return [self.describe(device_id) for device_id in self._devices]

    def simulate_button(self, device_id: str, pressed: bool) -> dict[str, Any]:
        with self._lock:
            item = self._devices.get(device_id)
            if not self.mock: raise RuntimeError("Simulation is only available in mock mode")
            if not item or item["kind"] not in {"button", "pir"}: raise KeyError("Button or motion sensor not found")
            item["object"].pinpilot_action("_simulate", {"pressed": pressed})
            return self.describe(device_id)

    def remove(self, device_id: str) -> None:
        with self._lock:
            if any(item.get("connection", {}).get("interface_id") == device_id for item in self._devices.values()):
                raise ValueError("Disconnect attached devices before changing the interface")
            self._remove(device_id)

    def _remove(self, device_id):
        item = self._devices.pop(device_id, None)
        self.release_resources(device_id, item["pins"] if item else [])
        if item:
            item["object"].close()

    def close(self) -> None:
        with self._lock:
            ordered = interface_order(self._devices, lambda ident: ident,
                                      lambda ident: self._devices[ident].get("connection", {}).get("interface_id"))
            for device_id in reversed(ordered):
                self._remove(device_id)
