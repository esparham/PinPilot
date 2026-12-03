"""Device plugin discovery, catalog, and local plugin lifecycle."""
from __future__ import annotations

import importlib
import importlib.util
import json
import logging
import os
import re
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

from backend.db import get_db_path
from .base import VALUE_CHANGED, DeviceDefinition, DeviceDirection, DevicePlugin
if not os.environ.get("PINPILOT_PLUGIN_WORKER"):
    from .manifest import MAX_MANIFEST_BYTES, public_manifest

logger = logging.getLogger(__name__)
BUILTIN_DIR = Path(__file__).resolve().parent
# Each built-in has a folder under its category.
BUILTIN_GROUPS = ("data_sources", "hardware")
DEVICE_PLUGINS: tuple[DevicePlugin, ...] = ()
DEVICE_DEFINITIONS: dict[str, DeviceDefinition] = {}
PLUGIN_FILES: dict[str, dict[str, Any]] = {}
PLUGIN_ERRORS: list[dict[str, str]] = []


def builtin_directories() -> list[Path]:
    """The directories that hold built-in plugin modules."""
    return [BUILTIN_DIR / group for group in BUILTIN_GROUPS]


def _is_builtin(path: Path) -> bool:
    """True for an entry in a plugin folder directly under a built-in group."""
    resolved = path.resolve()
    return resolved.parent.parent in builtin_directories()


def _builtin_module_name(path: Path) -> str:
    """The importable name for a built-in, derived from its subpackage."""
    module_parts = path.relative_to(BUILTIN_DIR).with_suffix("").parts
    return ".".join(("backend", "plugins", *module_parts))


def plugin_directory() -> Path:
    """Root of the user plugin area.

    Built-ins live in the source tree; anything a user installs lives here, under
    the database directory by default. The root keeps the metadata overrides and
    holds one subdirectory per plugin kind.
    """
    return Path(os.getenv("PINPILOT_PLUGIN_DIR", str(get_db_path().parent / "plugins"))).expanduser()


#: User plugins are separated by what they provide, mirroring the built-ins.
USER_PLUGIN_GROUPS = ("data_sources", "hardware")


def user_plugin_directory(group: str) -> Path:
    """The directory a user plugin of this kind belongs in."""
    if group not in USER_PLUGIN_GROUPS:
        raise ValueError(f"Unknown plugin group: {group}")
    return plugin_directory() / group


def user_plugin_directories() -> list[Path]:
    return [plugin_directory() / group for group in USER_PLUGIN_GROUPS]


def _metadata_overrides_path() -> Path:
    return plugin_directory() / "metadata_overrides.json"


def _read_metadata_overrides() -> dict[str, Any]:
    path = _metadata_overrides_path()
    if not path.exists():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        logger.exception("Could not read plugin metadata overrides at %s", path)
        return {}


