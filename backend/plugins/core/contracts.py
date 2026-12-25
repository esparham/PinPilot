"""Typed manifest validation, option handling, and redaction."""

from __future__ import annotations
from collections.abc import Sequence
import math
from pathlib import PurePosixPath
import re
from urllib.parse import urlsplit
from backend.plugins.hardware_interfaces.pico_interface import PICO_KINDS
from backend.plugins.base import FieldSpec, FieldType, FieldValueSpec
from backend.plugins.core.translations import english_text

ID = re.compile(r"[a-z][a-z0-9_.-]{0,79}\Z")


FIELD = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]{0,79}\Z")


TYPES = {
    FieldType.BOOLEAN, FieldType.INTEGER, FieldType.NUMBER, FieldType.TEXT,
    FieldType.STRING, FieldType.ARRAY, FieldType.OBJECT, FieldType.JSON, FieldType.SECRET,
}


def visible(field: FieldValueSpec, values):
    condition = field.get("show_if")
    return condition is None or values.get(condition["field"]) == condition["equals"]


def fields(spec: Sequence[FieldSpec], values, *, partial=False):
    if not isinstance(values, dict):
        raise ValueError("Expected a JSON object")
    declared = {field["name"]: field for field in spec}
    if values.keys() - declared.keys():
        raise ValueError("Unexpected field: " + ", ".join(sorted(values.keys() - declared.keys())))
    candidate = {**{name: f["default"] for name, f in declared.items() if "default" in f}, **values}
    result = {}
    for name, field in declared.items():
        if not visible(field, candidate):
            continue
        if name not in candidate:
            if not partial and field.get("required", False):
                raise ValueError(f"{english_text(field.get('label', name))} is required")
            continue
        if field.get("required") and field["type"] in {"text", "string", "secret"} and candidate[name] == "":
            raise ValueError(f"{english_text(field.get('label', name))} is required")
        result[name] = field_value(field, candidate[name])
    return result


def credential_id(value):
    if isinstance(value, dict) and value.keys() == {"credential_id"}:
        ident = value["credential_id"]
        if isinstance(ident, str) and 0 < len(ident) <= 200:
            return ident
    return None


def resolve_credentials(schema, values):
    """Resolve references only in declared secret fields at the plugin boundary."""
    from backend.security.credentials import resolve_credential

    def resolve(field, value):
        if field["type"] == "secret" and (ident := credential_id(value)):
            return resolve_credential(ident)
        if isinstance(value, dict) and "fields" in field:
            return resolve_credentials(field["fields"], value)
        if isinstance(value, list) and "items" in field:
            return [resolve(field["items"], item) for item in value]
        return value

    if not isinstance(values, dict):
        return values
    return {**values, **{field["name"]: resolve(field, values[field["name"]])
                         for field in schema if field["name"] in values}}


def action_inputs(spec, inputs):
    schema = [{**field, "required": field.get("required", "default" not in field)}
              for field in spec.get("parameters", [])]
    return fields(schema, resolve_credentials(schema, inputs))


def field_value(field: FieldValueSpec, value):
    if value is None and field.get("nullable"):
        return value
    kind = field["type"]
    valid = {
        "boolean": lambda: type(value) is bool,
        "integer": lambda: type(value) is int,
        "number": lambda: type(value) in (int, float) and math.isfinite(value),
        "text": lambda: isinstance(value, str),
        "string": lambda: isinstance(value, str),
        "secret": lambda: isinstance(value, str),
        "array": lambda: isinstance(value, list),
        "object": lambda: isinstance(value, dict),
        "json": lambda: True,
    }
    if not valid[kind]():
        raise ValueError(f"{english_text(field.get('label', field.get('name', 'Value')))} must be {kind}")
    if kind in {"number", "integer"} and not field.get("min", -math.inf) <= value <= field.get("max", math.inf):
        raise ValueError(f"{field.get('name')} is outside its allowed range")
    if field.get("options") and value not in [item["value"] for item in field["options"]]:
        raise ValueError(f"{field.get('name')} is outside its allowed choices")
    if kind == "object" and "fields" in field:
        return fields(field["fields"], value)
    if kind == "array" and "items" in field:
        return [field_value(field["items"], item) for item in value]
    return value


def public_options(schema, values, *, keep_references=False):
    result = dict(values)
    for field in schema:
        name = field["name"]
        if name in result:
            if field["type"] == "secret" and not (keep_references and credential_id(result[name])):
                del result[name]
            else:
                result[name] = _public_value(field, result[name], keep_references=keep_references)
    return result


