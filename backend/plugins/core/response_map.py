"""Response mapping engine for data sources.

A source used to publish exactly one value: one ``json_path``, one ``transform``.
That meant a response with twenty useful fields needed twenty sources, each
re-firing the same HTTP call. This module lets one response publish many named
ports.

Three ways to get a value out of a response:

1. **Field mapping** - a path plus an optional reduce/map step::

       {"name": "temperature", "path": "data.readings[0].temp", "type": "number"}
       {"name": "series", "path": "data.readings[*].temp", "type": "array"}
       {"name": "hottest", "path": "data.readings[*].temp", "type": "number",
        "reduce": "max"}

2. **Custom JS** - ``function transform(response) { return {...} }`` run in a
   quickjs sandbox with a memory cap and a wall-clock interrupt. Whatever object
   it returns becomes the port set.

3. **Legacy** - a saved source with ``json_path``/``transform`` is read as a
   single implicit field named ``selected_value``, so nothing breaks on upgrade.

Everything here is pure: given the same payload and options it returns the same
ports. No I/O, no globals, no mutation of the input.
"""

from __future__ import annotations

import json
import re
from typing import Any

from backend.runtime.javascript import JS_MAX_RESULT_CHARS, JS_TIME_LIMIT_SECONDS, JavaScriptError, run_js_function
from backend.plugins.base import FieldSpec
from backend.plugins.data_sources.http_json.request import select_json_path, transform_value

SELECTED_VALUE = "selected_value"


FIELD_TYPES = ("json", "text", "number", "integer", "boolean", "array", "object")
REDUCERS = ("", "sum", "average", "min", "max", "count", "first", "last", "join")
PORT_NAME_PATTERN = r"^[A-Za-z_][A-Za-z0-9_]{0,79}$"


class MappingError(ValueError):
    """A field mapping could not be resolved against this response."""


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------


def _as_text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def normalise_field(raw: Any, index: int) -> dict[str, Any]:
    """Validate one field mapping and return it in canonical form."""
    if not isinstance(raw, dict):
        raise MappingError(f"Field {index + 1} must be an object")
    name = _as_text(raw.get("name"))
    if not name:
        raise MappingError(f"Field {index + 1} needs a name")
    if not _is_valid_port_name(name):
        raise MappingError(
            f"Field name '{name}' is not a valid port name. Use letters, digits "
            "and underscores, starting with a letter or underscore."
        )
    field_type = _as_text(raw.get("type")).lower() or "json"
    # Older HTTP response pickers saved these JSON tree labels as mapping types.
    field_type = {"string": "text", "null": "json"}.get(field_type, field_type)
    if field_type not in FIELD_TYPES:
        raise MappingError(
            f"Field '{name}' has unknown type '{field_type}'. "
            f"Expected one of: {', '.join(FIELD_TYPES)}."
        )
    reduce = _as_text(raw.get("reduce")).lower()
    if reduce not in REDUCERS:
        raise MappingError(
            f"Field '{name}' has unknown reduce '{reduce}'. "
            f"Expected one of: {', '.join(item for item in REDUCERS if item)}."
        )
    return {
        "name": name,
        "path": raw["path"] if isinstance(raw.get("path"), str) and raw["path"].startswith("/") else _as_text(raw.get("path")),
        "type": field_type,
        "reduce": reduce,
        "map": _as_text(raw.get("map")),
        "label": _as_text(raw.get("label")) or name,
        "unit": _as_text(raw.get("unit")),
        "default": raw.get("default"),
    }


def _is_valid_port_name(name: str) -> bool:
    import re

    return bool(re.match(PORT_NAME_PATTERN, name))


def normalise_fields(raw: Any) -> list[dict[str, Any]]:
    """Validate a whole field list, rejecting duplicate names."""
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise MappingError("fields must be a list of field mappings")
    fields: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(raw):
        field = normalise_field(item, index)
        if field["name"] in seen:
            raise MappingError(f"Two fields are both named '{field['name']}'")
        seen.add(field["name"])
        fields.append(field)
    return fields


# --------------------------------------------------------------------------
# Resolution
# --------------------------------------------------------------------------