def _write_metadata_overrides(overrides: dict[str, Any]) -> None:
    path = _metadata_overrides_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(overrides, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(temporary, path)


def _read_plugin(path: Path, builtin: bool) -> tuple[list[DevicePlugin], str | None]:
    if path.suffix.lower() == ".json":
        return _read_manifest(path)
    if builtin:
        module_name = _builtin_module_name(path)
    else:
        module_name = f"backend.plugins.external_{path.stem}"
    sys.modules.pop(module_name, None)
    if builtin:
        module = importlib.import_module(module_name)
    else:
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load plugin module {path.name}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
    declared = getattr(module, "PLUGINS", None)
    if declared is None:
        declared = (getattr(module, "PLUGIN", None),)
    plugins = [plugin for plugin in declared if plugin is not None]
    if not plugins:
        raise ValueError("Plugin module must export PLUGIN or PLUGINS")
    if not all(isinstance(plugin, DevicePlugin) for plugin in plugins):
        raise TypeError("Plugin exports must be DevicePlugin instances")
    if not builtin and (len(plugins) != 1 or len(plugins[0].devices) != 1):
        raise ValueError("Each third-party plugin file must export one PLUGIN with exactly one device")
    return plugins, module_name


def _read_manifest(path: Path) -> tuple[list[DevicePlugin], str | None]:
    """Load one declarative manifest and compile it into the plugin contract."""
    from .manifest import compile_manifest, validate_manifest

    if path.stat().st_size > MAX_MANIFEST_BYTES:
        raise ValueError("Manifest is larger than the 512 KiB limit")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Manifest is not valid JSON: {exc}") from exc
    return [compile_manifest(validate_manifest(raw))], f"manifest:{path.stem}"


def refresh_plugins(strict_path: Path | None = None) -> tuple[DevicePlugin, ...]:
    """Reload built-ins, user plugins, and declarative manifests."""
    global DEVICE_PLUGINS, PLUGIN_FILES, PLUGIN_ERRORS
    from .bundled import BundledPackage
    from .v2 import KINDS, PACKAGES

    paths = sorted(
        path
        for directory in builtin_directories()
        if directory.exists()
        for path in directory.glob("*/plugin.py")
        if not path.with_name("plugin.json").is_file()
    )
    external_dir = plugin_directory()
    if external_dir.exists():
        paths.extend(sorted(path for path in external_dir.glob("plugin_*.py") if path.is_file()))
        paths.extend(sorted(path for path in external_dir.glob("*.json")
                            if path.is_file() and path.name != "metadata_overrides.json"))
    # User plugins are grouped by kind. A file dropped straight into the root is
    # still loaded, so an existing install keeps working after the split.
    for directory in user_plugin_directories():
        if not directory.exists():
            continue
        paths.extend(sorted(path for path in directory.glob("plugin_*.py") if path.is_file()))
        paths.extend(sorted(path for path in directory.glob("*.json") if path.is_file()))
    plugins: list[DevicePlugin] = []
    files: dict[str, dict[str, Any]] = {}
    errors: list[dict[str, str]] = []
    kinds: set[str] = set()
    for path in paths:
        builtin = _is_builtin(path)
        try:
            declared, module_name = _read_plugin(path, builtin)
            for plugin in declared:
                if plugin.plugin_id in files or plugin.plugin_id in PACKAGES:
                    raise ValueError(f"Duplicate plugin id: {plugin.plugin_id}")
                for device in plugin.devices:
                    if device.kind in kinds or (device.kind in KINDS and not isinstance(KINDS[device.kind], BundledPackage)):
                        raise ValueError(f"Duplicate device kind: {device.kind}")
                    if not device.kind or device.pins < 0 or len(device.pin_roles) not in (0, device.pins):
                        raise ValueError(f"Invalid device declaration: {device.kind or '(empty kind)'}")
                    _validate_named_capabilities(list(device.events), "event", allow_parameters=False)
                    _validate_named_capabilities(list(device.actions), "action", allow_parameters=True, structured=builtin)
                    _validate_outputs(list(device.outputs))
                    if device.pins == 0 and device.pin_roles:
                        raise ValueError("Virtual devices must not declare GPIO pin roles")
                    interval = device.poll_interval_ms
                    if not isinstance(interval, int) or not (100 <= interval <= 3_600_000 or (builtin and interval == 0)):
                        raise ValueError("poll_interval_ms must be between 100 and 3600000")
                    kinds.add(device.kind)
                plugins.append(plugin)
                entry: dict[str, Any] = {"path": str(path), "module": module_name,
                                         "builtin": builtin}
                if path.suffix.lower() == ".json":
                    entry["manifest"] = True
                files[plugin.plugin_id] = entry
        except Exception as exc:
            logger.exception("Could not load plugin module %s", path)
            file = path.relative_to(BUILTIN_DIR).as_posix() if builtin else path.name
            errors.append({"file": file, "error": str(exc)})
            if strict_path and path.resolve() == strict_path.resolve():
                raise

    overrides = _read_metadata_overrides()
    adjusted_plugins = []
    for plugin in plugins:
        plugin_overrides = overrides.get(plugin.plugin_id, {})
        adjusted = []
        for device in plugin.devices:
            override = plugin_overrides.get(device.kind, {}) if isinstance(plugin_overrides, dict) else {}
            if isinstance(override, dict):
                device = replace(device,
                    options_schema=tuple(override.get("options_schema", device.options_schema)),
                    pin_constraints=override.get("pin_constraints", device.pin_constraints),
                    events=tuple(override.get("events", device.events)),
                    actions=tuple(override.get("actions", device.actions)),
                    outputs=tuple(override.get("outputs", device.outputs)),
                    poll_interval_ms=override.get("poll_interval_ms", device.poll_interval_ms))
            adjusted.append(device)
        plugin = replace(plugin, devices=tuple(adjusted))
        entry = files[plugin.plugin_id]
        if entry["builtin"]:
            old = KINDS.get(plugin.devices[0].kind)
            package = BundledPackage(plugin, entry["module"], Path(entry["path"]))
            if isinstance(old, BundledPackage):
                # Keep live worker identity across registry refreshes.
                old.definitions = package.definitions
                old.devices = package.devices
                package = old
            for kind in package.devices:
                KINDS[kind] = package
            plugin = package.declaration()
            entry["protocol"] = 2
        adjusted_plugins.append(plugin)
    for package in PACKAGES.values():
        plugin = package.declaration()
        adjusted_plugins.append(plugin)
        files[package.id] = {"path": str(package.root / "plugin.json"), "builtin": package.builtin, "protocol": 2}
    plugins = adjusted_plugins
    DEVICE_DEFINITIONS.clear()
    DEVICE_DEFINITIONS.update({device.kind: device for plugin in plugins for device in plugin.devices})
    DEVICE_PLUGINS = tuple(plugins)
    PLUGIN_FILES = files
    PLUGIN_ERRORS = errors
    return DEVICE_PLUGINS


def device_catalog() -> list[dict[str, Any]]:
    return [definition.public_dict() for definition in DEVICE_DEFINITIONS.values()]


def get_device_definition(kind: str) -> DeviceDefinition:
    try:
        return DEVICE_DEFINITIONS[kind]
    except KeyError as exc:
        raise ValueError(f"Unsupported device kind: {kind}") from exc


def plugin_summaries() -> list[dict[str, Any]]:
    summaries = []
    for plugin in DEVICE_PLUGINS:
        entry = PLUGIN_FILES[plugin.plugin_id]
        path = Path(entry["path"])
        file = path.relative_to(BUILTIN_DIR).as_posix() if entry["builtin"] else path.name
        summary = {"plugin_id": plugin.plugin_id, "name": plugin.name, "version": plugin.version,
                   "builtin": entry["builtin"], "file": file,
                   "group": _group_for_path(path),
                   "format": "package" if entry.get("protocol") == 2 else ("manifest" if entry.get("manifest") else "python"),
                   "devices": [device.public_dict() for device in plugin.devices]}
        summaries.append(summary)
    return summaries


def configured_outputs(kind: str, options: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """The ports a *configured* device publishes, not just its static ones.

    A source like the HTTP plugin declares four fixed outputs and then publishes
    whatever fields the user mapped. Those mapped ports are the ones an
    automation needs to bind to, and they only exist once the device is
    configured. A plugin that knows how to compute them exposes
    ``dynamic_outputs(options)``; the rest publish exactly what they declare.
    """
    try:
        definition = get_device_definition(kind)
    except ValueError:
        return []
    declared = list(definition.outputs)
    module_name = None
    for plugin in DEVICE_PLUGINS:
        if any(device.kind == kind for device in plugin.devices):
            module_name = PLUGIN_FILES.get(plugin.plugin_id, {}).get("module")
            break
    if not module_name:
        return declared
    module = sys.modules.get(module_name)
    resolver = getattr(module, "dynamic_outputs", None) if module else None
    if not callable(resolver):
        return declared
    try:
        extra = resolver(options or {}) or []
    except Exception:  # noqa: BLE001 - a half-built source must not break the catalog
        logger.exception("Could not resolve dynamic outputs for %s", kind)
        return declared
    known = {port.get("name") for port in declared}
    return declared + [port for port in extra if port.get("name") not in known]


def plugin_errors() -> list[dict[str, str]]:
    return list(PLUGIN_ERRORS)


def _safe_plugin_name(filename: str) -> str:
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "", Path(filename).stem).strip("-_").lower()
    if not safe_name:
        raise ValueError("Plugin filename must contain letters or numbers")
    return safe_name


def _group_for_source(source: str) -> str:
    """Which user plugin directory a Python plugin belongs in.

    The file is not imported to find out: that would execute untrusted code
    before it has been validated. The declaration is read with ``ast`` and the
    device's ``direction`` decides. Anything unparseable, or without a direction,
    is treated as hardware, which is the historical default.
    """
    import ast

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return "hardware"
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        for keyword in node.keywords:
            if keyword.arg != "direction" or not isinstance(keyword.value, ast.Constant):
                continue
            if str(keyword.value.value).strip().lower() == "source":
                return "data_sources"
    return "hardware"


def _group_for_manifest(manifest: dict[str, Any]) -> str:
    """A manifest is a source when every device it declares is a source."""
    devices = manifest.get("devices") or []
    if devices and all(str(item.get("type", "source")).lower() == "source" for item in devices):
        return "data_sources"
    return "hardware"


def _group_for_path(path: Path) -> str:
    """Which group a loaded plugin file belongs to, for display and filtering."""
    if _is_builtin(path):
        return path.parent.parent.name
    if path.parent.name in USER_PLUGIN_GROUPS:
        return path.parent.name
    # A file left in the plugin root predates the split; classify by direction.
    for plugin in DEVICE_PLUGINS:
        entry = PLUGIN_FILES.get(plugin.plugin_id) or {}
        if Path(entry.get("path", "")).resolve() == path.resolve():
            return "data_sources" if all(d.direction == DeviceDirection.SOURCE for d in plugin.devices) else "hardware"
    return "hardware"


def install_plugin_file(filename: str, source: str) -> list[dict[str, Any]]:
    """Install one user supplied plugin file and refresh the registry.

    A ``.json`` upload is a declarative manifest, not Python: it goes through the
    manifest validator and is written as ``<plugin_id>.json``. Anything else is
    treated as a Python module.
    """
    if Path(filename).suffix.lower() == ".json":
        try:
            payload = json.loads(source)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Manifest is not valid JSON: {exc.msg}") from exc
        return save_manifest(payload, filename)
    safe_name = _safe_plugin_name(filename)
    if len(source.encode("utf-8")) > 512 * 1024:
        raise ValueError("Plugin source must be smaller than 512 KiB")
    directory = user_plugin_directory(_group_for_source(source))
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"plugin_{safe_name}.py"
    if path.exists():
        raise FileExistsError(f"A plugin named '{safe_name}' is already installed")
    path.write_text(source, encoding="utf-8")
    try:
        refresh_plugins(strict_path=path)
        if not any(item["file"] == path.name for item in plugin_summaries()):
            raise ValueError("Plugin did not register successfully")
    except Exception:
        path.unlink(missing_ok=True)
        refresh_plugins()
        raise
    return plugin_summaries()


def save_manifest(raw: Any, filename: str | None = None) -> list[dict[str, Any]]:
    """Validate an uploaded JSON manifest and restore the previous file if it fails to load."""
    from .manifest import validate_manifest

    manifest = validate_manifest(raw)
    text = json.dumps(public_manifest(manifest), indent=2, sort_keys=False) + "\n"
    if len(text.encode("utf-8")) > MAX_MANIFEST_BYTES:
        raise ValueError("Manifest is larger than the 512 KiB limit")

    directory = user_plugin_directory(_group_for_manifest(manifest))
    directory.mkdir(parents=True, exist_ok=True)
    existing = PLUGIN_FILES.get(manifest["plugin_id"])
    if existing and existing.get("builtin"):
        raise PermissionError("Built-in plugins cannot be overwritten")

    if existing and existing.get("manifest"):
        path = Path(existing["path"])
    else:
        stem = _safe_plugin_name(filename or manifest["plugin_id"])
        path = directory / f"{stem}.json"
        if path.exists():
            raise FileExistsError(f"A manifest named '{stem}' is already installed")
        # A Python plugin may already own this plugin id; refuse rather than
        # shadowing it, because the two would fight over the same devices.
        if existing:
            raise FileExistsError(
                f"Plugin id '{manifest['plugin_id']}' is already used by {Path(existing['path']).name}"
            )

    previous = path.read_text(encoding="utf-8") if path.exists() else None
    path.write_text(text, encoding="utf-8")
    try:
        refresh_plugins(strict_path=path)
        if not any(item["file"] == path.name for item in plugin_summaries()):
            raise ValueError("Manifest did not register successfully")
    except Exception:
        if previous is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(previous, encoding="utf-8")
        refresh_plugins()
        raise
    return plugin_summaries()


def remove_plugin_file(plugin_id: str) -> dict[str, Any]:
    entry = PLUGIN_FILES.get(plugin_id)
    if not entry:
        raise KeyError("Plugin not found")
    if entry["builtin"]:
        raise PermissionError("Built-in plugins cannot be removed")
    path = Path(entry["path"])
    overrides = _read_metadata_overrides()
    overrides.pop(plugin_id, None)
    _write_metadata_overrides(overrides)
    path.unlink()
    refresh_plugins()
    return {"removed": plugin_id}


def update_device_metadata(plugin_id: str, kind: str, options_schema: Any, pin_constraints: Any,
                           events: Any = None, actions: Any = None, outputs: Any = None,
                           poll_interval_ms: Any = None) -> dict[str, Any]:
    plugin = next((item for item in DEVICE_PLUGINS if item.plugin_id == plugin_id), None)
    if not plugin:
        raise KeyError("Plugin not found")
    device = next((item for item in plugin.devices if item.kind == kind), None)
    if not device:
        raise KeyError("Device not found in plugin")
    if not isinstance(options_schema, list) or len(options_schema) > 64:
        raise ValueError("options_schema must be an array with no more than 64 fields")
    # One canonical list, shared with the manifest validator, so a Python plugin
    # and a JSON manifest can declare exactly the same inputs.
    from .manifest import CHOICE_OPTION_TYPES, LIST_OPTION_TYPES, OPTION_TYPES

    allowed_types = set(OPTION_TYPES)
    names: set[str] = set()
    for field in options_schema:
        if not isinstance(field, dict):
            raise ValueError("Each options_schema field must be an object")
        name, label, field_type = field.get("name"), field.get("label"), field.get("type")
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,63}", name):
            raise ValueError("Option names must start with a letter and contain only letters, numbers, or underscores")
        if name in names:
            raise ValueError(f"Duplicate option name: {name}")
        names.add(name)
        if not isinstance(label, str) or not label.strip() or len(label) > 100:
            raise ValueError(f"Option '{name}' needs a label of 1–100 characters")
        if field_type not in allowed_types:
            raise ValueError(
                f"Option '{name}' type must be one of: {', '.join(OPTION_TYPES)}"
            )
        choices = field.get("options")
        if field_type in CHOICE_OPTION_TYPES:
            if not isinstance(choices, list) or not choices:
                raise ValueError(f"Option '{name}' is a {field_type} and needs an options array of choices")
            for choice in choices:
                if not isinstance(choice, dict) or not isinstance(choice.get("value"), str):
                    raise ValueError(f"Option '{name}' choices must be objects with a text value")
        default = field.get("default")
        if field_type in LIST_OPTION_TYPES:
            element = LIST_OPTION_TYPES[field_type]
            correct_default = isinstance(default, list) and all(
                (not isinstance(item, bool) and isinstance(item, (int, float)))
                if element is float else isinstance(item, str)
                for item in default
            )
        elif field_type == "boolean":
            correct_default = isinstance(default, bool)
        elif field_type == "integer":
            correct_default = isinstance(default, int) and not isinstance(default, bool)
        elif field_type == "number":
            correct_default = isinstance(default, (int, float)) and not isinstance(default, bool)
        elif field_type == "json":
            correct_default = isinstance(default, (list, dict))
        else:
            correct_default = isinstance(default, str)
        if not correct_default:
            raise ValueError(f"Option '{name}' default does not match its {field_type} type")
        for bound in ("min", "max"):
            if bound in field and (not isinstance(field[bound], (int, float)) or isinstance(field[bound], bool)):
                raise ValueError(f"Option '{name}' {bound} must be numeric")
        if "min" in field and "max" in field and field["min"] > field["max"]:
            raise ValueError(f"Option '{name}' minimum cannot exceed its maximum")
    if not isinstance(pin_constraints, dict) or set(pin_constraints) - {"fixed_bcm"}:
        raise ValueError("pin_constraints supports only the fixed_bcm list")
    fixed = pin_constraints.get("fixed_bcm")
    if fixed is not None and (not isinstance(fixed, list) or len(fixed) != device.pins or
                              any(isinstance(pin, bool) or not isinstance(pin, int) or not 0 <= pin <= 53 for pin in fixed) or
                              len(set(fixed)) != len(fixed)):
        raise ValueError(f"fixed_bcm must contain {device.pins} distinct BCM pin numbers")
    if events is not None:
        if not isinstance(events, list) or len(events) > 64:
            raise ValueError("events must be an array with no more than 64 entries")
        _validate_named_capabilities(events, "event", allow_parameters=False)
    if actions is not None:
        if not isinstance(actions, list) or len(actions) > 64:
            raise ValueError("actions must be an array with no more than 64 entries")
        _validate_named_capabilities(actions, "action", allow_parameters=True)
    if outputs is not None:
        _validate_outputs(outputs)
    if poll_interval_ms is not None and (isinstance(poll_interval_ms, bool) or not isinstance(poll_interval_ms, int) or not 100 <= poll_interval_ms <= 3_600_000):
        raise ValueError("poll_interval_ms must be between 100 and 3600000")
    overrides = _read_metadata_overrides()
    metadata = {"options_schema": options_schema, "pin_constraints": pin_constraints}
    if events is not None: metadata["events"] = events
    if actions is not None: metadata["actions"] = actions
    if outputs is not None:
        metadata["outputs"] = outputs
        if events is None:
            metadata["events"] = list(get_device_definition(kind).events)
        if outputs and not any(item.get("name") == VALUE_CHANGED for item in metadata["events"]):
            metadata["events"].append({"name": VALUE_CHANGED, "label": "Value changed"})
    if poll_interval_ms is not None: metadata["poll_interval_ms"] = poll_interval_ms
    overrides.setdefault(plugin_id, {})[kind] = metadata
    _write_metadata_overrides(overrides)
    refresh_plugins()
    return get_device_definition(kind).public_dict()