def _public_value(field, value, *, keep_references):
    if field["type"] == "secret":
        return value if keep_references and credential_id(value) else None
    if isinstance(value, dict) and "fields" in field:
        return public_options(field["fields"], value, keep_references=keep_references)
    if isinstance(value, list) and "items" in field:
        return [_public_value(field["items"], item, keep_references=keep_references) for item in value]
    return value


def merge_options(schema, saved, draft):
    result = dict(draft)
    for field in schema:
        name = field["name"]
        if name not in saved:
            continue
        if field["type"] == "secret" and name not in result:
            result[name] = saved[name]
        elif "fields" in field and isinstance(saved[name], dict) and isinstance(result.get(name), dict):
            result[name] = merge_options(field["fields"], saved[name], result[name])
    return result


def configuration_options(kind, options):
    if kind in PICO_KINDS and isinstance(options, dict) and isinstance(options.get("monitor_analog"), str):
        pin = options["monitor_analog"]
        return {**options, "monitor_analog": [] if pin == "none" else [pin]}
    retired = {"script_source": "input", "http_json_source": "interval_seconds", "file_reader_v2": "poll_interval_ms"}
    name = retired.get(kind)
    if name and isinstance(options, dict) and name in options:
        return {key: value for key, value in options.items() if key != name}
    return options


def _named(items, location, schemas=()):
    if not isinstance(items, list):
        raise ValueError(f"{location}: expected a list of declarations")
    seen = set()
    for entry in items:
        name = entry["name"]
        if not isinstance(name, str) or not FIELD.fullmatch(name):
            raise ValueError(f"{location}: invalid declaration name {name!r}. Use 1–80 letters, digits or underscores, starting with a letter or underscore.")
        if name in seen:
            raise ValueError(f"{location}: duplicate declaration {name!r}")
        seen.add(name)
        for key in schemas:
            _field_specs(entry.get(key, []), f"{location}.{name}.{key}")
    return items


def _field_specs(items, location):
    for field in _named(items, location):
        _field_spec(field, f"{location}.{field['name']}")
    return items


def _field_spec(field, location):
    if field["type"] not in TYPES:
        raise ValueError(f"Unknown field type: {field['type']}")
    if "fields" in field:
        _field_specs(field["fields"], f"{location}.fields")
    if "items" in field:
        _field_spec(field["items"], f"{location}.items")
    if "default" in field:
        if field["type"] == "secret":
            raise ValueError("Secret fields cannot declare defaults")
        field_value(field, field["default"])


def _status_output(spec, outputs, location, *, plural=False):
    if not isinstance(spec, dict) or spec.keys() - {"output", "labels", "format"}:
        raise ValueError(f"{location}: expected an output name or an output declaration")
    output = next((field for field in outputs if field["name"] == spec.get("output")), None)
    if output is None or output["type"] == "secret" or output.get("hidden") or output.get("workflow_only"):
        raise ValueError(f"{location}: output must name a visible output")
    labels = spec.get("labels", {})
    if (not isinstance(labels, dict) or labels.keys() - {"true", "false"}
            or any(not _localized_text(value) for value in labels.values())):
        raise ValueError(f"{location}: labels must map true and false to non-empty localized text")
    if "labels" in spec and output["type"] != "boolean":
        raise ValueError(f"{location}: labels require a boolean output")
    format_name = spec.get("format", "text")
    if format_name not in ("percent", "rgb", "text", "count") or (format_name == "count" and not plural):
        raise ValueError(f"{location}: invalid format")
    if format_name in ("percent", "count") and output["type"] not in ("number", "integer"):
        raise ValueError(f"{location}: percent and count require a numeric output")
    if format_name == "rgb" and output["type"] != "array":
        raise ValueError(f"{location}: rgb requires an array output")
    return output["name"]


def _status_spec(status, outputs, location):
    if not isinstance(status, dict):
        raise ValueError(f"{location}: invalid status declaration")
    text_keys = {"message", "waiting", "error"}
    texts = [status[key] for key in status.keys() & text_keys]
    if any(not _localized_text(text) for text in texts):
        raise ValueError(f"{location}: status text must be non-empty localized text")
    if "outputs" in status:
        entries = status["outputs"]
        if status.keys() - text_keys - {"outputs"} or not isinstance(entries, list) or not entries:
            raise ValueError(f"{location}: outputs must be a non-empty list and replace the single-output fields")
        names = [
            _status_output({"output": entry} if isinstance(entry, str) else entry, outputs, f"{location}.outputs[{index}]")
            for index, entry in enumerate(entries)
        ]
        if len(set(names)) != len(names):
            raise ValueError(f"{location}: outputs must be unique")
    else:
        _status_output({key: value for key, value in status.items() if key not in text_keys}, outputs, location, plural=True)
    return status


