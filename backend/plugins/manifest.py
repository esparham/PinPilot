"""Declarative plugin manifests: define a data source or GPIO device as JSON.

A manifest is a JSON document with a fixed shape. It is validated, then compiled
into the same ``DevicePlugin`` / ``DeviceDefinition`` objects a Python plugin
produces, so the rest of PinPilot cannot tell the two apart. That is the whole
point: a user who can write JSON can add a source or a GPIO device without
touching Python, and everything downstream (catalog, builder, automations,
telemetry) keeps working unchanged.

Shape::

    {
      "manifest_version": 1,
      "plugin_id": "acme-weather",
      "name": "Acme weather",
      "version": "1.0.0",
      "devices": [ { ... } ]
    }

Two device types:

``source``  fetches data (``http``, ``command``, ``file``, ``static``), extracts
            named ports with field mappings or a JavaScript transform, and
            publishes them on an interval.
``gpio``    drives a gpiozero class from declared pins, options, outputs and
            actions.

Option values are available inside every string as ``{{option_name}}``, so one
manifest can describe a family of endpoints without any code. Extraction reuses
``response_map`` — the same engine the HTTP source uses — so a manifest gets the
field mapper, the reducers and the sandboxed JS transform for free.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin

MANIFEST_VERSION = 1
MAX_MANIFEST_BYTES = 512 * 1024
MAX_DEVICES = 32
MAX_OPTIONS = 64
MAX_FIELDS = 64
MAX_OUTPUTS = 64
MAX_ACTIONS = 64
MAX_EVENTS = 32

IDENTIFIER = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]{0,63}$")
KIND_PATTERN = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
PLUGIN_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
TEMPLATE = re.compile(r"\{\{\s*([a-zA-Z][a-zA-Z0-9_]*)\s*\}\}")

OPTION_TYPES = (
    "boolean", "number", "integer", "text", "json",
    # Choices and collections. A plugin that needs "pick a unit" or "list of
    # cities" declares one of these instead of inventing a text format the UI
    # cannot render.
    "select", "radio", "multiselect", "text_list", "number_list",
    # Masked input for keys and passwords, and a monospace block for snippets.
    "secret", "code",
)
#: Types whose value is a list, and the element type each one holds.
LIST_OPTION_TYPES = {"multiselect": str, "text_list": str, "number_list": float}
#: Types that carry a fixed set of choices in ``options``.
CHOICE_OPTION_TYPES = ("select", "radio", "multiselect")
PORT_TYPES = ("boolean", "number", "integer", "text", "json", "array")
TRANSPORTS = ("http", "command", "file", "static", "script")

# Pin primitives a custom GPIO device may put on each of its declared pins.
PIN_PRIMITIVES = ("digital_output", "pwm_output", "digital_input", "button")

MAX_CUSTOM_PINS = 32
MAX_SCRIPT_CHARS = 60_000


class ManifestError(ValueError):
    """A manifest is structurally invalid. The message is shown to the user."""


# --------------------------------------------------------------------------
# gpiozero drivers a manifest may name
# --------------------------------------------------------------------------

def _driver_table() -> dict[str, dict[str, Any]]:
    """Allowlisted gpiozero classes, with the constructor argument each pin fills.

    A manifest names a class from this table; it never names an arbitrary import.
    ``pin_params`` fixes the positional order, which is why ``distance`` lists
    echo before trigger — the manifest's pin roles follow this order. A class
    missing from this gpiozero build is skipped rather than breaking the catalog.
    """
    import gpiozero

    candidates = {
        "LED": (["pin"], {}),
        "PWMLED": (["pin"], {}),
        "RGBLED": (["red", "green", "blue"], {}),
        "LEDBoard": (["*pins"], {}),
        "LEDBarGraph": (["*pins"], {}),
        "LEDCharDisplay": (["*pins"], {}),
        "TrafficLights": (["red", "amber", "green"], {}),
        "Button": (["pin"], {}),
        "Buzzer": (["pin"], {}),
        "DigitalOutputDevice": (["pin"], {}),
        "DigitalInputDevice": (["pin"], {}),
        "MotionSensor": (["pin"], {}),
        "LightSensor": (["pin"], {}),
        "SmoothedInputDevice": (["pin"], {}),
        "DistanceSensor": (["echo", "trigger"], {}),
        "Servo": (["pin"], {}),
        "AngularServo": (["pin"], {}),
        "Motor": (["forward", "backward"], {}),
        "Robot": (["left", "right"], {}),
        "RotaryEncoder": (["a", "b"], {}),
        # Pinless host sensors: a manifest can expose them as GPIO-type devices
        # with zero pins, which is how a board-less reading joins the catalog.
        "CPUTemperature": ([], {}),
        "LoadAverage": ([], {}),
        "DiskUsage": ([], {}),
        "PingServer": ([], {}),
    }

    table: dict[str, dict[str, Any]] = {}
    for name, (pin_params, extra) in candidates.items():
        driver_class = getattr(gpiozero, name, None)
        if driver_class is None:
            continue
        table[name] = {"class": driver_class, "pin_params": pin_params, **extra}
    return table


# Attributes a declared GPIO output may read, and how to coerce them.
READ_SOURCES = {
    "value": "value",
    "is_active": "is_active",
    "is_lit": "is_lit",
    "is_pressed": "is_pressed",
    "motion_detected": "motion_detected",
    "light_detected": "light_detected",
    "steps": "steps",
    "distance": "distance",
    "temperature": "temperature",
    "humidity": "humidity",
    "angle": "angle",
    "state": "state",
}

# Event attributes a declared GPIO event may bind to.
EVENT_BINDINGS = ("when_pressed", "when_released", "when_activated", "when_deactivated",
                  "when_motion", "when_no_motion", "when_dark", "when_light",
                  "when_rotated", "when_rotated_clockwise",
                  "when_rotated_counter_clockwise")


# --------------------------------------------------------------------------
# Validation helpers
# --------------------------------------------------------------------------

def _text(value: Any, field: str, *, required: bool = True, limit: int = 200) -> str:
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ManifestError(f"{field} must be text")
    value = value.strip()
    if required and not value:
        raise ManifestError(f"{field} is required")
    if len(value) > limit:
        raise ManifestError(f"{field} is longer than {limit} characters")
    return value


def _identifier(value: Any, field: str) -> str:
    name = _text(value, field, limit=64)
    if not IDENTIFIER.match(name):
        raise ManifestError(
            f"{field} '{name}' must start with a letter and contain only letters, "
            "digits or underscores"
        )
    return name


def _number(value: Any, field: str, *, minimum: float, maximum: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ManifestError(f"{field} must be a number")
    if not minimum <= value <= maximum:
        raise ManifestError(f"{field} must be between {minimum:g} and {maximum:g}")
    return value


def _validate_options(raw: Any) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ManifestError("options must be an array")
    if len(raw) > MAX_OPTIONS:
        raise ManifestError(f"options may hold at most {MAX_OPTIONS} fields")
    options: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ManifestError(f"options[{index}] must be an object")
        name = _identifier(item.get("name"), f"options[{index}].name")
        if name in seen:
            raise ManifestError(f"Two options are both named '{name}'")
        seen.add(name)
        kind = _text(item.get("type", "text"), f"option '{name}' type", limit=16).lower()
        if kind not in OPTION_TYPES:
            raise ManifestError(
                f"option '{name}' type must be one of: {', '.join(OPTION_TYPES)}"
            )
        option: dict[str, Any] = {
            "name": name,
            "label": _text(item.get("label", name), f"option '{name}' label", limit=100),
            "type": kind,
            "default": item.get("default"),
        }
        # A choice type without choices is a UI dead end: the renderer would have
        # nothing to show. Catch it at validation, where the message can name the
        # field, rather than at render time.
        choices_raw = item.get("options")
        rendered_choices: list[dict[str, str]] = []
        if choices_raw is not None:
            if not isinstance(choices_raw, list) or len(choices_raw) > 64:
                raise ManifestError(f"option '{name}' options must be an array of at most 64 choices")
            for choice in choices_raw:
                if not isinstance(choice, dict):
                    raise ManifestError(f"option '{name}' choices must be objects with value and label")
                rendered_choices.append({
                    "value": _text(choice.get("value"), f"option '{name}' choice value", limit=200),
                    "label": _text(choice.get("label", choice.get("value")),
                                   f"option '{name}' choice label", limit=100),
                })
            option["options"] = rendered_choices
        if kind in CHOICE_OPTION_TYPES and not rendered_choices:
            raise ManifestError(
                f"option '{name}' is a {kind} and needs an options array of choices"
            )

        if option["default"] is None:
            option["default"] = _option_default(kind, rendered_choices)
        _check_option_default(name, kind, option["default"], rendered_choices)

        for extra in ("placeholder", "help", "language", "pattern"):
            if item.get(extra) is not None:
                option[extra] = _text(item[extra], f"option '{name}' {extra}", required=False, limit=300)
        if item.get("required") is not None:
            option["required"] = bool(item["required"])
        for bound in ("min", "max", "step", "max_items"):
            if item.get(bound) is not None:
                option[bound] = _number(item[bound], f"option '{name}' {bound}",
                                        minimum=-1e12, maximum=1e12)
        options.append(option)
    return options


def _option_default(kind: str, choices: list[dict[str, str]]) -> Any:
    """The value a fresh form starts from, derived from the declared type."""
    if kind in LIST_OPTION_TYPES:
        return []
    if kind == "boolean":
        return False
    if kind in {"number", "integer"}:
        return 0
    if kind == "json":
        return []
    if kind in CHOICE_OPTION_TYPES:
        # A single choice defaults to its first option so the form is valid
        # before the user touches it; a multiselect stays empty.
        return choices[0]["value"] if kind != "multiselect" and choices else ""
    return ""


def _check_option_default(name: str, kind: str, value: Any, choices: list[dict[str, str]]) -> None:
    """Reject a default the declared type cannot hold."""
    if kind in LIST_OPTION_TYPES:
        if not isinstance(value, list):
            raise ManifestError(f"option '{name}' default must be an array for type {kind}")
        element = LIST_OPTION_TYPES[kind]
        for item in value:
            if element is float:
                if isinstance(item, bool) or not isinstance(item, (int, float)):
                    raise ManifestError(f"option '{name}' default must hold only numbers")
            elif not isinstance(item, str):
                raise ManifestError(f"option '{name}' default must hold only text values")
        if kind == "multiselect" and choices:
            allowed = {choice["value"] for choice in choices}
            for item in value:
                if item not in allowed:
                    raise ManifestError(
                        f"option '{name}' default '{item}' is not one of its choices"
                    )
        return
    if kind == "boolean":
        if not isinstance(value, bool):
            raise ManifestError(f"option '{name}' default does not match its boolean type")
        return
    if kind == "integer":
        if isinstance(value, bool) or not isinstance(value, int):
            raise ManifestError(f"option '{name}' default does not match its integer type")
        return
    if kind == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ManifestError(f"option '{name}' default does not match its number type")
        return
    if kind == "json":
        if not isinstance(value, (list, dict)):
            raise ManifestError(f"option '{name}' default does not match its json type")
        return
    if not isinstance(value, str):
        raise ManifestError(f"option '{name}' default does not match its {kind} type")
    if kind in CHOICE_OPTION_TYPES and choices:
        if value and value not in {choice["value"] for choice in choices}:
            raise ManifestError(f"option '{name}' default '{value}' is not one of its choices")


def _validate_ports(raw: Any, field: str) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ManifestError(f"{field} must be an array")
    if len(raw) > MAX_OUTPUTS:
        raise ManifestError(f"{field} may hold at most {MAX_OUTPUTS} ports")
    ports: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ManifestError(f"{field}[{index}] must be an object")
        name = _identifier(item.get("name"), f"{field}[{index}].name")
        if name in seen:
            raise ManifestError(f"Two ports are both named '{name}'")
        seen.add(name)
        kind = _text(item.get("type", "json"), f"port '{name}' type", limit=16).lower()
        if kind not in PORT_TYPES:
            raise ManifestError(f"port '{name}' type must be one of: {', '.join(PORT_TYPES)}")
        port: dict[str, Any] = {
            "name": name,
            "label": _text(item.get("label", name), f"port '{name}' label", limit=100),
            "type": kind,
        }
        unit = _text(item.get("unit", ""), f"port '{name}' unit", required=False, limit=32)
        if unit:
            port["unit"] = unit
        if item.get("read") is not None:
            read = _text(item["read"], f"port '{name}' read", limit=32)
            if read not in READ_SOURCES:
                raise ManifestError(
                    f"port '{name}' read must be one of: {', '.join(sorted(READ_SOURCES))}"
                )
            port["read"] = read
        # A custom GPIO port reads a declared pin role rather than a fixed
        # gpiozero attribute, so it names the role directly.
        if item.get("pin") is not None:
            port["pin"] = _identifier(item["pin"], f"port '{name}' pin")
        if item.get("scale") is not None:
            port["scale"] = _number(item["scale"], f"port '{name}' scale",
                                    minimum=-1e9, maximum=1e9)
        ports.append(port)
    return ports


def _validate_actions(raw: Any) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ManifestError("actions must be an array")
    if len(raw) > MAX_ACTIONS:
        raise ManifestError(f"actions may hold at most {MAX_ACTIONS} entries")
    actions: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ManifestError(f"actions[{index}] must be an object")
        name = _identifier(item.get("name"), f"actions[{index}].name")
        if name in seen:
            raise ManifestError(f"Two actions are both named '{name}'")
        seen.add(name)
        action: dict[str, Any] = {
            "name": name,
            "label": _text(item.get("label", name), f"action '{name}' label", limit=100),
            "call": _identifier(item.get("call", name), f"action '{name}' call"),
        }
        # A custom GPIO action targets a declared pin role and may take a value
        # to assign, instead of naming a driver method.
        if item.get("pin") is not None:
            action["pin"] = _identifier(item["pin"], f"action '{name}' pin")
        if item.get("parameter") is not None:
            action["parameter"] = _identifier(item["parameter"], f"action '{name}' parameter")
            # The API layer validates supplied parameters against a declared
            # ``parameters`` array, so the singular binding also publishes one.
            param_type = _text(item.get("parameter_type", "number"),
                               f"action '{name}' parameter_type", limit=16).lower()
            if param_type not in ("boolean", "number", "integer", "text"):
                raise ManifestError(
                    f"action '{name}' parameter_type must be boolean, number, integer or text"
                )
            action["parameters"] = [{"name": action["parameter"], "type": param_type}]
            # A parameterized custom action assigns the pin's ``value``; naming
            # the action itself as the method would be misleading in the file.
            action["call"] = "value"
        parameters = item.get("parameters") or []
        if not isinstance(parameters, list) or len(parameters) > 16:
            raise ManifestError(f"action '{name}' parameters must be an array of at most 16 fields")
        rendered = []
        for parameter in parameters:
            if not isinstance(parameter, dict):
                raise ManifestError(f"action '{name}' parameters must be objects")
            p_name = _identifier(parameter.get("name"), f"action '{name}' parameter name")
            p_type = _text(parameter.get("type", "text"), f"parameter '{p_name}' type", limit=16).lower()
            if p_type not in ("boolean", "number", "integer", "text"):
                raise ManifestError(f"parameter '{p_name}' type must be boolean, number, integer or text")
            entry: dict[str, Any] = {"name": p_name, "type": p_type}
            if parameter.get("label") is not None:
                entry["label"] = _text(parameter["label"], f"parameter '{p_name}' label", limit=100)
            if "default" in parameter:
                entry["default"] = parameter["default"]
            rendered.append(entry)
        if rendered:
            action["parameters"] = rendered
        if item.get("bind") is not None:
            action["bind"] = _identifier(item["bind"], f"action '{name}' bind")
        actions.append(action)
    return actions


def _validate_events(raw: Any) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ManifestError("events must be an array")
    if len(raw) > MAX_EVENTS:
        raise ManifestError(f"events may hold at most {MAX_EVENTS} entries")
    events: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ManifestError(f"events[{index}] must be an object")
        name = _identifier(item.get("name"), f"events[{index}].name")
        if name in seen:
            raise ManifestError(f"Two events are both named '{name}'")
        seen.add(name)
        event: dict[str, Any] = {
            "name": name,
            "label": _text(item.get("label", name), f"event '{name}' label", limit=100),
        }
        if item.get("bind") is not None:
            bind = _text(item["bind"], f"event '{name}' bind", limit=64)
            if bind not in EVENT_BINDINGS:
                raise ManifestError(
                    f"event '{name}' bind must be one of: {', '.join(EVENT_BINDINGS)}"
                )
            event["bind"] = bind
        events.append(event)
    return events


def _validate_fetch(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ManifestError("a source device needs a fetch object")
    transport = _text(raw.get("transport", "http"), "fetch.transport", limit=16).lower()
    if transport not in TRANSPORTS:
        raise ManifestError(f"fetch.transport must be one of: {', '.join(TRANSPORTS)}")
    fetch: dict[str, Any] = {"transport": transport}

    if transport == "http":
        fetch["url"] = _text(raw.get("url"), "fetch.url", limit=2000)
        if not fetch["url"].startswith(("http://", "https://", "{{")):
            raise ManifestError("fetch.url must start with http:// or https://")
        method = _text(raw.get("method", "GET"), "fetch.method", limit=8).upper()
        if method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
            raise ManifestError("fetch.method must be GET, POST, PUT, PATCH or DELETE")
        fetch["method"] = method
        for key in ("headers", "query", "body"):
            if raw.get(key) is not None:
                if not isinstance(raw[key], (dict, str)):
                    raise ManifestError(f"fetch.{key} must be an object or a template string")
                fetch[key] = raw[key]
        if raw.get("auth") is not None:
            auth = raw["auth"]
            if not isinstance(auth, dict):
                raise ManifestError("fetch.auth must be an object")
            auth_type = _text(auth.get("type", "none"), "fetch.auth.type", limit=16).lower()
            if auth_type not in {"none", "bearer", "basic", "api_key"}:
                raise ManifestError("fetch.auth.type must be none, bearer, basic or api_key")
            validated_auth: dict[str, Any] = {"type": auth_type}
            if auth_type == "bearer":
                validated_auth["token"] = _text(auth.get("token"), "fetch.auth.token", limit=2000)
            elif auth_type == "basic":
                validated_auth["username"] = _text(auth.get("username"), "fetch.auth.username", limit=500)
                validated_auth["password"] = _text(auth.get("password", ""), "fetch.auth.password", required=False, limit=2000)
            elif auth_type == "api_key":
                validated_auth["header"] = _text(auth.get("header", "X-API-Key"), "fetch.auth.header", limit=200)
                validated_auth["value"] = _text(auth.get("value"), "fetch.auth.value", limit=2000)
            fetch["auth"] = validated_auth
        fetch["timeout_seconds"] = _number(raw.get("timeout_seconds", 5),
                                           "fetch.timeout_seconds", minimum=1, maximum=60)
    elif transport == "command":
        command = raw.get("command")
        if isinstance(command, str):
            command = [command]
        if not isinstance(command, list) or not command or len(command) > 32:
            raise ManifestError("fetch.command must be a non-empty array of arguments")
        fetch["command"] = [_text(item, "fetch.command entry", limit=500) for item in command]
        fetch["timeout_seconds"] = _number(raw.get("timeout_seconds", 10),
                                           "fetch.timeout_seconds", minimum=1, maximum=120)
        if raw.get("cwd") is not None:
            fetch["cwd"] = _text(raw["cwd"], "fetch.cwd", limit=500)
    elif transport == "file":
        fetch["path"] = _text(raw.get("path"), "fetch.path", limit=1000)
    elif transport == "script":
        # A script source generates its own data instead of fetching it: the
        # ports come from running Python, not from mapping a response. This is
        # how a manifest expresses something like the system clock.
        fetch["python"] = _text(raw.get("python"), "fetch.python", limit=MAX_SCRIPT_CHARS)
        fetch["timeout_seconds"] = _number(raw.get("timeout_seconds", 5),
                                           "fetch.timeout_seconds", minimum=1, maximum=60)
    else:
        fetch["value"] = raw.get("value")
    return fetch


def _validate_extract(raw: Any) -> dict[str, Any]:
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ManifestError("extract must be an object")
    extract: dict[str, Any] = {}
    if raw.get("path") is not None:
        extract["path"] = _text(raw["path"], "extract.path", required=False, limit=500)
    if raw.get("fields") is not None:
        fields = raw["fields"]
        if not isinstance(fields, list) or len(fields) > MAX_FIELDS:
            raise ManifestError(f"extract.fields must be an array of at most {MAX_FIELDS} mappings")
        extract["fields"] = fields
    if raw.get("js") is not None:
        extract["js"] = _text(raw["js"], "extract.js", required=False, limit=20_000)
    if raw.get("decode") is not None:
        decode = _text(raw["decode"], "extract.decode", limit=16).lower()
        if decode not in ("json", "text", "auto"):
            raise ManifestError("extract.decode must be json, text or auto")
        extract["decode"] = decode
    return extract


def _validate_custom_gpio(raw: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate a custom GPIO device: pins the user defines, not a gpiozero class.

    A manifest can either name a driver from the allowlist or declare its own
    pins. The custom form is what lets someone build a device that gpiozero has
    no class for — three pins, one PWM and two switches, with their own roles.
    Each pin is driven by a primitive rather than by a named class.
    """
    pins_raw = raw.get("pins")
    if not isinstance(pins_raw, list) or not pins_raw:
        raise ManifestError(
            "a custom gpio device needs a pins array: [{role, primitive}, ...]"
        )
    if len(pins_raw) > MAX_CUSTOM_PINS:
        raise ManifestError(f"a custom gpio device may declare at most {MAX_CUSTOM_PINS} pins")
    pins: list[dict[str, Any]] = []
    seen_roles: set[str] = set()
    for index, item in enumerate(pins_raw):
        if not isinstance(item, dict):
            raise ManifestError(f"gpio.pins[{index}] must be an object")
        role = _identifier(item.get("role"), f"gpio.pins[{index}].role")
        if role in seen_roles:
            raise ManifestError(f"Two gpio pins both use the role '{role}'")
        seen_roles.add(role)
        primitive = _text(item.get("primitive", "digital_output"),
                          f"gpio pin '{role}' primitive", limit=24).lower()
        if primitive not in PIN_PRIMITIVES:
            raise ManifestError(
                f"gpio pin '{role}' primitive must be one of: {', '.join(PIN_PRIMITIVES)}"
            )
        pin: dict[str, Any] = {"role": role, "primitive": primitive}
        if item.get("label") is not None:
            pin["label"] = _text(item["label"], f"gpio pin '{role}' label", limit=100)
        if item.get("active_high") is not None:
            pin["active_high"] = bool(item["active_high"])
        if item.get("initial") is not None:
            pin["initial"] = bool(item["initial"])
        if item.get("bounce_time") is not None:
            pin["bounce_time"] = _number(item["bounce_time"], f"gpio pin '{role}' bounce_time",
                                         minimum=0, maximum=10)
        if item.get("pull_up") is not None:
            pin["pull_up"] = bool(item["pull_up"])
        pins.append(pin)
    pin_spec: dict[str, Any] = {
        "count": len(pins),
        "roles": [pin["role"] for pin in pins],
    }
    fixed = raw.get("fixed_bcm")
    if fixed is not None:
        if (not isinstance(fixed, list) or len(fixed) != len(pins)
                or any(isinstance(p, bool) or not isinstance(p, int) or not 0 <= p <= 53 for p in fixed)
                or len(set(fixed)) != len(fixed)):
            raise ManifestError(f"gpio.fixed_bcm must list {len(pins)} distinct BCM pin(s)")
        pin_spec["fixed_bcm"] = fixed
    return pin_spec, {"custom": pins}


