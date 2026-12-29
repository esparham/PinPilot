"""Verify the device binding and the Pico loader without physical GPIO."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import main as application
from backend.devices.hardware import HardwareManager
from backend.plugins import development, v2
from backend.plugins.hardware_interfaces.pico_interface import extensions
from backend.plugins.hardware_interfaces.pico_interface.firmware import MAIN
from backend.runtime import service
from backend.security.auth import require_user
from backend.tests.plugins.fixtures import registered_package


CAPABILITY = "pico-test.pulse"
EXTENSION_ID = "pico-test/signal"
SOURCE = f"def handlers(context):\n    return {{{CAPABILITY!r}: lambda numbers, values: values}}\n"


class PicoExtensionTests(unittest.TestCase):
    def package(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / "pico").mkdir()
        (root / "pico/signal.py").write_text(SOURCE)
        (root / "plugin.py").write_text(
            "def open_device(kind, options, context):\n"
            "    return Driver(context)\n\n"
            "class Driver:\n"
            "    def __init__(self, context):\n"
            "        self.context = context\n\n"
            "    def run(self, action, inputs):\n"
            f"        assert {CAPABILITY!r} in self.context.terminal_capabilities['OUT']\n"
            f"        self.context.access({CAPABILITY!r}, {{'OUT': True}})\n"
        )
        manifest = {
            "protocol": 2, "plugin_id": "pico-test", "name": "Pico test", "version": "1.0.0", "entry": "plugin.py",
            "pico_extensions": [{
                "id": "signal", "file": "signal.py", "version": "1.0.0", "loader_api": 1,
                "boards": ["pico_wired_interface"], "capabilities": {CAPABILITY: ["GP2"]},
            }],
            "devices": [{
                "kind": "pico_test", "name": "Pico test", "category": "hardware",
                "terminals": [{"id": "OUT", "label": "Output", "capability": CAPABILITY}],
                "actions": [{"name": "pulse", "label": "Pulse"}],
            }],
        }
        (root / "plugin.json").write_text(json.dumps(manifest))
        return root

    def copied_package(self, package):
        draft = development.copy_package(package)
        files = development.DraftFiles.model_validate(draft).files
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        return v2.stage(root, development.validate(files, export=True))

    def test_api_install_and_dispatch_use_the_package_declaration(self):
        root = self.package()
        self.enterContext(registered_package(root))
        copied = self.copied_package(v2.Package(root))
        self.enterContext(registered_package(copied.root))
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict("os.environ", {"PINPILOT_DB_PATH": str(Path(folder) / "pinpilot.db")}))
        manager = HardwareManager("mock")
        self.enterContext(patch.object(service, "manager", manager))
        self.enterContext(patch.dict(application.api.dependency_overrides, {require_user: lambda: "test"}))
        client = self.enterContext(TestClient(application.api))
        pico = client.post("/api/devices", json={"name": "Pico", "kind": "pico_wired_interface"})
        self.assertEqual(pico.status_code, 201, pico.text)
        board = pico.json()["id"]
        endpoint = f"/api/devices/{board}/pico-extensions"
        query = {"kind": "pico_test"}
        self.assertEqual(client.get(endpoint, params=query).json(), {"extensions": {EXTENSION_ID: "install_required"}})
        self.assertEqual(client.post(endpoint, params={**query, "extension_id": "other"}).status_code, 409)
        result = client.post(endpoint, params={**query, "extension_id": EXTENSION_ID})
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json(), {"status": "current"})
        self.assertEqual(client.get(endpoint, params=query).json(), {"extensions": {EXTENSION_ID: "current"}})
        body = {"kind": "pico_test", "name": "Pulse",
                "connection": {"interface_id": board, "terminals": {"OUT": "GP3"}}}
        self.assertGreaterEqual(client.post("/api/devices", json=body).status_code, 400)
        body["connection"]["terminals"]["OUT"] = "GP2"
        device = client.post("/api/devices", json=body)
        self.assertEqual(device.status_code, 201, device.text)
        conflict = client.post("/api/devices", json={**body, "name": "Second pulse"})
        self.assertIn("already assigned", conflict.json()["detail"])
        action = client.post(f"/api/devices/{device.json()['id']}/actions", json={"action": "pulse", "parameters": {}})
        self.assertEqual(action.status_code, 200, action.text)

        deleted = client.delete(f"/api/devices/{device.json()['id']}")
        self.assertLess(deleted.status_code, 300, deleted.text)
        copied_kind, = copied.devices
        copy_query = {"kind": copied_kind, "extension_id": copied.pico_extensions["signal"]["id"]}
        result = client.post(endpoint, params=copy_query)
        self.assertEqual(result.status_code, 200, result.text)
        device = client.post("/api/devices", json={**body, "kind": copied_kind})
        self.assertEqual(device.status_code, 201, device.text)
        action = client.post(f"/api/devices/{device.json()['id']}/actions", json={"action": "pulse", "parameters": {}})
        self.assertEqual(action.status_code, 200, action.text)

    def test_loader_dispatches_matching_revision_and_recovers_failed_candidate(self):
        package = v2.Package(self.package())
        extension = package.pico_extensions["signal"]
        self.assertNotIn("source", package.contract("pico_test").public_dict()["pico_extensions"][0])
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        metadata = {key: extension[key] for key in ("id", "loader_api", "version", "revision", "capabilities")}
        slot = extension["slot"]
        (root / f"{slot}.bak").write_text("# " + json.dumps(metadata) + "\n" + SOURCE)
        (root / f"{slot}.py").write_text("# " + json.dumps(metadata) + "\nraise ValueError('bad module')\n")
        self.mock_machine()
        scope = self.firmware(root)
        exchange = scope["exchange"]
        hello = exchange("hello", {})
        self.assertIn(slot, hello["extension_errors"])
        self.assertEqual(hello["extensions"][EXTENSION_ID]["revision"], extension["revision"])
        self.assertEqual(exchange(CAPABILITY, {"GP2": True}, extension["revision"]), {"GP2": True})
        with self.assertRaisesRegex(ValueError, "version"):
            exchange(CAPABILITY, {"GP2": True}, "old")
        with self.assertRaisesRegex(ValueError, "endpoint"):
            exchange(CAPABILITY, {"GP3": True}, extension["revision"])


    def firmware(self, root):
        scope = {}
        firmware = MAIN.read_text().split("extension_errors = load_extensions()", 1)[0]
        exec(compile(firmware, str(MAIN), "exec"), scope)
        scope["EXTENSION_DIRECTORY"] = str(root)
        scope["extension_errors"] = scope["load_extensions"]() or {}
        return scope

    def mock_machine(self):
        machine = ModuleType("machine")
        for name in ("ADC", "PWM", "SoftI2C", "SoftSPI", "UART", "disable_irq", "enable_irq", "time_pulse_us"):
            setattr(machine, name, None)

        class Pin:
            OUT = "out"

            def __init__(self, name, *_args, **_kwargs):
                if name == "LED":
                    raise ValueError("No LED in tests")

        machine.Pin = Pin
        settings = SimpleNamespace(BOARD_ID="test", TRANSPORT="usb")
        self.enterContext(patch.dict(sys.modules, {"machine": machine, "settings": settings}))

        self.enterContext(patch.object(sys, "path", sys.path.copy()))
        self.enterContext(patch.object(sys, "dont_write_bytecode", True))

    def dependency_package(self):
        package = self.package()
        manifest_path = package / "plugin.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["pico_extensions"][0]["dependencies"] = ["helpers/__init__.py", "helpers/timing.py"]
        manifest_path.write_text(json.dumps(manifest))
        (package / "pico/signal.py").write_text(
            "from .helpers import value\n"
            f"def handlers(context):\n    return {{{CAPABILITY!r}: lambda numbers, values: value}}\n"
        )
        (package / "pico/helpers").mkdir()
        (package / "pico/helpers/__init__.py").write_text("from .timing import value\n")
        return package

    def test_copy_registers_a_legacy_pico_handler_under_the_new_plugin_id(self):
        package = self.package()
        manifest_path = package / "plugin.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["plugin_id"] = "pinpilot-neopixel"
        manifest_path.write_text(json.dumps(manifest).replace(CAPABILITY, "addressable_led_write"))
        (package / "pico/signal.py").write_text(SOURCE.replace(CAPABILITY, "addressable_led_write"))

        original = v2.Package(package)
        copied = self.copied_package(self.copied_package(original))
        extension = copied.pico_extensions["signal"]
        capability = f"{copied.id}.addressable_led_write"
        self.assertEqual(extension["runtime_capabilities"], {capability: "addressable_led_write"})
        self.assertEqual(extension["source"], original.pico_extensions["signal"]["source"])
        self.assertEqual(next(iter(copied.devices.values()))["terminals"][0]["capability"], capability)

        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        descriptor, _ = extensions.make_upload(root, extension)
        descriptor.rename(root / f"{extension['slot']}.py")
        self.mock_machine()
        scope = self.firmware(root)
        self.assertIn("addressable_led_write", scope["exchange"]("hello", {})["capabilities"])
        self.assertEqual(scope["exchange"](capability, {"GP2": True}, extension["revision"]), {"GP2": True})

    def test_dependency_paths_are_validated(self):
        package = self.dependency_package()
        helper = package / "pico/helpers/timing.py"
        with self.assertRaisesRegex(ValueError, "Missing Pico extension file"):
            v2.Package(package)
        helper.write_text("value = 1\n")
        (package / "pico/helpers/__init__.py").write_text("")
        self.assertEqual(v2.Package(package).pico_extensions["signal"]["dependencies"]["helpers/__init__.py"], "")
        manifest = json.loads((package / "plugin.json").read_text())
        manifest["pico_extensions"][0]["dependencies"] = ["../plugin.py"]
        (package / "plugin.json").write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "dependency path"):
            v2.Package(package)

    def test_usb_upload_updates_dependencies_and_rolls_back_the_previous_bundle(self):
        package = self.dependency_package()
        helper = package / "pico/helpers/timing.py"
        root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "pinpilot_extensions"
        self.mock_machine()
        self.enterContext(patch.object(extensions, "DIRECTORY", str(root)))
        self.enterContext(patch("backend.plugins.hardware_interfaces.pico_interface.extensions.time.sleep"))
        scope = self.firmware(root)
        interrupted = False

        def mp(command, **kwargs):
            nonlocal scope
            args = iter(command[6:])
            for operation in args:
                if operation == "exec":
                    exec(next(args), {})
                elif operation == "fs":
                    self.assertEqual(next(args), "cp")
                    source = next(args)
                    if source == "-r":
                        source = Path(next(args))
                        target = Path(next(args)[1:]) / source.name
                        if interrupted:
                            target.mkdir()
                            raise subprocess.CalledProcessError(1, command)
                        shutil.copytree(source, target)
                    else:
                        shutil.copyfile(source, next(args)[1:])
                elif operation == "reset":
                    scope = self.firmware(root)
                else:
                    self.assertEqual(operation, "+")

        self.enterContext(patch("backend.plugins.hardware_interfaces.pico_interface.extensions.subprocess.run", side_effect=mp))
        pico = SimpleNamespace(
            options={"transport": "serial", "board_id": "test"},
            close=lambda: None, firmware_usb_port=lambda: "/dev/test",
            transfer=lambda capability, values: scope["exchange"](capability, values),
        )

        def spec():
            return v2.Package(package).pico_extensions["signal"]

        helper.write_text("value = 1\n")
        first = spec()
        self.assertEqual(extensions.install(pico, first), "current")
        public = v2.Package(package).contract("pico_test").pico_extensions[0]
        self.assertNotIn("dependencies", public)
        self.assertEqual(public["revision"], first["revision"])

        helper.write_text("value = 2\n")
        second = spec()
        self.assertNotEqual(first["revision"], second["revision"])
        interrupted = True
        with self.assertRaisesRegex(ValueError, "upload failed"):
            extensions.install(pico, second)
        self.assertEqual(scope["exchange"](CAPABILITY, {"GP2": True}, first["revision"]), 1)

        interrupted = False
        self.assertEqual(extensions.install(pico, second), "current")
        self.assertEqual(scope["exchange"](CAPABILITY, {"GP2": True}, second["revision"]), 2)

        helper.write_text("raise ValueError('bad dependency')\n")
        with self.assertRaisesRegex(ValueError, "rolled back"):
            extensions.install(pico, spec())
        self.assertEqual(scope["exchange"](CAPABILITY, {"GP2": True}, second["revision"]), 2)
        self.assertEqual(len([path for path in root.iterdir() if path.is_dir()]), 1)
