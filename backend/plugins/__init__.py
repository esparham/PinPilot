"""Device plugin discovery, catalog, and local plugin lifecycle."""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from backend.storage.db import get_db_path
from .base import DeviceDefinition, DeviceDirection, DevicePlugin

logger = logging.getLogger(__name__)
BUILTIN_DIR = Path(__file__).resolve().parent
BUILTIN_GROUPS = ("data_sources", "hardware", "hardware_interfaces")
DEVICE_PLUGINS: tuple[DevicePlugin, ...] = ()
DEVICE_DEFINITIONS: dict[str, DeviceDefinition] = {}
PLUGIN_FILES: dict[str, dict[str, Any]] = {}
PLUGIN_ERRORS: list[dict[str, str]] = []
REJECTED_PACKAGES: dict[str, Path] = {}


def builtin_directories() -> list[Path]:
    """The directories that hold built-in plugin modules."""
    return [BUILTIN_DIR / group for group in BUILTIN_GROUPS]


def plugin_directory() -> Path:
    return Path(os.getenv("PINPILOT_PLUGIN_DIR", str(get_db_path().parent / "plugins"))).expanduser()


def refresh_plugins() -> tuple[DevicePlugin, ...]:
    """Refresh the public catalog from the registered packages."""
    global DEVICE_PLUGINS, PLUGIN_FILES
    from .v2 import PACKAGES, attribution

    if not PACKAGES:
        load_packages()
        return DEVICE_PLUGINS
    plugins = []
    files = {}
    for package in PACKAGES.values():
        plugins.append(package.declaration())
        files[package.id] = {"path": str(package.root / "plugin.json"), "builtin": package.builtin,
                             "editable": True, "attribution": attribution(package.metadata)}
        if package.requirement is not None:
            files[package.id]["requires_pinpilot"] = package.metadata["requires_pinpilot"]
    DEVICE_DEFINITIONS.clear()
    DEVICE_DEFINITIONS.update({device.kind: device for plugin in plugins for device in plugin.devices})
    DEVICE_PLUGINS = tuple(plugins)
    PLUGIN_FILES = files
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
        if entry["builtin"]:
            group = path.parent.parent.name
        elif any(device.hardware_interface for device in plugin.devices):
            group = "hardware_interfaces"
        elif all(device.direction == DeviceDirection.SOURCE for device in plugin.devices):
            group = "data_sources"
        else:
            group = "hardware"
        summary = {"plugin_id": plugin.plugin_id, "name": plugin.name, "version": plugin.version,
                   "builtin": entry["builtin"], "file": file,
                   "group": group,
                   "format": "package", "editable": entry.get("editable", False), **entry.get("attribution", {}),
                   "devices": [device.public_dict() for device in plugin.devices]}
        if "requires_pinpilot" in entry:
            summary["requires_pinpilot"] = entry["requires_pinpilot"]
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
    from .v2 import KINDS

    package = KINDS.get(kind)
    if package is None:
        return []
    if not package.devices[kind].get("dynamic_outputs"):
        return list(package.contract(kind).outputs)
    try:
        _, definition, _ = package.resolve(kind, options or {})
        return list(definition.outputs)
    except (RuntimeError, ValueError):
        return list(package.contract(kind).outputs)


def plugin_errors() -> list[dict[str, str]]:
    return [issue for issue in PLUGIN_ERRORS if "plugin_id" not in issue or issue["plugin_id"] in REJECTED_PACKAGES]


def package_directory():
    return plugin_directory() / "packages"


def load_packages():
    from .v2 import PACKAGES, Package, register
    PLUGIN_ERRORS.clear()
    REJECTED_PACKAGES.clear()
    locations = [(path, True) for directory in builtin_directories()
                 for path in sorted(directory.glob("*/plugin.json"))]
    root = package_directory()
    installed_ids = {}
    for pointer in root.glob("*.active"):
        if pointer.stem == "pinpilot-http-v2":
            continue
        try:
            location = root / pointer.read_text()
            if location.resolve().parent != root.resolve():
                raise ValueError("Invalid package location")
            manifest = location / "plugin.json"
            installed_ids[manifest] = pointer.stem
            locations.append((manifest, False))
        except (ValueError, OSError):
            logger.exception("Could not read package activation %s", pointer)
    for path, builtin in locations:
        installed = PACKAGES.get(installed_ids.get(path))
        if not builtin and installed and installed.builtin:
            continue
        try:
            package = Package(path.parent, builtin=builtin)
            package.require_compatible()
            check_package(package)
            register(package)
        except Exception as exc:
            issue = {"file": str(path), "error": str(exc)}
            if path in installed_ids:
                ident = installed_ids[path]
                issue["plugin_id"] = ident
                REJECTED_PACKAGES[ident] = path.parent
            PLUGIN_ERRORS.append(issue)
            logger.warning("Could not load package at %s: %s", path, exc)
    if PACKAGES:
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