def _control_specs(controls, actions, outputs, location):
    if not isinstance(controls, list):
        raise ValueError(f"{location}: expected a list of controls")
    for control in controls:
        if not isinstance(control, dict):
            raise ValueError(f"{location}: expected a control object")
        kind = control.get("type", "action")
        if kind not in ("action", "toggle", "hold", "range", "color"):
            raise ValueError(f"{location}: unknown control type")
        action = next((item for item in actions if item["name"] == control.get("action")), None)
        if action is None:
            raise ValueError(f"{location}: control must reference a declared action")
        if kind in ("toggle", "range", "color"):
            output = next((item for item in outputs if item["name"] == control.get("output")), None)
            if output is None or output["type"] == "secret" or output.get("hidden") or output.get("workflow_only"):
                raise ValueError(f"{location}: control must reference a visible output")
        if any(not _localized_text(control[key]) for key in ("label", "off_label") if key in control):
            raise ValueError(f"{location}: control labels must be non-empty localized text")
        if kind == "action":
            continue
        parameter = control.get("parameter")
        if kind == "toggle" and parameter is None:
            off = next((item for item in actions if item["name"] == control.get("off_action")), None)
            if off is None:
                raise ValueError(f"{location}: toggle needs a boolean parameter or an off action")
            action_inputs(off, {})
        else:
            expected = {"toggle": ("boolean",), "hold": ("boolean",),
                        "range": ("number", "integer"), "color": ("text", "string")}[kind]
            field = next((item for item in action.get("parameters", []) if item["name"] == parameter), None)
            if field is None or field["type"] not in expected:
                raise ValueError(f"{location}: control parameter must have type {' or '.join(expected)}")
        if any(field.get("required", "default" not in field) for field in action.get("parameters", [])
               if field["name"] != parameter):
            raise ValueError(f"{location}: quick control cannot supply extra required parameters")
    return tuple(controls)


def _pin_ui(spec, count, location):
    if not isinstance(spec, dict):
        raise ValueError(f"{location}: expected an object")
    labels = spec.get("labels", [])
    if not isinstance(labels, list) or len(labels) > count or any(not _localized_text(label) for label in labels):
        raise ValueError(f"{location}: expected a label list in pin order")
    if "hint" in spec and not _localized_text(spec["hint"]):
        raise ValueError(f"{location}: hint must be text")
    warnings = spec.get("warnings", {})
    if not isinstance(warnings, dict) or any(not pin.isdecimal() or not _localized_text(label)
                                            for pin, label in warnings.items()):
        raise ValueError(f"{location}: warnings must map BCM pin numbers to text")
    return spec


def _path(root, name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or not path.parts:
        raise ValueError(f"Invalid package path: {name}")
    return root.joinpath(*path.parts)


def _https_url(value):
    if not isinstance(value, str) or any(character.isspace() or character == "\\" for character in value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme == "https" and bool(url.hostname) and url.username is None
    except ValueError:
        return False


def _localized_text(value):
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, dict) and "en" in value and all(
        isinstance(text, str) and text.strip() for text in value.values()
    )


def attribution(metadata, *, strict=False):
    result = {}
    for key in ("author", "author_url", "repository_url"):
        if key not in metadata or metadata[key] == "":
            continue
        value = metadata[key]
        valid = isinstance(value, str) and 0 < len(value.strip()) <= (120 if key == "author" else 2048)
        if valid and key.endswith("_url"):
            valid = _https_url(value)
        if valid:
            result[key] = value.strip()
        elif strict:
            raise ValueError(f"{key} must be " + ("an HTTPS URL" if key.endswith("_url") else "a name up to 120 characters"))
    return result


def redact(schema, options, value):
    """Remove configured secret values from diagnostic and preview data."""
    secrets = set()

    def collect(field, item):
        if field["type"] == "secret" and isinstance(item, str) and item:
            secrets.add(item)
        elif isinstance(item, dict):
            for child in field.get("fields", []):
                if child["name"] in item:
                    collect(child, item[child["name"]])
        elif isinstance(item, list) and "items" in field:
            for child in item:
                collect(field["items"], child)

    for field in schema:
        if field["name"] in options:
            collect(field, options[field["name"]])

    def clean(item):
        if isinstance(item, str):
            for secret in sorted(secrets, key=len, reverse=True):
                item = item.replace(secret, "[redacted]")
        elif isinstance(item, dict):
            return {clean(key): clean(value) for key, value in item.items()}
        elif isinstance(item, list):
            return [clean(child) for child in item]
        return item

    return clean(value)
