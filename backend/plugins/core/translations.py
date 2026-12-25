"""Package locale files shared by generated controls and custom panels."""

import json


TEXT_FIELDS = {"label", "off_label", "description", "help", "title", "confirm", "entry_label", "hint", "placeholder",
               "message", "waiting", "error"}
SCHEMA_FIELDS = {"options", "options_schema", "outputs", "actions", "events", "parameters", "result", "payload",
                 "fields", "items", "pin_ui", "controls", "status", "setup_help", "links", "terminals",
                 "hardware_interface", "pins", "endpoints"}


def load_translations(root):
    messages = {}
    for path in sorted((root / "locales").glob("*.json")):
        strings = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(strings, dict) or any(
            not key.strip() or not isinstance(text, str) or not text.strip() for key, text in strings.items()
        ):
            raise ValueError(f"{path.name}: translations must map keys to non-empty text")
        messages[path.stem] = strings
    english = messages.get("en", {})
    if any(strings.keys() - english.keys() for strings in messages.values()):
        raise ValueError("Plugin translations require an English fallback for every key")
    return messages


def resolve_text(value, translations):
    return translations.get(value, value) if isinstance(value, str) else value


def english_text(value):
    return value.get("en", "") if isinstance(value, dict) else value


def resolve_metadata(value, translations):
    """Resolve display fields only; defaults, choice values, and identifiers are opaque."""
    if isinstance(value, list):
        return [resolve_metadata(item, translations) for item in value]
    if not isinstance(value, dict):
        return value
    result = dict(value)
    for key, item in value.items():
        if key in TEXT_FIELDS:
            result[key] = resolve_text(item, translations)
        elif key in {"labels", "warnings"}:
            if isinstance(item, list):
                result[key] = [resolve_text(text, translations) for text in item]
            elif isinstance(item, dict):
                result[key] = {name: resolve_text(text, translations) for name, text in item.items()}
        elif key in SCHEMA_FIELDS:
            result[key] = resolve_metadata(item, translations)
    return result