def _validate_outputs(outputs: Any) -> None:
    if not isinstance(outputs, (list, tuple)) or len(outputs) > 64:
        raise ValueError("outputs must be an array with no more than 64 ports")
    names: set[str] = set()
    for port in outputs:
        if not isinstance(port, dict):
            raise ValueError("Each output port must be an object")
        name, label, kind = port.get("name"), port.get("label"), port.get("type")
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,63}", name) or name in names:
            raise ValueError("Output port names must be unique identifiers")
        names.add(name)
        if not isinstance(label, str) or not label.strip() or len(label) > 100:
            raise ValueError(f"Output port '{name}' needs a label of 1–100 characters")
        # Ports share the manifest's type list, which includes array. Keeping two
        # lists meant a manifest could validate and then fail to save.
        from .manifest import PORT_TYPES

        if kind not in PORT_TYPES:
            raise ValueError(f"Output port '{name}' type must be one of: {', '.join(PORT_TYPES)}")


def _validate_named_capabilities(items: list[Any], label: str, allow_parameters: bool, structured: bool = False) -> None:
    parameter_types = {"boolean", "number", "integer", "text"}
    if structured:
        parameter_types.update({"json", "array", "object", "string", "secret"})
    names: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f"Each {label} declaration must be an object")
        name, title = item.get("name"), item.get("label")
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,63}", name):
            raise ValueError(f"{label.title()} names must start with a letter and contain only letters, numbers, or underscores")
        if name in names:
            raise ValueError(f"Duplicate {label} name: {name}")
        names.add(name)
        if not isinstance(title, str) or not title.strip() or len(title) > 100:
            raise ValueError(f"Each {label} needs a label of 1–100 characters")
        if allow_parameters:
            parameters = item.get("parameters", [])
            if not isinstance(parameters, list) or len(parameters) > 32:
                raise ValueError(f"Action '{name}' parameters must be an array of at most 32 fields")
            parameter_names: set[str] = set()
            for parameter in parameters:
                if not isinstance(parameter, dict):
                    raise ValueError(f"Action '{name}' parameters must be objects")
                p_name = parameter.get("name")
                if not isinstance(p_name, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,63}", p_name) or p_name in parameter_names:
                    raise ValueError(f"Action '{name}' has an invalid or duplicate parameter name")
                parameter_names.add(p_name)
                if parameter.get("type") not in parameter_types:
                    raise ValueError(f"Parameter '{p_name}' has an unsupported type")


