"""Normalize configuration values for bundled plugin drivers."""

import json
from typing import Any

LIST_OPTION_TYPES = {"multiselect": str, "text_list": str, "number_list": float}


def coerce_option_value(name: str, kind: str, value: Any) -> Any:
    """Convert one option value to the type its declaration promises.

    Forms and saved configurations may represent numbers and booleans as strings.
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
            raise ValueError(f"option '{name}' expects true or false, got '{value}'")
        return bool(value)
    if kind == "integer":
        if isinstance(value, bool):
            raise ValueError(f"option '{name}' expects an integer, got a boolean")
        if isinstance(value, int):
            return value
        try:
            return int(float(str(value).strip()))
        except (TypeError, ValueError):
            raise ValueError(f"option '{name}' expects an integer, got '{value}'") from None
    if kind == "number":
        if isinstance(value, bool):
            raise ValueError(f"option '{name}' expects a number, got a boolean")
        if isinstance(value, (int, float)):
            return float(value)
        try:
            return float(str(value).strip())
        except (TypeError, ValueError):
            raise ValueError(f"option '{name}' expects a number, got '{value}'") from None
    if kind in {"array", "object"}:
        return value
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
                raise ValueError(f"option '{name}' is not valid JSON: {exc.msg}") from None
        return value
    if kind in LIST_OPTION_TYPES:
        # A single value is a list of one, not an error: a text field that only
        # ever holds one entry is still a valid way to fill a list option.
        items = value if isinstance(value, list) else [value]
        if LIST_OPTION_TYPES[kind] is float:
            return [coerce_option_value(name, "number", item) for item in items]
        return [item if isinstance(item, str) else str(item) for item in items]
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