def _reduce_values(values: list[Any], reduce: str, name: str) -> Any:
    """Collapse a fanned-out array into one value."""
    if reduce == "count":
        return len(values)
    if reduce == "first":
        return values[0] if values else None
    if reduce == "last":
        return values[-1] if values else None
    if reduce == "join":
        return ", ".join("" if item is None else str(item) for item in values)
    if reduce in {"sum", "average", "min", "max"}:
        numbers = [_to_number(item, name) for item in values]
        if not numbers:
            return None
        if reduce == "sum":
            return sum(numbers)
        if reduce == "average":
            return sum(numbers) / len(numbers)
        if reduce == "min":
            return min(numbers)
        return max(numbers)
    return values


def _to_number(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise MappingError(f"Field '{name}' got a true/false value where a number was expected")
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise MappingError(f"Field '{name}' got '{value}', which is not a number") from exc


def _coerce(value: Any, field_type: str, name: str) -> Any:
    """Convert a resolved value to the declared port type."""
    if value is None:
        return None
    if field_type == "json":
        return value
    if field_type == "object":
        if isinstance(value, dict):
            return value
        raise MappingError(f"Field '{name}' requires an object")
    if field_type == "array":
        if isinstance(value, list):
            return value
        raise MappingError(
            f"Field '{name}' is declared as an array but resolved to a single "
            f"{_type_name(value)}. Remove the reduce step or change the type."
        )
    if isinstance(value, list):
        raise MappingError(
            f"Field '{name}' resolved to {len(value)} values. Add a reduce step "
            "(sum, max, first, join, ...) or declare the field as an array."
        )
    if field_type == "text":
        if isinstance(value, (dict, list)):
            return json.dumps(value, ensure_ascii=False)
        return str(value)
    if field_type == "number":
        return _to_number(value, name)
    if field_type == "integer":
        number = _to_number(value, name)
        if not float(number).is_integer():
            raise MappingError(f"Field '{name}' got {number}, which is not a whole number")
        return int(number)
    if field_type == "boolean":
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        text = str(value).strip().lower()
        if text in {"true", "1", "yes", "on"}:
            return True
        if text in {"false", "0", "no", "off", ""}:
            return False
        raise MappingError(f"Field '{name}' got '{value}', which is not a boolean")
    return value


def _type_name(value: Any) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "text"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "null"


def resolve_field(data: Any, field: dict[str, Any]) -> Any:
    """Resolve one field mapping against a decoded response body."""
    name = field["name"]
    path = field.get("path") or ""
    try:
        value = select_json_path(data, path)
    except ValueError as exc:
        raise MappingError(f"Field '{name}': {exc}") from exc

    # An explicit per-element path turns a fanned-out array into a series of
    # whatever that sub-path points at: readings[*] + map "temp" -> [21, 22, ...]
    map_path = field.get("map") or ""
    if map_path:
        if not isinstance(value, list):
            raise MappingError(
                f"Field '{name}' uses a per-item path but resolved to a single "
                f"{_type_name(value)} instead of an array"
            )
        mapped: list[Any] = []
        for item in value:
            try:
                mapped.append(select_json_path(item, map_path))
            except ValueError:
                continue
        value = mapped

    reduce = field.get("reduce") or ""
    if reduce:
        if not isinstance(value, list):
            raise MappingError(
                f"Field '{name}' uses reduce '{reduce}' but resolved to a single "
                f"{_type_name(value)} instead of an array"
            )
        value = _reduce_values(value, reduce, name)

    return _coerce(value, field["type"], name)


def resolve_fields(data: Any, fields: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, str]]:
    """Resolve every field. Returns (ports, per-field errors).

    One broken field must not blank the whole source, so errors are collected
    per field and the good ports still publish.
    """
    ports: dict[str, Any] = {}
    errors: dict[str, str] = {}
    for field in fields:
        try:
            ports[field["name"]] = resolve_field(data, field)
        except MappingError as exc:
            errors[field["name"]] = str(exc)
            ports[field["name"]] = None
    return ports, errors


# --------------------------------------------------------------------------
# Custom JavaScript
# --------------------------------------------------------------------------


