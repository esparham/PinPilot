"""Install a package extension over the Pico's MicroPython USB connection."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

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


def make_upload(directory, spec):
    metadata = {key: spec[key] for key in ("id", "version", "loader_api", "capabilities", "revision")}
    source = spec["source"]
    dependencies = spec.get("dependencies", {})
    if dependencies:
        bundle = f"_pp_{spec['slot']}_{uuid4().hex[:12]}"
        metadata["bundle"] = bundle
        for file, contents in {**dependencies, "__init__.py": source}.items():
            target = directory / "bundle" / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(contents.encode())
        # The existing loader executes the shim just like any single-file extension.
        # Each upload has its own import namespace, including when a backup loads.
        source = (
            "import sys\n"
            f"if {DIRECTORY!r} not in sys.path:\n sys.path.append({DIRECTORY!r})\n"
            f"handlers = __import__({bundle!r}).handlers\n"
        )
    if runtime := spec.get("runtime_capabilities"):
        names = {original: wire for wire, original in runtime.items()}
        source += (
            "\n_pinpilot_handlers = handlers\n"
            "def handlers(context):\n"
            f" names = {names!r}\n"
            " return {names.get(name, name): handler for name, handler in _pinpilot_handlers(context).items()}\n"
        )
    descriptor = directory / "extension.py"
    descriptor.write_bytes(("# " + json.dumps(metadata) + "\n" + source).encode())
    return descriptor, metadata.get("bundle")


def cleanup_script(slot):
    """Delete an interrupted upload and bundles outside the active and backup slots."""
    return (
        "import json, os\n"
        f"directory = {DIRECTORY!r}\n"
        f"slot = {slot!r}\n"
        "def remove_tree(path):\n"
        " for name in os.listdir(path):\n"
        "  child = path + '/' + name\n"
        "  if os.stat(child)[0] & 0x4000:\n"
        "   remove_tree(child)\n"
        "  else:\n"
        "   os.remove(child)\n"
        " os.rmdir(path)\n"
        "def prune_bundles():\n"
        " keep = set()\n"
        " for suffix in ('.py', '.bak'):\n"
        "  try:\n"
        "   with open(directory + '/' + slot + suffix) as f:\n"
        "    descriptor = json.loads(f.readline()[2:])\n"
        "    if isinstance(descriptor, dict):\n"
        "     keep.add(descriptor.get('bundle'))\n"
        "  except (OSError, ValueError):\n"
        "   pass\n"
        " for name in os.listdir(directory):\n"
        "  if name == slot + '.bundle-next' or (name.startswith('_pp_' + slot + '_') and name not in keep):\n"
        "   remove_tree(directory + '/' + name)\n"
        "prune_bundles()\n"
    )


def install(pico, spec):
    started = time.monotonic()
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
        local = Path(directory)
        descriptor, bundle = make_upload(local, spec)
        stage = base + ".bundle-next"
        cleanup = cleanup_script(spec["slot"])

        def mp(*args, timeout=12):
            subprocess.run([sys.executable, "-m", "mpremote", "connect", path, "resume", *args],
                           env={**os.environ, "XDG_CONFIG_HOME": directory}, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=timeout)

        prepare = identity + (
            "import os\n"
            f"try:\n os.mkdir({DIRECTORY!r})\nexcept OSError:\n pass\n"
            f"files = os.listdir({DIRECTORY!r})\n"
            "assert len({n.split('.')[0] for n in files if n.endswith('.py') or n.endswith('.bak')}"
            f" | {{{spec['slot']!r}}}) <= 8\n"
        )
        prepare += cleanup
        installed = hello.get("extensions", {}).get(spec["id"], {})
        previous = None if installed.get("fallback") else installed.get("revision")
        # A failed candidate can coexist with a working backup from the prior boot.
        promote = (
            "import json, os\n"
            f"if {spec['slot'] + '.py'!r} in os.listdir({DIRECTORY!r}):\n"
            " try:\n"
            f"  with open({base + '.py'!r}) as f:\n"
            "   header = json.loads(f.readline()[2:])\n"
            "   revision = header.get('revision') if isinstance(header, dict) else None\n"
            " except (OSError, ValueError):\n"
            "  revision = None\n"
            f" if revision and revision == {previous!r}:\n"
            f"  os.rename({base + '.py'!r}, {base + '.bak'!r})\n"
            f"os.rename({base + '.next'!r}, {base + '.py'!r})"
        )
        upload = []
        if bundle:
            prepare += f"os.mkdir({stage!r})\n"
            upload = ["fs", "cp", "-r", str(local / "bundle"), ":" + stage, "+"]
            promote = f"import os\nos.rename({(stage + '/bundle')!r}, {(DIRECTORY + '/' + bundle)!r})\n" + promote
        try:
            mp("exec", prepare, "+", *upload, "fs", "cp", str(descriptor), ":" + base + ".next",
               "+", "exec", promote + "\n" + cleanup, "reset", timeout=24 if bundle else 12)
        except (OSError, subprocess.SubprocessError):
            raise ValueError("Pico extension upload failed. Check USB access and the Pico board ID.") from None

        deadline = min(time.monotonic() + 16, started + 36)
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
            mp("exec", rollback + "\n" + cleanup, "reset")
        except (OSError, subprocess.SubprocessError):
            raise ValueError("Pico extension could not be verified or rolled back over USB.") from None
        raise ValueError("Pico extension could not be verified. The change was rolled back.")
