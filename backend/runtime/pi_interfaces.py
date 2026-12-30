"""Restricted raspi-config service and its Unix socket client.

The systemd service runs this file directly with the system Python.
"""

from __future__ import annotations

import fcntl
import json
import re
import socket
import subprocess
import sys
from pathlib import Path

SOCKET_PATH = "/run/pinpilot-pi-interfaces.sock"
DEVELOPMENT_SOCKET_PATH = "/run/pinpilot-pi-interfaces-dev.sock"
RUNTIME_DIR = Path("/run/pinpilot-pi-interfaces")
BOARD_MODEL = Path("/sys/firmware/devicetree/base/model")
RASPI_CONFIG = Path("/usr/bin/raspi-config")
LOCALE_GEN = Path("/etc/locale.gen")
INTERFACES = ("i2c", "spi", "onewire", "serial_hw", "serial_cons")
MESSAGE_LIMIT = 1024
RESPONSE_LIMIT = 65536
HOSTNAME_PATTERN = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
LOCALISATION_FIELDS = ("timezone", "locale", "keyboard", "wlan_country")
LOCALISATION_VALUE_PATTERN = r"[A-Za-z0-9][A-Za-z0-9_+./@-]{0,127}"


def request_interfaces(change: dict | None = None) -> dict:
    try:
        return _request_socket(SOCKET_PATH, change)
    except (FileNotFoundError, ConnectionRefusedError, PermissionError):
        return _request_socket(DEVELOPMENT_SOCKET_PATH, change)


def _request_socket(path: str, change: dict | None) -> dict:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(35)
        client.connect(path)
        client.sendall(json.dumps(change or {}).encode() + b"\n")
        with client.makefile("rb") as response:
            return json.loads(response.readline(RESPONSE_LIMIT))


