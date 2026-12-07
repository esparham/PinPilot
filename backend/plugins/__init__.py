"""Device plugin discovery, catalog, and local plugin lifecycle."""
from __future__ import annotations

import importlib
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any

from backend.db import get_db_path
from .base import DeviceDefinition, DeviceDirection, DevicePlugin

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


def _builtin_module_name(path: Path) -> str:
    """The importable name for a built-in, derived from its subpackage."""
    module_parts = path.relative_to(BUILTIN_DIR).with_suffix("").parts
    return ".".join(("backend", "plugins", *module_parts))


def plugin_directory() -> Path:
    return Path(os.getenv("PINPILOT_PLUGIN_DIR", str(get_db_path().parent / "plugins"))).expanduser()


def _read_builtin(path: Path) -> tuple[list[DevicePlugin], str]:
    module_name = _builtin_module_name(path)
    sys.modules.pop(module_name, None)
    module = importlib.import_module(module_name)
    declared = getattr(module, "PLUGINS", None)
    if declared is None:
        declared = (getattr(module, "PLUGIN", None),)
    plugins = [plugin for plugin in declared if plugin is not None]
    if not plugins:
        raise ValueError("Plugin module must export PLUGIN or PLUGINS")
    if not all(isinstance(plugin, DevicePlugin) for plugin in plugins):
        raise TypeError("Plugin exports must be DevicePlugin instances")
    return plugins, module_name


def refresh_plugins() -> tuple[DevicePlugin, ...]:
    """Refresh the catalog from built-in drivers and v2 packages."""
    global DEVICE_PLUGINS, PLUGIN_FILES, PLUGIN_ERRORS
    from .bundled import BundledPackage
    from .v2 import KINDS, PACKAGES, attribution

    paths = sorted(path for directory in builtin_directories()
                   for path in directory.glob("*/plugin.py")
                   if not path.with_name("plugin.json").is_file())
    plugins: list[DevicePlugin] = []
    files: dict[str, dict[str, Any]] = {}
    errors: list[dict[str, str]] = []
    kinds: set[str] = set()
    for path in paths:
        try:
            declared, module_name = _read_builtin(path)
            for plugin in declared:
                if plugin.plugin_id in files or plugin.plugin_id in PACKAGES:
                    raise ValueError(f"Duplicate plugin id: {plugin.plugin_id}")
                for device in plugin.devices:
                    if device.kind in kinds or (device.kind in KINDS and not isinstance(KINDS[device.kind], BundledPackage)):
                        raise ValueError(f"Duplicate device kind: {device.kind}")
                    if not device.kind or device.pins < 0 or len(device.pin_roles) not in (0, device.pins):
                        raise ValueError(f"Invalid device declaration: {device.kind or '(empty kind)'}")
                    _validate_named_capabilities(list(device.events), "event", allow_parameters=False)
                    _validate_named_capabilities(list(device.actions), "action", allow_parameters=True)
                    _validate_outputs(list(device.outputs))
                    interval = device.poll_interval_ms
                    if not isinstance(interval, int) or not (interval == 0 or 100 <= interval <= 3_600_000):
                        raise ValueError("poll_interval_ms must be 0 or between 100 and 3600000")
                    kinds.add(device.kind)
                old = KINDS.get(plugin.devices[0].kind)
                package = BundledPackage(plugin, module_name, path)
                if isinstance(old, BundledPackage):
                    # Keep live worker identity across registry refreshes.
                    old.definitions = package.definitions
                    old.devices = package.devices
                    package = old
                for kind in package.devices:
                    KINDS[kind] = package
                plugins.append(package.declaration())
                files[plugin.plugin_id] = {"path": str(path), "module": module_name, "builtin": True}
        except Exception as exc:
            logger.exception("Could not load plugin module %s", path)
            errors.append({"file": path.relative_to(BUILTIN_DIR).as_posix(), "error": str(exc)})

    for package in PACKAGES.values():
        plugins.append(package.declaration())
        files[package.id] = {"path": str(package.root / "plugin.json"), "builtin": package.builtin,
                             "editable": True, "attribution": attribution(package.metadata)}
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
                   "group": path.parent.parent.name if entry["builtin"] else (
                       "data_sources" if all(device.direction == DeviceDirection.SOURCE for device in plugin.devices) else "hardware"),
                   "format": "package", "editable": entry.get("editable", False), **entry.get("attribution", {}),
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
        if kind not in ("boolean", "number", "integer", "text", "json", "array"):
            raise ValueError(f"Unsupported output type for '{name}': {kind}")


def _validate_named_capabilities(items: list[Any], label: str, allow_parameters: bool) -> None:
    parameter_types = {"boolean", "number", "integer", "text", "json", "array", "object", "string", "secret"}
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