def reset_device_metadata(plugin_id: str, kind: str) -> dict[str, Any]:
    plugin = next((item for item in DEVICE_PLUGINS if item.plugin_id == plugin_id), None)
    if not plugin or not any(device.kind == kind for device in plugin.devices):
        raise KeyError("Device not found in plugin")
    overrides = _read_metadata_overrides()
    plugin_overrides = overrides.get(plugin_id, {})
    if isinstance(plugin_overrides, dict):
        plugin_overrides.pop(kind, None)
        if not plugin_overrides:
            overrides.pop(plugin_id, None)
    _write_metadata_overrides(overrides)
    refresh_plugins()
    return get_device_definition(kind).public_dict()


def package_directory():
    return plugin_directory() / "packages"


def load_packages():
    from .v2 import Package, register
    refresh_plugins()
    locations = [(path, True) for directory in builtin_directories()
                 for path in sorted(directory.glob("*/plugin.json"))]
    root = package_directory()
    for pointer in root.glob("*.active"):
        if pointer.stem == "pinpilot-http-v2":
            continue
        try:
            location = root / pointer.read_text()
            if location.resolve().parent != root.resolve():
                raise ValueError("Invalid package location")
            locations.append((location / "plugin.json", False))
        except (ValueError, OSError):
            logger.exception("Could not read package activation %s", pointer)
    for path, builtin in locations:
        try:
            package = Package(path.parent)
            package.builtin = builtin
            check_package(package)
            register(package)
        except Exception:
            logger.exception("Could not load package at %s", path)
    refresh_plugins()


def check_package(package):
    from .v2 import KINDS, PACKAGES
    if package.id == "pinpilot-http-v2":
        raise ValueError("This package was replaced by the built-in HTTP request source")
    previous = PACKAGES.get(package.id)
    if previous and previous.builtin:
        raise ValueError("Built-in packages cannot be replaced")
    if any(plugin.plugin_id == package.id for plugin in DEVICE_PLUGINS) and not previous:
        raise ValueError("Plugin ID is already installed")
    for kind in package.devices:
        if kind in DEVICE_DEFINITIONS and (previous is None or KINDS.get(kind) is not previous):
            raise ValueError(f"Device kind is already installed: {kind}")
        if kind in KINDS and KINDS[kind] is not previous:
            raise ValueError(f"Device kind is already installed: {kind}")


if not os.environ.get("PINPILOT_PLUGIN_WORKER"):
    load_packages()