def _validate_gpio(raw: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    if not isinstance(raw, dict):
        raise ManifestError("a gpio device needs a gpio object with a driver")
    if raw.get("driver") is None and raw.get("pins") is not None:
        return _validate_custom_gpio(raw)
    drivers = _driver_table()
    driver_name = _text(raw.get("driver"), "gpio.driver", limit=64)
    if driver_name not in drivers:
        raise ManifestError(
            f"gpio.driver '{driver_name}' is not a supported class. "
            f"Choose one of: {', '.join(sorted(drivers))}"
        )
    spec = drivers[driver_name]
    pins = raw.get("pins", {}) or {}
    if not isinstance(pins, dict):
        raise ManifestError("gpio.pins must be an object")
    expected = len(spec["pin_params"])
    count = pins.get("count", expected)
    if isinstance(count, bool) or not isinstance(count, int) or count != expected:
        raise ManifestError(
            f"{driver_name} needs exactly {expected} pin(s)"
        )
    roles = pins.get("roles")
    if roles is None:
        roles = spec["pin_params"]
    if not isinstance(roles, list) or len(roles) != expected:
        raise ManifestError(f"gpio.pins.roles must list {expected} role name(s)")
    roles = [_text(role, "gpio.pins.roles entry", limit=32) for role in roles]
    pin_spec: dict[str, Any] = {"count": expected, "roles": roles}
    fixed = pins.get("fixed_bcm")
    if fixed is not None:
        if (not isinstance(fixed, list) or len(fixed) != expected
                or any(isinstance(pin, bool) or not isinstance(pin, int) or not 0 <= pin <= 53 for pin in fixed)
                or len(set(fixed)) != len(fixed)):
            raise ManifestError(f"gpio.pins.fixed_bcm must list {expected} distinct BCM pin(s)")
        pin_spec["fixed_bcm"] = fixed
    elif expected == 0:
        # A pinless driver is a host sensor, not a board device: it must not
        # claim a pin count, or the hardware page would ask for pins it has none of.
        pin_spec["count"] = 0
    driver: dict[str, Any] = {"driver": driver_name, "pin_params": spec["pin_params"]}
    for key in ("args", "options_args"):
        if raw.get(key) is not None:
            if not isinstance(raw[key], dict):
                raise ManifestError(f"gpio.{key} must be an object")
            driver[key] = raw[key]
    return pin_spec, driver


def _validate_device(raw: Any, index: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ManifestError(f"devices[{index}] must be an object")
    kind = _text(raw.get("kind"), f"devices[{index}].kind", limit=64).lower()
    if not KIND_PATTERN.match(kind):
        raise ManifestError(
            f"devices[{index}].kind '{kind}' must be lowercase letters, digits or "
            "underscores, starting with a letter"
        )
    device_type = _text(raw.get("type", "source"), f"device '{kind}' type", limit=16).lower()
    if device_type not in ("source", "gpio"):
        raise ManifestError(f"device '{kind}' type must be 'source' or 'gpio'")

    device: dict[str, Any] = {
        "kind": kind,
        "type": device_type,
        "name": _text(raw.get("name", kind), f"device '{kind}' name", limit=100),
        "description": _text(raw.get("description", ""), f"device '{kind}' description",
                             required=False, limit=1000),
        "icon": _text(raw.get("icon", ""), f"device '{kind}' icon", required=False, limit=8),
        "options": _validate_options(raw.get("options")),
        "outputs": _validate_ports(raw.get("outputs"), f"device '{kind}' outputs"),
        "actions": _validate_actions(raw.get("actions")),
        "events": _validate_events(raw.get("events")),
        "poll_interval_ms": int(_number(raw.get("poll_interval_ms", 2000),
                                        f"device '{kind}' poll_interval_ms",
                                        minimum=100, maximum=3_600_000)),
    }

    if device_type == "source":
        device["fetch"] = _validate_fetch(raw.get("fetch"))
        device["extract"] = _validate_extract(raw.get("extract"))
        if device["actions"]:
            raise ManifestError(f"source '{kind}' cannot declare actions")
        if not device["outputs"] and not device["extract"].get("fields") and not device["extract"].get("js"):
            # A script source can publish ports directly from its return value.
            if device["fetch"]["transport"] != "script":
                raise ManifestError(
                    f"source '{kind}' publishes nothing: declare outputs, extract.fields, or extract.js"
                )
    else:
        pin_spec, driver = _validate_gpio(raw.get("gpio"))
        device["pins"] = pin_spec
        device["driver"] = driver
        # Preserve the canonical ``gpio`` block when writing a validated manifest.
        if driver.get("custom"):
            device["gpio"] = {
                "pins": driver["custom"],
                **({"fixed_bcm": pin_spec["fixed_bcm"]} if pin_spec.get("fixed_bcm") else {}),
            }
        else:
            device["gpio"] = {
                "driver": driver["driver"],
                "pins": pin_spec,
                **({"args": driver["args"]} if driver.get("args") else {}),
                **({"options_args": driver["options_args"]} if driver.get("options_args") else {}),
            }
        direction = _text(raw.get("direction", "output"), f"device '{kind}' direction", limit=16).lower()
        if direction not in ("input", "output"):
            raise ManifestError(f"device '{kind}' direction must be 'input' or 'output'")
        device["direction"] = direction
        if not device["outputs"]:
            device["outputs"] = [{"name": "value", "label": "Value", "type": "json", "read": "value"}]
    return device


def public_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    """Strip compilation-only keys so a saved manifest stays a clean document.

    Validation adds ``pins`` and ``driver`` beside the canonical ``gpio`` block
    because the runtime needs them flattened. Those are internals; a manifest the
    user opens should contain only what they wrote.
    """
    cleaned = {key: value for key, value in manifest.items() if key != "devices"}
    devices = []
    for device in manifest["devices"]:
        entry = {key: value for key, value in device.items() if key not in ("pins", "driver")}
        devices.append(entry)
    cleaned["devices"] = devices
    return cleaned


def validate_manifest(raw: Any) -> dict[str, Any]:
    """Validate a whole manifest and return it in canonical form."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ManifestError(f"Manifest is not valid JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise ManifestError("Manifest must be a JSON object")

    version = raw.get("manifest_version", MANIFEST_VERSION)
    if version != MANIFEST_VERSION:
        raise ManifestError(f"manifest_version must be {MANIFEST_VERSION}")

    plugin_id = _text(raw.get("plugin_id"), "plugin_id", limit=64).lower()
    if not PLUGIN_ID_PATTERN.match(plugin_id):
        raise ManifestError(
            "plugin_id must be lowercase letters, digits, dots, dashes or underscores"
        )
    devices_raw = raw.get("devices")
    if not isinstance(devices_raw, list) or not devices_raw:
        raise ManifestError("devices must be a non-empty array")
    if len(devices_raw) > MAX_DEVICES:
        raise ManifestError(f"A manifest may declare at most {MAX_DEVICES} devices")

    devices = [_validate_device(item, index) for index, item in enumerate(devices_raw)]
    kinds = [device["kind"] for device in devices]
    if len(set(kinds)) != len(kinds):
        raise ManifestError("Two devices in this manifest share a kind")

    return {
        "manifest_version": MANIFEST_VERSION,
        "plugin_id": plugin_id,
        "name": _text(raw.get("name", plugin_id), "name", limit=100),
        "version": _text(raw.get("version", "1.0.0"), "version", limit=32),
        **({"author": author} if (author := _text(raw.get("author", ""), "author", required=False, limit=100)) else {}),
        **({"description": summary} if (summary := _text(raw.get("description", ""), "description", required=False, limit=2000)) else {}),
        "devices": devices,
    }


# --------------------------------------------------------------------------
# Templating
# --------------------------------------------------------------------------

def render_template(value: Any, options: dict[str, Any]) -> Any:
    """Substitute ``{{option}}`` in strings, recursing through lists and objects.

    Unknown names render as an empty string rather than raising: a half-filled
    form is normal mid-edit, and the transport reports the real problem.
    """
    if isinstance(value, str):
        return TEMPLATE.sub(lambda match: str(options.get(match.group(1), "")), value)
    if isinstance(value, list):
        return [render_template(item, options) for item in value]
    if isinstance(value, dict):
        return {key: render_template(item, options) for key, item in value.items()}
    return value


def _option_values(device: dict[str, Any], options: dict[str, Any]) -> dict[str, Any]:
    """Fill declared defaults so a template never renders an empty value."""
    values = dict(options or {})
    for option in device["options"]:
        if values.get(option["name"]) in (None, ""):
            values.setdefault(option["name"], option["default"])
    return values


# --------------------------------------------------------------------------
# Source runtime
# --------------------------------------------------------------------------

def _decode_payload(payload: Any, decode: str) -> Any:
    if decode == "text":
        return payload if isinstance(payload, str) else json.dumps(payload, default=str)
    if isinstance(payload, (bytes, bytearray)):
        payload = payload.decode("utf-8", errors="replace")
    if isinstance(payload, str):
        if decode == "json":
            try:
                return json.loads(payload)
            except json.JSONDecodeError as exc:
                raise ManifestError(f"Response is not valid JSON: {exc}") from exc
        stripped = payload.strip()
        if stripped[:1] in "[{":
            try:
                return json.loads(stripped)
            except json.JSONDecodeError:
                return payload
        return payload
    return payload


def _fetch_http(fetch: dict[str, Any], values: dict[str, Any]) -> Any:
    import httpx

    url = render_template(fetch["url"], values)
    method = fetch["method"]
    headers = render_template(fetch.get("headers") or {}, values)
    query = render_template(fetch.get("query") or {}, values)
    body = render_template(fetch.get("body"), values) if fetch.get("body") is not None else None
    if isinstance(headers, str):
        headers = _decode_payload(headers, "json")
    if isinstance(query, str):
        query = _decode_payload(query, "json")
    if isinstance(body, str):
        body = _decode_payload(body, "auto")
    if not isinstance(headers, dict):
        raise ManifestError("fetch.headers must resolve to an object")
    if not isinstance(query, dict):
        raise ManifestError("fetch.query must resolve to an object")
    headers = {str(key): str(value) for key, value in headers.items()}

    auth = fetch.get("auth") or {"type": "none"}
    auth_type = auth.get("type", "none")
    auth_tuple = None
    if auth_type == "bearer":
        token = render_template(str(auth.get("token", "")), values)
        if not token:
            raise ManifestError("A bearer token is required")
        headers["Authorization"] = f"Bearer {token}"
    elif auth_type == "basic":
        username = render_template(str(auth.get("username", "")), values)
        if not username:
            raise ManifestError("A basic authentication username is required")
        auth_tuple = (username, render_template(str(auth.get("password", "")), values))
    elif auth_type == "api_key":
        header = render_template(str(auth.get("header", "X-API-Key")), values) or "X-API-Key"
        value = render_template(str(auth.get("value", "")), values)
        if not value:
            raise ManifestError("An API key is required")
        headers[header] = value

    with httpx.Client(timeout=fetch["timeout_seconds"], follow_redirects=False) as client:
        with client.stream(method, url, headers=headers, params=query,
                           json=body if method != "GET" else None, auth=auth_tuple) as response:
            chunks, size = [], 0
            for chunk in response.iter_bytes():
                size += len(chunk)
                if size > 1_000_000:
                    raise ManifestError("Response is larger than the 1 MB limit")
                chunks.append(chunk)
            status, ok = response.status_code, response.is_success
    payload = b"".join(chunks)
    if not ok:
        raise ManifestError(f"HTTP {status}")
    return payload


def _fetch_command(fetch: dict[str, Any], values: dict[str, Any]) -> Any:
    command = [render_template(part, values) for part in fetch["command"]]
    cwd = render_template(fetch["cwd"], values) if fetch.get("cwd") else None
    completed = subprocess.run(
        command, cwd=cwd or None, capture_output=True, text=True,
        timeout=fetch["timeout_seconds"], check=False,
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()[:200]
        raise ManifestError(f"Command exited with {completed.returncode}: {detail}")
    return completed.stdout


def _fetch_file(fetch: dict[str, Any], values: dict[str, Any]) -> Any:
    path = Path(render_template(fetch["path"], values)).expanduser()
    if not path.is_file():
        raise ManifestError(f"File not found: {path}")
    if path.stat().st_size > 1_000_000:
        raise ManifestError("File is larger than the 1 MB limit")
    return path.read_text(encoding="utf-8", errors="replace")


def fetch_payload(device: dict[str, Any], options: dict[str, Any]) -> Any:
    """Run a device's fetch spec once and return the decoded payload."""
    fetch = device["fetch"]
    values = _option_values(device, options)
    transport = fetch["transport"]
    if transport == "http":
        raw = _fetch_http(fetch, values)
    elif transport == "command":
        raw = _fetch_command(fetch, values)
    elif transport == "file":
        raw = _fetch_file(fetch, values)
    elif transport == "script":
        raw = _fetch_script(fetch, values)
    else:
        raw = fetch.get("value")
    return _decode_payload(raw, (device.get("extract") or {}).get("decode", "auto"))


def _script_environment() -> dict[str, str]:
    """The environment a script runs in: the app's own import path, nothing else.

    A script is a Python module, so it must be able to import the same packages
    the app can — ``backend.plugins.base`` above all, because that is where
    ``DevicePlugin``, ``output`` and ``option`` live. The child process therefore
    inherits the parent's ``sys.path`` and the project root, but not the rest of
    the environment, which keeps a script away from unrelated secrets.
    """
    import os

    roots = []
    project_root = str(Path(__file__).resolve().parents[2])
    roots.append(project_root)
    for entry in sys.path:
        if entry and entry not in roots:
            roots.append(entry)
    return {
        "PYTHONPATH": os.pathsep.join(roots),
        "PATH": os.environ.get("PATH", ""),
        "HOME": os.environ.get("HOME", ""),
        "LANG": os.environ.get("LANG", "C.UTF-8"),
        "PYTHONIOENCODING": "utf-8",
    }


def _fetch_script(fetch: dict[str, Any], values: dict[str, Any]) -> Any:
    """Generate a payload by running the device's Python code.

    This is the manifest's answer to a Python source like the system clock: the
    ports come from running logic, not from mapping a response. The code is a
    normal module body, so it can import what it needs — ``datetime``,
    ``zoneinfo``, ``socket``, and ``backend.plugins.base`` — and it may be
    written exactly like a built-in plugin: export ``PLUGIN`` and let PinPilot
    call the device factory, or simply define ``pinpilot_state(options)``.

    It runs in a child process with a wall-clock limit, so an accidental
    ``while True`` fails fast instead of wedging the service.
    """
    code = fetch.get("python") or ""
    if not code.strip():
        raise ManifestError("This source has no Python code")
    if len(code) > MAX_SCRIPT_CHARS:
        raise ManifestError(f"The script is longer than {MAX_SCRIPT_CHARS} characters")
    timeout = fetch.get("timeout_seconds", 5)
    try:
        completed = subprocess.run(
            [sys.executable, "-c", _SCRIPT_RUNNER, code, json.dumps(values, default=str)],
            capture_output=True, text=True, timeout=timeout, check=False,
            cwd=str(Path(__file__).resolve().parents[2]),
            env=_script_environment(),
        )
    except subprocess.TimeoutExpired as exc:
        raise ManifestError(f"The script did not finish within {timeout:g}s and was stopped") from exc
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip().splitlines()
        message = detail[-1] if detail else "no output"
        raise ManifestError(f"The script failed: {message[:300]}")
    raw = (completed.stdout or "").strip()
    if not raw:
        raise ManifestError(
            "The script returned nothing: export PLUGIN, or define pinpilot_state(options)"
        )
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ManifestError("The script did not return JSON") from exc


# The child-process runner. It executes the user's module body and prints the
# ports as JSON. Two contracts are accepted, because both are things people
# actually write:
#
#   1. A full plugin module: export ``PLUGIN`` (a DevicePlugin) and PinPilot
#      calls the device's factory, exactly as it does for ``plugin_*.py``.
#   2. A bare source: define ``pinpilot_state(options)`` returning a dict.
#
# The first is what the built-in clock plugin looks like, so a script copied
# from one of those runs unmodified.
_SCRIPT_RUNNER = """
import json, sys

code, options_json = sys.argv[1], sys.argv[2]
options = json.loads(options_json)
namespace = {"__name__": "__pinpilot_script__"}


def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)


try:
    exec(compile(code, "<manifest script>", "exec"), namespace)
except Exception as exc:
    fail(f"{type(exc).__name__}: {exc}")


def from_plugin(plugin):
    devices = getattr(plugin, "devices", None) or ()
    if not devices:
        fail("PLUGIN declares no devices")
    device = devices[0]
    factory = getattr(device, "factory", None)
    if not callable(factory):
        fail("PLUGIN's device has no factory")
    try:
        instance = factory(pins=[], options=options, on_event=lambda name: (lambda *a: None))
    except Exception as exc:
        fail(f"{type(exc).__name__}: {exc}")
    return instance


state = None
plugin = namespace.get("PLUGIN")
if plugin is not None:
    instance = from_plugin(plugin)
    reader = getattr(instance, "pinpilot_state", None)
    if not callable(reader):
        fail("The plugin's device has no pinpilot_state()")
    try:
        state = reader()
    except Exception as exc:
        fail(f"{type(exc).__name__}: {exc}")
else:
    reader = namespace.get("pinpilot_state")
    if not callable(reader):
        fail("Export PLUGIN, or define pinpilot_state(options)")
    try:
        state = reader(options)
    except Exception as exc:
        fail(f"{type(exc).__name__}: {exc}")

if not isinstance(state, dict):
    fail("The source must return a dict of ports")

# A plugin's pinpilot_state may nest its ports under "ports" and carry status
# keys beside them; a bare function returns the ports directly. Normalise both
# so the caller always receives a flat port dict.
ports = state.get("ports") if isinstance(state.get("ports"), dict) else None
if ports is None:
    ports = {
        key: value for key, value in state.items()
        if key not in ("ok", "error", "status_code", "field_errors", "waiting_for_data", "available", "value")
    }

print(json.dumps(ports, default=str))
"""


def coerce_option_value(name: str, kind: str, value: Any) -> Any:
    """Convert one option value to the type its declaration promises.

    A form posts strings, a JSON manifest may carry numbers, and a plugin should
    not have to defend against either: it declared ``integer``, so it receives an
    int. Anything that cannot be converted raises with the field named, instead
    of failing later inside plugin code where the cause is invisible.
    """
    if value is None:
        return None
    if kind == "boolean":
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            lowered = value.strip().lower()
            if lowered in {"true", "1", "yes", "on"}:
                return True
            if lowered in {"false", "0", "no", "off", ""}:
                return False
            raise ManifestError(f"option '{name}' expects true or false, got '{value}'")
        return bool(value)
    if kind == "integer":
        if isinstance(value, bool):
            raise ManifestError(f"option '{name}' expects an integer, got a boolean")
        if isinstance(value, int):
            return value
        try:
            return int(float(str(value).strip()))
        except (TypeError, ValueError):
            raise ManifestError(f"option '{name}' expects an integer, got '{value}'") from None
    if kind == "number":
        if isinstance(value, bool):
            raise ManifestError(f"option '{name}' expects a number, got a boolean")
        if isinstance(value, (int, float)):
            return float(value)
        try:
            return float(str(value).strip())
        except (TypeError, ValueError):
            raise ManifestError(f"option '{name}' expects a number, got '{value}'") from None
    if kind == "json":
        if isinstance(value, (list, dict)):
            return value
        if isinstance(value, str):
            text = value.strip()
            if not text:
                return []
            try:
                return json.loads(text)
            except json.JSONDecodeError as exc:
                raise ManifestError(f"option '{name}' is not valid JSON: {exc.msg}") from None
        return value
    if kind in LIST_OPTION_TYPES:
        # A single value is a list of one, not an error: a text field that only
        # ever holds one entry is still a valid way to fill a list option.
        items = value if isinstance(value, list) else [value]
        if LIST_OPTION_TYPES[kind] is float:
            return [coerce_option_value(name, "number", item) for item in items]
        return [item if isinstance(item, str) else str(item) for item in items]
    if kind in CHOICE_OPTION_TYPES:
        return value if isinstance(value, str) else str(value)
    # text, secret, code
    return value if isinstance(value, str) else str(value)


def coerce_options(schema: Any, options: dict[str, Any] | None) -> dict[str, Any]:
    """Apply a device's declared option types to a raw options mapping.

    Keys the schema does not declare are passed through untouched: a plugin is
    allowed to read extra configuration, and the HTTP source stores its field
    mappings under ``fields`` without declaring them as options.
    """
    options = dict(options or {})
    if not schema:
        return options
    for field in schema:
        if not isinstance(field, dict):
            continue
        name = field.get("name")
        if not name or name not in options:
            continue
        options[name] = coerce_option_value(name, str(field.get("type", "text")), options[name])
    return options


def _coerce_ports(device: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    """Apply each declared port's type to a value the payload already carries.

    A script source returns its ports directly, so there is no mapping step to
    do the coercion. Without this, an ``integer`` port would publish a float and
    an automation binding it would see the wrong type.
    """
    ports: dict[str, Any] = {}
    declared = {port["name"]: port for port in device.get("outputs") or []}
    for name, value in payload.items():
        port = declared.get(name)
        if port is None:
            # When the device declares its ports, that list is the contract: a
            # script's scratch variables must not become ports an automation can
            # bind to. With no declared outputs, everything it returns is a port.
            if declared:
                continue
            ports[name] = value
            continue
        kind = port.get("type")
        try:
            if kind == "boolean" and value is not None:
                value = bool(value)
            elif kind == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = float(value)
            elif kind == "integer" and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = int(value)
            elif kind == "text" and value is not None:
                value = str(value)
        except (TypeError, ValueError):
            pass
        ports[name] = value
    return ports


def extract_ports(device: dict[str, Any], payload: Any) -> tuple[dict[str, Any], dict[str, str]]:
    """Turn a payload into named ports, reusing the response_map engine."""
    from backend.plugins.response_map import MappingError, build_ports

    extract = device.get("extract") or {}
    fields = extract.get("fields") or []
    if not fields and extract.get("path") is None and not extract.get("js"):
        # Nothing to map: the payload already is the port set. This is the normal
        # case for a script source, whose code returns the ports directly.
        if isinstance(payload, dict):
            return _coerce_ports(device, payload), {}
        primary = device["outputs"][0] if device["outputs"] else {"name": "value", "type": "json"}
        return _coerce_ports(device, {primary["name"]: payload}), {}
    if not fields and extract.get("path") is not None and not extract.get("js"):
        primary = device["outputs"][0] if device["outputs"] else {"name": "value", "type": "json"}
        fields = [{
            "name": primary["name"],
            "path": extract["path"],
            "type": primary.get("type", "json") if primary.get("type") in
                    ("boolean", "number", "integer", "text", "json", "array") else "json",
            "label": primary.get("label", primary["name"]),
            "unit": primary.get("unit", ""),
        }]
    options = {"fields": fields, "js_transform": extract.get("js") or ""}
    try:
        return build_ports(payload, options)
    except MappingError as exc:
        return {}, {"__extract__": str(exc)}


class ManifestSource:
    """A data source defined entirely by a manifest."""

    def __init__(self, device: dict[str, Any], options: dict[str, Any]):
        self.device = device
        self.options = options or {}
        self.state: dict[str, Any] = {"ok": False, "error": "Waiting for first request"}
        # The device's poll_interval_ms is the default cadence; a manifest that
        # declares an ``interval_seconds`` option lets each instance override it.
        self.interval = None
        if any(option["name"] == "interval_seconds" for option in device.get("options") or []):
            try:
                self.interval = float(self.options.get("interval_seconds") or 0) or None
            except (TypeError, ValueError):
                self.interval = None
        self.last_request = 0.0

    def pinpilot_state(self) -> dict[str, Any]:
        if self.interval:
            now = time.monotonic()
            if now - self.last_request < self.interval:
                return self.state
            self.last_request = now
        try:
            payload = fetch_payload(self.device, self.options)
            ports, errors = extract_ports(self.device, payload)
        except Exception as exc:  # noqa: BLE001 - surfaced to the UI as source status
            self.state = {"ok": False, "error": str(exc)[:300]}
            return self.state
        error = "; ".join(f"{name}: {message}" for name, message in errors.items())[:300] or None
        self.state = {
            "ok": not errors,
            "error": error,
            "ports": ports,
            "value": next(iter(ports.values())) if len(ports) == 1 else ports,
        }
        return self.state


# --------------------------------------------------------------------------
# GPIO runtime
# --------------------------------------------------------------------------

class ManifestGpio:
    """A gpiozero device defined by a manifest: pins, outputs, actions, events."""

    def __init__(self, device: dict[str, Any], pins: list[int], options: dict[str, Any],
                 on_event: Callable[[str], Any] | None = None):
        driver = device["driver"]
        table = _driver_table()
        spec = table[driver["driver"]]
        kwargs: dict[str, Any] = dict(driver.get("args") or {})
        for option_name, kwarg in (driver.get("options_args") or {}).items():
            if option_name in (options or {}):
                kwargs[kwarg] = options[option_name]
        positional: list[Any] = []
        for param, pin in zip(spec["pin_params"], pins):
            if param.startswith("*"):
                positional.extend(pins[len(positional):])
                break
            positional.append(pin)
        self.device = device
        self.object = spec["class"](*positional, **kwargs)
        self._bindings: list[tuple[Any, str]] = []
        if on_event:
            for event in device.get("events") or []:
                bind = event.get("bind")
                if bind and hasattr(self.object, bind):
                    setattr(self.object, bind, on_event(event["name"]))
                    self._bindings.append((self.object, bind))

    def pinpilot_state(self) -> dict[str, Any]:
        ports: dict[str, Any] = {}
        for port in self.device.get("outputs") or []:
            read = port.get("read") or "value"
            try:
                value = getattr(self.object, READ_SOURCES.get(read, read))
            except Exception:  # noqa: BLE001 - one unreadable port must not blank the rest
                value = None
            if isinstance(value, (bytes, bytearray)):
                value = value.decode("utf-8", errors="replace")
            if port.get("scale") is not None and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = value * port["scale"]
            if port.get("type") == "boolean" and value is not None:
                value = bool(value)
            elif port.get("type") == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = float(value)
            elif port.get("type") == "integer" and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = int(value)
            elif port.get("type") == "text" and value is not None:
                value = str(value)
            ports[port["name"]] = value
        state = dict(ports)
        state["value"] = ports.get("value", next(iter(ports.values())) if len(ports) == 1 else ports)
        return state

    def pinpilot_action(self, name: str, parameters: dict[str, Any] | None = None) -> None:
        parameters = parameters or {}
        action = next((item for item in self.device.get("actions") or [] if item["name"] == name), None)
        if not action:
            raise ValueError(f"Device does not implement action '{name}'")
        bind = action.get("bind")
        if bind and bind not in parameters:
            raise ValueError(f"Action '{name}' requires parameter '{bind}'")
        target = getattr(self.object, action["call"], None)
        if callable(target):
            target(parameters[bind]) if bind else target()
            return
        # gpiozero exposes many controls as attributes rather than methods
        # (``led.value = 0.5``), so a declared action may set one directly.
        if bind and hasattr(self.object, action["call"]):
            setattr(self.object, action["call"], parameters[bind])
            return
        raise ValueError(f"Driver has no method or attribute '{action['call']}'")

    def close(self) -> None:
        import warnings

        for obj, bind in self._bindings:
            try:
                # gpiozero warns when a callback is set to None; that is exactly
                # what teardown wants, so the warning is noise here.
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    setattr(obj, bind, None)
            except Exception:  # noqa: BLE001 - teardown must never raise
                pass
        close = getattr(self.object, "close", None)
        if callable(close):
            close()


class ManifestCustomGpio:
    """A GPIO device whose pins the manifest defines, with no gpiozero class behind it.

    Each declared pin gets its own primitive: a digital output, a PWM output, a
    digital input, or a button. That is enough to build a device gpiozero has no
    class for — a traffic light with a custom pin order, a relay plus a feedback
    switch — without writing a Python plugin.
    """

    def __init__(self, device: dict[str, Any], pins: list[int], options: dict[str, Any],
                 on_event: Callable[[str], Any] | None = None):
        import gpiozero

        self.device = device
        self.options = options or {}
        self.pins: dict[str, Any] = {}
        self._bindings: list[tuple[Any, str]] = []
        spec = device["driver"]["custom"]
        for entry, bcm in zip(spec, pins):
            primitive = entry["primitive"]
            if primitive == "digital_output":
                obj = gpiozero.DigitalOutputDevice(
                    bcm,
                    active_high=entry.get("active_high", True),
                    initial_value=entry.get("initial", False),
                )
            elif primitive == "pwm_output":
                obj = gpiozero.PWMLED(
                    bcm,
                    active_high=entry.get("active_high", True),
                    initial_value=float(entry.get("initial", 0.0) or 0.0),
                )
            elif primitive == "digital_input":
                # gpiozero's rule is strict: a floating pin must declare
                # ``active_state``, and a pulled pin must not. So a declared
                # pull-up or pull-down wins and polarity is dropped.
                if entry.get("pull_up") is not None:
                    obj = gpiozero.DigitalInputDevice(bcm, pull_up=bool(entry["pull_up"]))
                else:
                    obj = gpiozero.DigitalInputDevice(
                        bcm, pull_up=None, active_state=bool(entry.get("active_high", True))
                    )
            else:
                obj = gpiozero.Button(
                    bcm,
                    pull_up=entry.get("pull_up", True),
                    bounce_time=entry.get("bounce_time", 0.05),
                )
            self.pins[entry["role"]] = obj
        if on_event:
            for event in device.get("events") or []:
                role = event.get("pin") or event.get("bind")
                bind = event.get("bind") or "when_pressed"
                target = self.pins.get(role)
                if target is not None and hasattr(target, bind):
                    setattr(target, bind, on_event(event["name"]))
                    self._bindings.append((target, bind))

    def _pin_for(self, spec: dict[str, Any]) -> Any:
        """The pin object a port or action refers to.

        ``pin`` names the role. Falling back to ``read`` or ``bind`` was wrong:
        those name an attribute or a parameter, so a port that omitted ``pin``
        silently resolved to nothing. A device with a single declared pin is
        unambiguous, so that pin is the fallback.
        """
        role = spec.get("pin")
        if role is None and len(self.pins) == 1:
            return next(iter(self.pins.values()))
        return self.pins.get(role) if role else None

    def pinpilot_state(self) -> dict[str, Any]:
        ports: dict[str, Any] = {}
        for port in self.device.get("outputs") or []:
            target = self._pin_for(port)
            if target is None:
                value = None
            else:
                try:
                    value = target.value
                except Exception:  # noqa: BLE001 - one unreadable pin must not blank the rest
                    value = None
            if port.get("type") == "boolean" and value is not None:
                value = bool(value)
            elif port.get("type") == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = float(value)
            elif port.get("type") == "integer" and isinstance(value, (int, float)) and not isinstance(value, bool):
                value = int(value)
            elif port.get("type") == "text" and value is not None:
                value = str(value)
            ports[port["name"]] = value
        state = dict(ports)
        state["value"] = ports.get("value", next(iter(ports.values())) if len(ports) == 1 else ports)
        return state

    def pinpilot_action(self, name: str, parameters: dict[str, Any] | None = None) -> None:
        parameters = parameters or {}
        action = next((item for item in self.device.get("actions") or [] if item["name"] == name), None)
        if not action:
            raise ValueError(f"Device does not implement action '{name}'")
        target = self._pin_for(action)
        if target is None:
            raise ValueError(
                f"Action '{name}' targets pin '{action.get('pin')}', which this device does not declare"
            )
        bind = action.get("parameter")
        if bind:
            if bind not in parameters:
                raise ValueError(f"Action '{name}' requires parameter '{bind}'")
            setattr(target, "value", parameters[bind])
            return
        call = action.get("call") or "on"
        method = getattr(target, call, None)
        if callable(method):
            method()
            return
        raise ValueError(f"Pin '{role}' has no method '{call}'")

    def close(self) -> None:
        import warnings

        for obj, bind in self._bindings:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    setattr(obj, bind, None)
            except Exception:  # noqa: BLE001 - teardown must never raise
                pass
        for obj in self.pins.values():
            close = getattr(obj, "close", None)
            if callable(close):
                try:
                    close()
                except Exception:  # noqa: BLE001
                    pass


# --------------------------------------------------------------------------
# Compilation into the DevicePlugin contract
# --------------------------------------------------------------------------

def compile_manifest(manifest: dict[str, Any]) -> DevicePlugin:
    """Turn a validated manifest into the same objects a Python plugin exports."""
    devices: list[DeviceDefinition] = []
    for device in manifest["devices"]:
        if device["type"] == "source":
            spec = device

            def factory(*, pins, options, on_event, _spec=spec):
                return ManifestSource(_spec, options)

            definition = DeviceDefinition(
                kind=device["kind"], name=device["name"], direction=DeviceDirection.SOURCE,
                interface=DeviceInterface.VIRTUAL, pins=0, description=device["description"],
                options_schema=tuple(device["options"]),
                outputs=tuple(device["outputs"]),
                events=tuple(device["events"]),
                poll_interval_ms=device["poll_interval_ms"],
                icon=device.get("icon", ""),
                factory=factory,
            )
        else:
            spec = device
            custom = bool(device["driver"].get("custom"))

            def factory(*, pins, options, on_event, _spec=spec, _custom=custom):
                if _custom:
                    return ManifestCustomGpio(_spec, list(pins), options, on_event)
                return ManifestGpio(_spec, list(pins), options, on_event)

            definition = DeviceDefinition(
                kind=device["kind"], name=device["name"], direction=DeviceDirection(device["direction"]),
                interface=DeviceInterface.GPIO, pins=device["pins"]["count"],
                description=device["description"],
                pin_roles=tuple(device["pins"]["roles"]),
                options_schema=tuple(device["options"]),
                pin_constraints=({"fixed_bcm": device["pins"]["fixed_bcm"]}
                                 if device["pins"].get("fixed_bcm") else {}),
                outputs=tuple(device["outputs"]),
                events=tuple(device["events"]),
                actions=tuple(device["actions"]),
                poll_interval_ms=device["poll_interval_ms"],
                icon=device.get("icon", ""),
                factory=factory,
            )
        devices.append(definition)
    return DevicePlugin(
        plugin_id=manifest["plugin_id"], name=manifest["name"],
        version=manifest["version"], devices=tuple(devices),
    )
