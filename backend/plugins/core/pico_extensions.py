"""Package declarations and wiring rules for PinPilot Pico extensions."""

from hashlib import sha256
import json
import re

from backend.plugins.core.contracts import ID, _path
from backend.plugins.hardware_interfaces.pico_interface import PICO_KINDS

GPIO = {f"GP{pin}" for pin in (*range(23), 26, 27, 28)}
LEGACY_CAPABILITY = "addressable_led_write"
NAME = re.compile(r"[a-z][a-z0-9_]{0,47}")
MAX_SOURCE_BYTES = 16_384


def parse_extensions(root, plugin_id, entries):
    if not isinstance(entries, list) or len(entries) > 8:
        raise ValueError("pico_extensions must be an array of up to eight extensions")
    extensions = {}
    claimed = set()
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
        directory = (root / "pico").resolve()
        source_path = _path(directory, file).resolve()
        if not source_path.is_relative_to(directory) or not source_path.is_file():
            raise ValueError(f"Missing Pico extension file: {file}")
        with source_path.open("rb") as stream:
            source = stream.read(MAX_SOURCE_BYTES + 1)
        if not source or len(source) > MAX_SOURCE_BYTES:
            raise ValueError("Pico extension source must be 1–16384 bytes")
        try:
            source = source.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("Pico extension source must be UTF-8") from None
        key = f"{plugin_id}/{name}"
        metadata = {"id": key, "version": version, "loader_api": api, "capabilities": capabilities}
        encoded = json.dumps(metadata, sort_keys=True, separators=(",", ":"))
        revision = sha256((encoded + "\n" + source).encode()).hexdigest()
        extensions[name] = {**metadata, "boards": boards, "revision": revision, "source": source,
                            "slot": sha256(key.encode()).hexdigest()[:24]}
        claimed.update(capabilities)
    return extensions


def public_extension(extension):
    return {key: value for key, value in extension.items() if key not in {"source", "slot"}}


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