def _command_output(*args: str, timeout: int = 4) -> str | None:
    try:
        result = subprocess.run(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            text=True,
            timeout=timeout,
            cwd="/",
            env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"},
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def _raspi_config(operation: str, *args: str, timeout: int = 4) -> str | None:
    return _command_output(str(RASPI_CONFIG), "nonint", operation, *args, timeout=timeout)


def _read_interface(interface: str) -> bool | None:
    value = _raspi_config(f"get_{interface}")
    if value in ("0", "1"):
        return value == "0"
    return None


def _apply_change(interface: str, enabled: bool) -> bool:
    return _raspi_config(f"do_{interface}", "0" if enabled else "1") is not None


def _ip_addresses() -> list[dict[str, str]] | None:
    output = _command_output("/usr/sbin/ip", "-j", "address", "show", "up")
    if output is None:
        return None
    try:
        interfaces = json.loads(output)
    except ValueError:
        return None
    return [
        {"interface": interface["ifname"], "address": address["local"]}
        for interface in interfaces
        for address in interface.get("addr_info", [])
        if address.get("family") in ("inet", "inet6") and address.get("scope") != "host"
    ]


def _ssh_status() -> dict[str, bool] | None:
    output = _command_output(
        "/usr/bin/systemctl", "show", "--property=Id,LoadState,UnitFileState,ActiveState",
        "ssh.service", "ssh.socket",
    )
    if output is None:
        return None
    units = {}
    for block in output.split("\n\n"):
        properties = dict(line.split("=", 1) for line in block.splitlines() if "=" in line)
        units[properties.get("Id")] = properties
    service = units.get("ssh.service", {})
    listener = units.get("ssh.socket", {})
    enabled_states = ("enabled", "enabled-runtime")
    service_enabled = service.get("UnitFileState") in enabled_states
    socket_enabled = listener.get("UnitFileState") in enabled_states
    socket_active = listener.get("ActiveState") == "active"
    if service.get("LoadState") not in ("loaded", "masked") and not (socket_enabled or socket_active):
        return None
    return {
        "enabled": service_enabled or socket_enabled,
        "active": service.get("ActiveState") == "active" or socket_active,
        "editable": service.get("LoadState") == "loaded"
        and service.get("UnitFileState") in (*enabled_states, "disabled")
        and not (socket_enabled or socket_active),
    }


def _valid_system_request(request: dict) -> bool:
    if request.keys() == {"system", "hostname"}:
        hostname = request["hostname"]
        return isinstance(hostname, str) and re.fullmatch(HOSTNAME_PATTERN, hostname) is not None
    if request.keys() == {"system", "ssh_enabled"}:
        return type(request["ssh_enabled"]) is bool
    return request.keys() == {"system"}


def _system_settings(request: dict) -> dict:
    hostname = _raspi_config("get_hostname") or None
    ssh = _ssh_status()
    failed = False
    if "hostname" in request and request["hostname"] != hostname:
        desired = request["hostname"]
        applied = _raspi_config("do_hostname", desired)
        hostname = _raspi_config("get_hostname") or None
        failed = applied is None or hostname != desired
    if "ssh_enabled" in request:
        enabled = request["ssh_enabled"]
        if not ssh or not ssh["editable"]:
            failed = True
        elif ssh["enabled"] != enabled or ssh["active"] != enabled:
            applied = _raspi_config("do_ssh", "0" if enabled else "1", timeout=12)
            ssh = _ssh_status()
            failed = applied is None or not ssh or ssh["enabled"] != enabled or ssh["active"] != enabled

    return {
        "status": "ready",
        "hostname": hostname,
        "active_hostname": socket.gethostname(),
        "addresses": _ip_addresses(),
        "timezone": _read_timezone(),
        "ssh": ssh,
        "change_failed": failed,
    }


def _read_timezone() -> str | None:
    return _command_output("/usr/bin/timedatectl", "show", "--property=Timezone", "--value") or None


def _assignment(path: str, key: str) -> str | None:
    try:
        for line in Path(path).read_text().splitlines():
            name, separator, value = line.partition("=")
            if separator and name.strip() == key:
                return value.strip().strip("'\"") or None
    except OSError:
        pass
    return None


def _canonical_locale(name: str) -> str:
    return re.sub(r"\.utf-?8(?=@|$)", ".UTF-8", name, flags=re.IGNORECASE)


def _read_locale() -> str | None:
    locale = _assignment("/etc/locale.conf", "LANG") or _assignment("/etc/default/locale", "LANG")
    return _canonical_locale(locale) if locale else None


def _read_keyboard() -> str | None:
    return _assignment("/etc/default/keyboard", "XKBLAYOUT")


def _read_wlan_country() -> str | None:
    return _raspi_config("get_wifi_country") or None


def _installed_locales() -> set[str]:
    output = _command_output("/usr/bin/locale", "-a") or ""
    return {_canonical_locale(locale) for locale in output.splitlines()}


def _supported_locales() -> set[str]:
    if not Path("/usr/bin/localedef").is_file():
        return set()
    try:
        rows = Path("/usr/share/i18n/SUPPORTED").read_text().splitlines()
    except OSError:
        return set()
    return {
        row[0] for line in rows if len(row := line.split()) == 2 and row[1] == "UTF-8"
        and re.fullmatch(LOCALISATION_VALUE_PATTERN, row[0]) and "/" not in row[0]
    }


def _enable_locale(value: str) -> bool:
    if value not in _installed_locales():
        base, _, modifier = value.partition("@")
        source = base.split(".", 1)[0] + (f"@{modifier}" if modifier else "")
        output = _command_output("/usr/bin/localedef", "-i", source, "-f", "UTF-8", value, timeout=16)
        if output is None or value not in _installed_locales():
            return False

    try:
        previous = LOCALE_GEN.read_text() if LOCALE_GEN.exists() else ""
        if any(line.split() == [value, "UTF-8"] for line in previous.splitlines()):
            return True
        with LOCALE_GEN.open("a") as entries:
            if previous and not previous.endswith("\n"):
                entries.write("\n")
            entries.write(f"{value} UTF-8\n")
    except OSError as error:
        print(error, file=sys.stderr)
        return False
    return True


def _localisation_choices() -> dict[str, dict[str, str]]:
    zones = (_command_output("/usr/bin/timedatectl", "list-timezones") or "").splitlines()
    locales = _installed_locales() | _supported_locales()

    keyboards = {}
    try:
        _, layouts = Path("/usr/share/X11/xkb/rules/base.lst").read_text().split("! layout\n", 1)
        for line in layouts.split("!", 1)[0].splitlines():
            if line.strip():
                code, label = line.split(maxsplit=1)
                keyboards[code] = label
    except (OSError, ValueError):
        pass
    if _read_keyboard() is None:
        keyboards = {}

    countries = {}
    if Path("/usr/sbin/iw").is_file():
        try:
            # Use the same regulatory database and ISO country intersection as raspi-config.
            regulatory_codes = set(re.findall(rb"[A-Z]{2}", Path("/lib/firmware/regulatory.db").read_bytes()))
            for line in Path("/usr/share/zoneinfo/iso3166.tab").read_text().splitlines():
                if line and not line.startswith("#"):
                    code, label = line.split("\t", 1)
                    if code.encode() in regulatory_codes:
                        countries[code] = label
        except (OSError, ValueError):
            pass

    return {
        "timezone": {zone: zone for zone in zones},
        "locale": {name: name for name in sorted(locales)},
        "keyboard": keyboards,
        "wlan_country": countries,
    }


def _apply_localisation(field: str, value: str) -> bool:
    match field:
        case "timezone":
            output = _command_output("/usr/bin/timedatectl", "--no-ask-password", "set-timezone", value)
        case "locale":
            if value in _supported_locales() and not _enable_locale(value):
                return False
            output = _command_output("/usr/bin/localectl", "--no-ask-password", "set-locale", f"LANG={value}")
        case "keyboard":
            output = _raspi_config("do_configure_keyboard", value, timeout=18)
        case "wlan_country":
            output = _raspi_config("do_wifi_country", value, timeout=12)
        case _:
            return False
    return output is not None


def _localisation_settings(request: dict) -> dict:
    readers = {
        "timezone": _read_timezone,
        "locale": _read_locale,
        "keyboard": _read_keyboard,
        "wlan_country": _read_wlan_country,
    }
    choices = _localisation_choices()
    current = {key: read() for key, read in readers.items()}
    failed = False
    if "setting" in request:
        field, value = request["setting"], request["value"]
        if value not in choices[field]:
            failed = True
        elif current[field] != value:
            applied = _apply_localisation(field, value)
            current[field] = readers[field]()
            failed = not applied or current[field] != value

    return {"status": "ready", "settings": current, "choices": choices, "change_failed": failed}


def _valid_localisation_request(request: dict) -> bool:
    return request.keys() == {"localisation"} or (
        request.keys() == {"localisation", "setting", "value"}
        and request["setting"] in LOCALISATION_FIELDS
        and isinstance(request["value"], str)
        and re.fullmatch(LOCALISATION_VALUE_PATTERN, request["value"]) is not None
    )


def _schedule_reboot() -> dict:
    try:
        result = subprocess.run(
            [
                "/usr/bin/systemd-run", "--quiet", "--on-active=5s",
                "--unit=pinpilot-requested-reboot", "/usr/bin/systemctl", "--no-block", "reboot",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            timeout=4,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return {"status": "reboot_failed"}
    return {"status": "scheduled" if result.returncode == 0 else "reboot_failed"}


def handle_request(request: object) -> dict:
    if not isinstance(request, dict):
        return {"status": "invalid_request"}
    reboot = request.keys() == {"reboot"} and request["reboot"] is True
    system = request.get("system") is True
    localisation = request.get("localisation") is True
    if system and not _valid_system_request(request):
        return {"status": "invalid_request"}
    if localisation and not _valid_localisation_request(request):
        return {"status": "invalid_request"}
    if request and not (reboot or system or localisation) and (
        request.keys() != {"interface", "enabled"}
        or request["interface"] not in INTERFACES
        or type(request["enabled"]) is not bool
    ):
        return {"status": "invalid_request"}

    if not BOARD_MODEL.is_file() or not BOARD_MODEL.read_bytes().startswith(b"Raspberry Pi "):
        return {"status": "unsupported"}
    if not RASPI_CONFIG.is_file():
        return {"status": "unsupported"}

    # Separate systemd instances share this root-owned directory until reboot.
    # Serialize reads and writes so each request sees a consistent configuration.
    reboot_marker = RUNTIME_DIR / "reboot-pending"
    with (RUNTIME_DIR / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {"status": "busy"}

        if reboot:
            return _schedule_reboot()
        if system:
            return _system_settings(request)
        if localisation:
            return _localisation_settings(request)

        interfaces = {interface: _read_interface(interface) for interface in INTERFACES}
        failed = False
        if request:
            interface, enabled = request["interface"], request["enabled"]
            if interfaces[interface] is None:
                failed = True
            elif interfaces[interface] != enabled:
                # raspi-config can write boot files before a later step fails.
                reboot_marker.touch()
                applied = _apply_change(interface, enabled)
                interfaces[interface] = _read_interface(interface)
                failed = not applied or interfaces[interface] != enabled

        return {
            "status": "ready",
            "interfaces": interfaces,
            "reboot_pending": reboot_marker.exists(),
            "change_failed": failed,
        }


if __name__ == "__main__":
    try:
        line = sys.stdin.buffer.readline(MESSAGE_LIMIT)
        request = json.loads(line) if line.endswith(b"\n") else None
    except ValueError:
        request = None
    print(json.dumps(handle_request(request)), flush=True)
