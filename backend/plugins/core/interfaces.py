"""Manifest and binding validation for hardware interfaces."""

from dataclasses import replace
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.plugins.core.contracts import _localized_text
from backend.plugins.sdk import PinStateSource
from backend.plugins.core.pico_extensions import interface_with_extensions


class PinReading(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    mode: Literal["addressable_led_output"] | None = None
    frequency_hz: int | None = Field(default=None, gt=0)
    level: bool | None = None
    duty_cycle: float | None = Field(default=None, ge=0, le=1)
    normalized_value: float | None = Field(default=None, ge=0, le=1)
    voltage: float | None = None
    active: bool | None = None
    high_impedance: bool | None = None
    source: PinStateSource | None = None


class InterfacePinSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    pins: dict[str, PinReading]
    source: PinStateSource | None = None
    status: Literal["ready", "unavailable", "unsupported"] = "ready"


def validate_pin_snapshot(interface, value):
    snapshot = InterfacePinSnapshot.model_validate(value)
    if snapshot.pins.keys() - {pin["id"] for pin in interface["pins"]}:
        raise ValueError("Pin snapshot refers to an undeclared physical pin")
    if any(not (reading.source or snapshot.source) for reading in snapshot.pins.values()):
        raise ValueError("Pin readings require a source")
    if snapshot.status != "ready":
        snapshot.pins = {}
    return snapshot.model_dump(exclude_none=True)


def exchange_pin_reading(capability, value, result):
    """Infer only documented transaction values, without further hardware access."""
    def normalized(number):
        return type(number) in (int, float) and 0 <= number <= 1

    if capability == "digital_write" and type(value) is bool:
        return {"level": value, "source": "commanded"}
    if capability in {"pwm_write", "servo_write"} and normalized(value):
        return {"duty_cycle": value, "source": "commanded"}
    if capability == "analog_read" and normalized(result):
        return {"normalized_value": result, "source": "cached"}
    if isinstance(result, dict):
        if capability == "gpio_edges" and type(result.get("level")) is bool:
            return {"level": result["level"], "source": "cached"}
        if capability == "digital_edges" and type(result.get("pressed")) is bool:
            return {"active": result["pressed"], "source": "cached"}
    return None


class InterfaceBinding(BaseModel):
    model_config = ConfigDict(extra="forbid")
    interface_id: str = Field(min_length=1, max_length=100)
    terminals: dict[str, str] = Field(min_length=1, max_length=64)


def declarations(spec, location):
    def valid_record_text(key, value):
        if key == "label" and isinstance(value, dict):
            return _localized_text(value) and all(len(text) <= 120 for text in value.values())
        return isinstance(value, str) and bool(value.strip()) and len(value) <= 120

    def records(value, path, required):
        if not isinstance(value, list) or not 1 <= len(value) <= 64:
            raise ValueError(f"{path}: expected 1–64 entries")
        seen = set()
        for item in value:
            if not isinstance(item, dict) or any(
                not valid_record_text(key, item.get(key))
                for key in required
            ):
                raise ValueError(f"{path}: each entry needs {', '.join(required)}")
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}", item["id"]):
                raise ValueError(f"{path}: invalid ID {item['id']}")
            if item["id"] in seen:
                raise ValueError(f"{path}: duplicate ID {item['id']}")
            seen.add(item["id"])
        return seen

    interface = spec.get("hardware_interface")
    terminals = spec.get("terminals")
    if ("hardware_interface" in spec or "terminals" in spec) and spec["category"] != "hardware":
        raise ValueError(f"{location}: hardware declarations require the hardware category")
    if "hardware_interface" in spec:
        if not isinstance(interface, dict):
            raise ValueError(f"{location}.hardware_interface: expected an interface declaration")
        path = f"{location}.hardware_interface"
        if "pin_state" in interface and type(interface["pin_state"]) is not bool:
            raise ValueError(f"{path}.pin_state: expected a boolean")
        pins = interface.get("pins")
        pin_ids = records(pins, f"{path}.pins", ("id", "label", "role"))
        for pin in pins:
            functions = pin.get("functions", [])
            if not isinstance(functions, list) or any(
                not isinstance(label, str) or not label.strip() or len(label) > 120 for label in functions
            ):
                raise ValueError(f"{path}.pins.{pin['id']}.functions: expected a list of signal labels")
        positions = [pin.get("position") for pin in pins]
        if any(type(pos) is not int or pos < 1 for pos in positions) or len(set(positions)) != len(positions):
            raise ValueError(f"{path}.pins: physical positions must be distinct positive integers")
        if interface.get("layout", "block") not in ("block", "dual_inline"):
            raise ValueError(f"{path}.layout: expected block or dual_inline")
        if interface.get("layout") == "dual_inline" and (len(pins) % 2 or set(positions) != set(range(1, len(pins) + 1))):
            raise ValueError(f"{path}.pins: dual_inline needs consecutively numbered pins on two equal sides")
        endpoints = interface.get("endpoints")
        records(endpoints, f"{path}.endpoints", ("id", "pin"))
        for endpoint in endpoints:
            capabilities = endpoint.get("capabilities")
            if (endpoint["pin"] not in pin_ids or not isinstance(capabilities, list) or not capabilities
                    or any(not isinstance(value, str) or not value.strip() for value in capabilities)):
                raise ValueError(f"{path}.endpoints.{endpoint['id']}: expected a known pin and capabilities")
        upstream = interface.get("upstream", [])
        if "upstream_resource" in interface and (type(interface["upstream_resource"]) is not int
                or interface["upstream_resource"] < 0 or spec.get("pin_roles")):
            raise ValueError(f"{path}.upstream_resource: expected a resource index on an interface without GPIO roles")
        if (not isinstance(upstream, list) or ("upstream_resource" not in interface and len(upstream) != len(spec.get("pin_roles", [])))
                or any(not isinstance(pin, str) or pin not in pin_ids for pin in upstream)
                or len(set(upstream)) != len(upstream)):
            raise ValueError(f"{path}.upstream: map each upstream GPIO role to one physical pin")
    if "terminals" in spec:
        records(terminals, f"{location}.terminals", ("id", "label", "capability"))
        for terminal in terminals:
            optional = terminal.get("optional_capabilities", [])
            if not isinstance(optional, list) or any(not isinstance(value, str) or not value.strip() for value in optional):
                raise ValueError(f"{location}.terminals: optional_capabilities must be an array of names")
            if "pin" in terminal and (not interface or terminal["pin"] not in pin_ids):
                raise ValueError(f"{location}.terminals: pin must refer to the interface's physical pinout")
    return interface, tuple(terminals or ())


