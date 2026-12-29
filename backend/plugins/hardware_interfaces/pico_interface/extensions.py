"""Install a package extension over the Pico's MicroPython USB connection."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from backend.plugins.core.pico_extensions import LEGACY_CAPABILITY

DIRECTORY = "/pinpilot_extensions"
API = 1


def extension_status(hello, spec):
    capabilities = set(spec["capabilities"])
    installed = hello.get("extensions", {}).get(spec["id"])
    if installed and installed.get("revision") == spec["revision"] and capabilities.issubset(hello["capabilities"]):
        return "current"
    if not installed and capabilities == {LEGACY_CAPABILITY} and LEGACY_CAPABILITY in hello.get("capabilities", []):
        return "builtin"
    if hello.get("extension_api") != spec["loader_api"]:
        return "firmware_required"
    return "failed" if spec["slot"] in hello.get("extension_errors", {}) else "install_required"


def install(pico, spec):
    hello = pico.transfer("hello", {})
    state = extension_status(hello, spec)
    if state in {"current", "builtin"}:
        return state
    if state == "firmware_required":
        raise ValueError("Update the Pico firmware before installing its extension")
    path = pico.firmware_usb_port()
    base = f"{DIRECTORY}/{spec['slot']}"
    settings_transport = "usb" if pico.options["transport"] == "serial" else pico.options["transport"]
    identity = (f"from settings import BOARD_ID, TRANSPORT\n"
                f"assert (BOARD_ID, TRANSPORT) == {(pico.options['board_id'], settings_transport)!r}\n")
    pico.close()
    with tempfile.TemporaryDirectory(prefix="pinpilot-pico-extension-") as directory:
        source = Path(directory) / "extension.py"
        metadata = {key: spec[key] for key in ("id", "version", "loader_api", "capabilities", "revision")}
        source.write_text("# " + json.dumps(metadata) + "\n" + spec["source"], encoding="utf-8")

        def mp(*args):
            subprocess.run([sys.executable, "-m", "mpremote", "connect", path, "resume", *args],
                           env={**os.environ, "XDG_CONFIG_HOME": directory}, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=12)

        prepare = identity + (
            "import os\n"
            f"if 'pinpilot_extensions' not in os.listdir('/'):\n os.mkdir({DIRECTORY!r})\n"
            f"files = os.listdir({DIRECTORY!r})\n"
            "assert len({n.split('.')[0] for n in files if n.endswith('.py') or n.endswith('.bak')}"
            f" | {{{spec['slot']!r}}}) <= 8\n"
        )
        installed = hello.get("extensions", {}).get(spec["id"], {})
        previous = None if installed.get("fallback") else installed.get("revision")
        # A failed candidate can coexist with a working backup from the prior boot.
        promote = (
            "import json, os\n"
            f"if {spec['slot'] + '.py'!r} in os.listdir({DIRECTORY!r}):\n"
            " try:\n"
            f"  with open({base + '.py'!r}) as f:\n"
            "   revision = json.loads(f.readline()[2:]).get('revision')\n"
            " except (OSError, ValueError):\n"
            "  revision = None\n"
            f" if revision and revision == {previous!r}:\n"
            f"  os.rename({base + '.py'!r}, {base + '.bak'!r})\n"
            f"os.rename({base + '.next'!r}, {base + '.py'!r})"
        )
        try:
            mp("exec", prepare, "+", "fs", "cp", str(source), ":" + base + ".next",
               "+", "exec", promote, "reset")
        except (OSError, subprocess.SubprocessError):
            raise ValueError("Pico extension upload failed. Check USB access and the Pico board ID.") from None

        deadline = time.monotonic() + 16
        time.sleep(1)
        while time.monotonic() < deadline:
            try:
                hello = pico.transfer("hello", {})
            except (OSError, ValueError):
                time.sleep(.5)
                continue
            if extension_status(hello, spec) == "current":
                return "current"
            break

        pico.close()
        rollback = identity + (
            "import os\n"
            f"os.remove({base + '.py'!r})\n"
            f"if {spec['slot'] + '.bak'!r} in os.listdir({DIRECTORY!r}):\n"
            f" os.rename({base + '.bak'!r}, {base + '.py'!r})"
        )
        try:
            mp("exec", rollback, "reset")
        except (OSError, subprocess.SubprocessError):
            raise ValueError("Pico extension could not be verified or rolled back over USB.") from None
        raise ValueError("Pico extension could not be verified. The change was rolled back.")
