"""Package declarations and wiring rules for PinPilot Pico extensions."""

from hashlib import sha256
import json
from pathlib import PurePosixPath
import re

from backend.plugins.core.contracts import ID, _path
from backend.plugins.hardware_interfaces.pico_interface import PICO_KINDS

GPIO = {f"GP{pin}" for pin in (*range(23), 26, 27, 28)}
LEGACY_CAPABILITY = "addressable_led_write"
NAME = re.compile(r"[a-z][a-z0-9_]{0,47}")
MAX_SOURCE_BYTES = 16_384
MAX_BUNDLE_BYTES = 65_536
CAPABILITY = re.compile(r"[a-z][a-z0-9_.-]{0,119}")
MODULE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,47}")


def read_source(directory, file):
    source_path = _path(directory, file).resolve()
    if not source_path.is_relative_to(directory) or not source_path.is_file():
        raise ValueError(f"Missing Pico extension file: {file}")
    with source_path.open("rb") as stream:
        source = stream.read(MAX_SOURCE_BYTES + 1)
    if len(source) > MAX_SOURCE_BYTES:
        raise ValueError("Pico extension files must be at most 16384 bytes")
    try:
        return source.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError(f"Pico extension file must be UTF-8: {file}") from None


def read_dependencies(directory, entry, files):
    if not isinstance(files, list) or len(files) > 16:
        raise ValueError("Pico extension dependencies must list up to 16 Python files")
    dependencies = {}
    for file in files:
        if not isinstance(file, str) or not file.endswith(".py"):
            raise ValueError("Pico extension dependencies must be Python source files")
        path = PurePosixPath(file)
        if (file != path.as_posix() or file in (entry, "__init__.py") or file in dependencies
                or len(path.parts) > 4 or len(file) > 144
                or not all(MODULE.fullmatch(part) for part in (*path.parts[:-1], path.stem))):
            raise ValueError(f"Invalid Pico extension dependency path: {file}")
        dependencies[file] = read_source(directory, file)

    for file in dependencies:
        for folder in PurePosixPath(file).parents:
            if folder == PurePosixPath("."):
                break
            if (folder / "__init__.py").as_posix() not in dependencies or folder.with_suffix(".py").as_posix() in dependencies:
                raise ValueError(f"Pico dependency package needs an unambiguous __init__.py: {folder}")
    return dependencies


def parse_extensions(root, plugin_id, entries):
    if not isinstance(entries, list) or len(entries) > 8:
        raise ValueError("pico_extensions must be an array of up to eight extensions")
    extensions = {}
    claimed = set()
    runtime_claimed = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Invalid Pico extension declaration")
        name, file, version, api, boards, capabilities = (
            entry.get(key) for key in ("id", "file", "version", "loader_api", "boards", "capabilities")
        )
        if (not isinstance(name, str) or not NAME.fullmatch(name) or name in extensions
                or not isinstance(version, str) or not version or not ID.fullmatch("v" + version)
                or type(api) is not int or not 1 <= api <= 255
                or not isinstance(boards, list) or not boards
                or any(not isinstance(board, str) or board not in PICO_KINDS for board in boards)
                or not isinstance(file, str) or not file.endswith(".py")
                or not isinstance(capabilities, dict) or not 1 <= len(capabilities) <= 8):
            raise ValueError("Invalid Pico extension declaration")
        prefix = plugin_id + "."
        for capability, pins in capabilities.items():
            legacy = plugin_id == "pinpilot-neopixel" and capability == LEGACY_CAPABILITY
            if (not legacy and (not capability.startswith(prefix) or not NAME.fullmatch(capability[len(prefix):]))
                    or legacy and len(capabilities) != 1
                    or len(capability) > 120 or capability in claimed or not isinstance(pins, list) or not pins
                    or any(not isinstance(pin, str) or pin not in GPIO for pin in pins)
                    or len(pins) != len(set(pins))):
                raise ValueError(f"Invalid Pico extension capability: {capability}")
        runtime = entry.get("runtime_capabilities", {})
        if (not isinstance(runtime, dict) or runtime.keys() - capabilities.keys()
                or any(not isinstance(value, str) or not CAPABILITY.fullmatch(value)
                       or "." not in value and value != LEGACY_CAPABILITY for value in runtime.values())):
            raise ValueError("Invalid Pico extension runtime capabilities")
        runtime_names = {runtime.get(capability, capability) for capability in capabilities}
        if len(runtime_names) != len(capabilities) or runtime_names & runtime_claimed:
            raise ValueError("Duplicate Pico extension runtime capability")
        directory = (root / "pico").resolve()
        if not directory.is_relative_to(root.resolve()):
            raise ValueError("Pico extension files must be inside the plugin package")
        source = read_source(directory, file)
        if not source:
            raise ValueError("Pico extension entry point must be nonempty")
        dependencies = read_dependencies(directory, PurePosixPath(file).as_posix(), entry.get("dependencies", []))
        if sum(len(item.encode()) for item in (source, *dependencies.values())) > MAX_BUNDLE_BYTES:
            raise ValueError("Pico extension source and dependencies exceed 65536 bytes")
        key = f"{plugin_id}/{name}"
        metadata = {"id": key, "version": version, "loader_api": api, "capabilities": capabilities}
        if runtime:
            metadata["runtime_capabilities"] = runtime
        encoded = json.dumps(metadata, sort_keys=True, separators=(",", ":"))
        content = encoded + "\n" + source
        if dependencies:
            content += "\0" + json.dumps(dependencies, sort_keys=True, separators=(",", ":"))
        revision = sha256(content.encode()).hexdigest()
        extensions[name] = {**metadata, "boards": boards, "revision": revision, "source": source,
                            "dependencies": dependencies, "slot": sha256(key.encode()).hexdigest()[:24]}
        claimed.update(capabilities)
        runtime_claimed.update(runtime_names)
    return extensions


def public_extension(extension):
    return {key: value for key, value in extension.items() if key not in {"source", "dependencies", "slot", "runtime_capabilities"}}


def interface_with_extensions(interface, board, extensions):
    additions = [extension for extension in extensions if board in extension["boards"]]
    if not additions:
        return interface
    endpoints = []
    for endpoint in interface["endpoints"]:
        capabilities = dict.fromkeys(endpoint["capabilities"])
        for extension in additions:
            for capability, pins in extension["capabilities"].items():
                if endpoint["pin"] in pins:
                    capabilities[capability] = None
                else:
                    capabilities.pop(capability, None)
        endpoints.append({**endpoint, "capabilities": list(capabilities)})
    return {**interface, "endpoints": endpoints}