def resolve_binding(definition, interface, mapping, provider_kind=None):
    interface = interface_with_extensions(interface, provider_kind, definition.pico_extensions)
    terminals = {terminal["id"]: terminal for terminal in definition.terminals}
    if not terminals or terminals.keys() != mapping.keys():
        raise ValueError("Map each required terminal to an interface endpoint")
    endpoints = {endpoint["id"]: endpoint for endpoint in interface["endpoints"]}
    resolved = {}
    for terminal, target in mapping.items():
        endpoint = endpoints.get(target)
        capability = terminals[terminal]["capability"]
        if not endpoint or capability not in endpoint["capabilities"]:
            raise ValueError(f"{terminal} needs an endpoint with {capability} capability")
        resolved[terminal] = endpoint
    pins = {endpoint["pin"] for endpoint in resolved.values()}
    if len(pins) != len(resolved):
        raise ValueError("Each terminal needs a distinct physical pin")
    capabilities = {name: [terminal["capability"], *(
        capability for capability in terminal.get("optional_capabilities", ())
        if capability in resolved[name]["capabilities"]
    )] for name, terminal in terminals.items()}
    return capabilities, pins


def connected_definition(definition, capabilities=None):
    if capabilities is None:
        rejected = {action["name"] for action in definition.actions if action.get("interface_only")}
    else:
        supported = tuple(capabilities.values())
        rejected = {
            action["name"] for action in definition.actions
            if action.get("local_only") or (
                action.get("interface_capability")
                and not any(action["interface_capability"] in terminal for terminal in supported)
            )
        }
    if not rejected:
        return definition
    return replace(definition,
                   actions=tuple(action for action in definition.actions if action["name"] not in rejected),
                   controls=tuple(control for control in definition.controls
                                  if control.get("action") not in rejected and control.get("off_action") not in rejected),
                   events=tuple(event for event in definition.events
                                if event["name"] not in {f"completed_{name}" for name in rejected}))


def interface_order(items, id_of, parent_of):
    """Order consumers after their providers. External parents keep their given ownership."""
    pending = {id_of(item): item for item in items}
    ordered = []
    while pending:
        ready = [key for key, item in pending.items() if parent_of(item) not in pending]
        if not ready:
            raise ValueError("Hardware interface connections contain a cycle")
        ordered.extend(pending.pop(key) for key in ready)
    return ordered
