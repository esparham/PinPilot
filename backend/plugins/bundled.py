"""Inventory and recovery copies supplied by the PinPilot installer."""

import json
import logging
import re

from . import BUILTIN_DIR, builtin_directories, plugin_directory
from .core.contracts import ID
from .core.translations import load_translations

logger = logging.getLogger(__name__)
RECOVERY_DIR = BUILTIN_DIR / "bundled-recovery"
RECOVERY_ACTIVATION = "bundled-recovery"


def inventory():
    entries = {}
    for directory in builtin_directories():
        recovery = RECOVERY_DIR / directory.name
        for name in sorted({p.parent.name for root in (directory, recovery) for p in root.glob("*/plugin.json")}):
            original = directory / name
            backup = recovery / name
            for root in (backup, original):
                if not (root / "plugin.json").is_file():
                    continue
                try:
                    metadata = json.loads((root / "plugin.json").read_text())
                    ident = metadata["plugin_id"]
                    if not ID.fullmatch(ident):
                        raise ValueError("Invalid bundled plugin ID")
                    entries[ident] = (original, backup if root == backup else None, metadata)
                    break
                except (OSError, ValueError, KeyError, TypeError):
                    logger.warning("Cannot read bundled plugin manifest in %s", root, exc_info=True)
    return entries


def state_directory():
    return plugin_directory() / "bundled"


def activation(ident):
    return state_directory() / f"{ident}.active"


def active_location(ident):
    try:
        return activation(ident).read_text()
    except FileNotFoundError:
        return ""


def activate_recovery(ident):
    pointer = activation(ident)
    pointer.parent.mkdir(parents=True, exist_ok=True)
    temporary = pointer.with_suffix(".repairing")
    temporary.write_text(RECOVERY_ACTIVATION)
    temporary.replace(pointer)


def listings(entries):
    from .core.state import PACKAGES

    for ident, (original, backup, metadata) in entries.items():
        spec = next(iter(metadata.get("devices") or []), {})
        try:
            translations = load_translations(backup or original)
        except (OSError, ValueError):
            translations = {}
        fields = {}
        for field in ("name", "description"):
            value = spec.get(field, ident if field == "name" else "")
            if isinstance(value, dict):
                fields[field] = value
            else:
                fields[field] = {"en": value, **{lang: texts.get(value, value) for lang, texts in translations.items()}}
        current = PACKAGES.get(ident)
        version = current.metadata.get("version") if current and current.builtin else metadata.get("version", "")
        yield dict(plugin_id=ident, category=original.parent.name, version=version,
                   status="bundled", repairable=backup is not None, **fields)

def version_key(version):
    if isinstance(version, str) and len(version) <= 40 and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        return tuple(map(int, version.split(".")))
    return ()


def installed_update(ident, baseline):
    from .core.package import Package

    directory = state_directory()
    selected = active_location(ident)
    if selected in ("", RECOVERY_ACTIVATION):
        return None
    location = (directory / selected).resolve()
    if location.parent != directory.resolve() or not location.name.startswith("package-"):
        raise ValueError("Invalid bundled update location")
    package = Package(location, builtin=True)
    if package.id != ident or package.requirement is None:
        raise ValueError("Invalid bundled update")
    if version_key(package.metadata["version"]) <= version_key(baseline["version"]):
        return None
    package.require_compatible()
    return package