def run_js_transform(source: str, data: Any, timeout_seconds: float = JS_TIME_LIMIT_SECONDS) -> dict[str, Any]:
    """Run the transform and expose its JSON result as named ports."""
    try:
        raw = run_js_function(source, data, "transform", timeout_seconds)
    except JavaScriptError as exc:
        raise MappingError(str(exc)) from exc

    if not isinstance(raw, str):
        raw = str(raw)
    if len(raw) > JS_MAX_RESULT_CHARS:
        raise MappingError("Transform returned more data than a source port can hold")
    try:
        result = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise MappingError("Transform returned a value that is not JSON") from exc

    if not isinstance(result, dict):
        # A bare array or scalar is still useful; publish it under a stable name
        # rather than rejecting work the user clearly meant to do.
        return {"value": result}
    return result


# --------------------------------------------------------------------------
# Source-level entry point
# --------------------------------------------------------------------------


def legacy_fields(options: dict[str, Any]) -> list[dict[str, Any]]:
    """Read a pre-upgrade source's single json_path/transform as one field."""
    path = _as_text(options.get("json_path"))
    transform = _as_text(options.get("transform")) or "raw"
    if not path and transform in {"", "raw"}:
        return []
    field_type = {
        "number": "number",
        "integer": "integer",
        "boolean": "boolean",
        "text": "text",
        "count": "integer",
        "sum": "number",
        "average": "number",
        "min": "number",
        "max": "number",
        "join": "text",
    }.get(transform, "json")
    reduce = {
        "count": "count",
        "sum": "sum",
        "average": "average",
        "min": "min",
        "max": "max",
        "first": "first",
        "last": "last",
        "join": "join",
    }.get(transform, "")
    return [{
        "name": SELECTED_VALUE,
        "path": path,
        "type": field_type,
        "reduce": reduce,
        "map": "",
        "label": "Selected / transformed value",
        "unit": "",
        "default": None,
    }]


def fields_from_options(options: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the field mappings a source is configured with.

    New sources carry ``fields``. Sources saved before this existed carry
    ``json_path``/``transform``, which is read as one implicit field so their
    automations keep working after the upgrade.
    """
    raw = options.get("fields")
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.strip() else []
        except json.JSONDecodeError as exc:
            raise MappingError("fields must contain valid JSON") from exc
    if raw:
        return normalise_fields(raw)
    return legacy_fields(options)


def build_ports(data: Any, options: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Produce the port set a source publishes for this response.

    Custom JavaScript wins when present: it is the escape hatch for reshaping a
    response that field mappings cannot express. Field mappings are still
    resolved alongside it so a half-written transform does not silently drop
    ports the user already mapped.
    """
    ports: dict[str, Any] = {}
    errors: dict[str, str] = {}

    # A malformed saved mapping (an unknown ``type``, a field with no path) must
    # surface as a field error, not raise out of the poll loop and take the whole
    # source offline.
    try:
        fields = fields_from_options(options)
    except MappingError as exc:
        fields = []
        errors["__fields__"] = str(exc)

    if fields:
        mapped, field_errors = resolve_fields(data, fields)
        ports.update(mapped)
        errors.update(field_errors)
    code = _as_text(options.get("js_transform"))
    if code:
        try:
            transformed = run_js_transform(code, data)
            names = options.get("js_output_names") or {}
            if not isinstance(names, dict):
                raise MappingError("JavaScript output names must be an object.")
            renamed = {}
            for key, value in transformed.items():
                alias = names.get(key, "")
                if not isinstance(alias, str):
                    raise MappingError(f"Output name for '{key}' must be text.")
                name = alias.strip() or key
                if name in renamed:
                    raise MappingError(f"More than one JavaScript output is named '{name}'.")
                renamed[name] = value
            ports.update(renamed)
        except MappingError as exc:
            errors["__transform__"] = str(exc)

    return ports, errors


def port_definitions(fields: list[dict[str, Any]]) -> list[FieldSpec]:
    """Turn field mappings into the typed port descriptors automations bind to."""
    definitions: list[FieldSpec] = []
    for field in fields:
        port: FieldSpec = {
            "name": field["name"],
            "label": field.get("label") or field["name"],
            "type": field["type"],
        }
        if field.get("unit"):
            port["unit"] = field["unit"]
        definitions.append(port)
    return definitions
