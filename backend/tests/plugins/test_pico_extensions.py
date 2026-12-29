"""Verify the device binding and the Pico loader without physical GPIO."""

import json
from pathlib import Path
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch
import sys

from fastapi.testclient import TestClient

from backend import main as application
from backend.devices.hardware import HardwareManager
from backend.plugins import v2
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

    def test_api_install_and_dispatch_use_the_package_declaration(self):
        root = self.package()
        self.enterContext(registered_package(root))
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

    def test_loader_dispatches_matching_revision_and_recovers_failed_candidate(self):
        package = v2.Package(self.package())
        extension = package.pico_extensions["signal"]
        self.assertNotIn("source", package.contract("pico_test").public_dict()["pico_extensions"][0])
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        metadata = {key: extension[key] for key in ("id", "loader_api", "version", "revision", "capabilities")}
        slot = extension["slot"]
        (root / f"{slot}.bak").write_text("# " + json.dumps(metadata) + "\n" + SOURCE)
        (root / f"{slot}.py").write_text("# " + json.dumps(metadata) + "\nraise ValueError('bad module')\n")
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
        scope = {}
        firmware = MAIN.read_text().split("extension_errors = load_extensions()", 1)[0]
        exec(compile(firmware, str(MAIN), "exec"), scope)
        scope["EXTENSION_DIRECTORY"] = str(root)
        scope["extension_errors"] = scope["load_extensions"]()
        exchange = scope["exchange"]
        hello = exchange("hello", {})
        self.assertIn(slot, hello["extension_errors"])
        self.assertEqual(hello["extensions"][EXTENSION_ID]["revision"], extension["revision"])
        self.assertEqual(exchange(CAPABILITY, {"GP2": True}, extension["revision"]), {"GP2": True})
        with self.assertRaisesRegex(ValueError, "version"):
            exchange(CAPABILITY, {"GP2": True}, "old")
        with self.assertRaisesRegex(ValueError, "endpoint"):
            exchange(CAPABILITY, {"GP3": True}, extension["revision"])
