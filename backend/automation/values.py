"""Workflow bindings, serialization, and secret redaction."""

from __future__ import annotations

import json
from backend.plugins.core.contracts import credential_id
from backend.plugins.v2 import TYPES, field_value
from backend.automation.models import MAX_BYTES, SENSITIVE_KEYS


def dump(value):
    encoded = json.dumps(value, allow_nan=False, ensure_ascii=False)
    if len(encoded.encode()) > MAX_BYTES:
        raise ValueError("Workflow data exceeds 256 KB")
    return encoded


def redact(value):
    if isinstance(value, dict):
        return {key: "[redacted]" if key.lower().replace("-", "_") in SENSITIVE_KEYS else redact(item)
                for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def recorded(value):
    clean = redact(value)
    try:
        dump(clean)
    except ValueError:
        return {"notice": "Output exceeds the inspection limit"}
    return clean


def lookup(data, path):
    for part in path:
        if isinstance(data, list) and type(part) is int and 0 <= part < len(data):
            data = data[part]
        elif isinstance(data, dict) and isinstance(part, str) and part in data:
            data = data[part]
        else:
            raise ValueError(f"Output field is missing at '{part}'")
    return data


def coerce_binding(port, value, target_type, *, allow_null=False):
    if value is None and not allow_null:
        raise ValueError(f"Source value '{port}' is missing")
    if value is None:
        return None
    if target_type in {"text", "string"}:
        return json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value)
    if target_type in {"number", "integer"}:
        if isinstance(value, bool):
            raise ValueError(f"Source value '{port}' is not numeric")
        numeric_value = float(value)
        if target_type == "integer":
            if not numeric_value.is_integer():
                raise ValueError(f"Source value '{port}' is not an integer")
            return int(numeric_value)
        return numeric_value
    if target_type == "boolean" and not isinstance(value, bool):
        if isinstance(value, str) and value.lower() in {"true", "1", "yes", "on"}:
            return True
        if isinstance(value, str) and value.lower() in {"false", "0", "no", "off"}:
            return False
        raise ValueError(f"Source value '{port}' is not a boolean")
    return value


def resolve_action_input(field, entry, value):
    if reference(entry):
        value = coerce_binding(field["name"], value, field.get("type"),
                               allow_null=field.get("nullable", False) or field.get("type") == "json")
    if field.get("type") == "secret" and credential_id(value):
        return value
    if field.get("type") in TYPES:
        field_value(field, value)
    return value


def reference(value):
    return isinstance(value, dict) and set(value) == {"$ref"}


def is_manual_trigger(device_id, capability):
    return device_id is None and capability == "manual"


def map_values(value, resolve):
    if reference(value):
        ref = value["$ref"]
        if (not isinstance(ref, dict) or not isinstance(ref.get("step"), str)
                or not isinstance(ref.get("path"), list) or len(ref["path"]) > 64
                or any(type(part) not in (str, int) for part in ref["path"])):
            raise ValueError("Invalid step output binding")
        return resolve(ref["step"], ref["path"])
    if isinstance(value, dict):
        return {key: map_values(item, resolve) for key, item in value.items()}
    if isinstance(value, list):
        return [map_values(item, resolve) for item in value]
    return value
