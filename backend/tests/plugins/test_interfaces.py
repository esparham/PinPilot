import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from backend.plugins import development
from backend.plugins.v2 import Package

from backend.devices.hardware import HardwareManager
from backend.plugins.v2 import KINDS
from backend.tests.plugins.fixtures import registered_package


INTERFACE = Path(__file__).parent / "fixtures/output_interface"


class HardwareInterfaceTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(registered_package(INTERFACE))
        self.manager = HardwareManager("mock")
        for kind in ("led", "analog_input"):
            if kind in KINDS:
                self.addCleanup(KINDS[kind].close)
        self.addCleanup(self.manager.close)

    def test_interface_events_reach_host_with_action_context(self):
        from backend.plugins.core.state import ACTION_TRACE, DRAFT_ACTION

        hardware = self.manager
        events = Mock()
        hardware.add_device("register", "fixture_output_interface", {"pins": [22]},
                            on_event=lambda name: lambda payload=None, **context: events(name, payload, context))
        hardware.add_device("led", "led", {"connection": {"interface_id": "register", "terminals": {"SIGNAL": "Q0"}}})
        events.reset_mock()
        trace = ACTION_TRACE.set(("chain", ("workflow",)))
        draft = DRAFT_ACTION.set(True)
        try:
            hardware.execute_action("led", "on")
            hardware.execute_action("led", "on")
        finally:
            DRAFT_ACTION.reset(draft)
            ACTION_TRACE.reset(trace)
        events.assert_called_once_with("output_changed", {"pin": "Q0", "previous": False, "value": True},
                                       {"_pinpilot_trace": ("chain", ("workflow",)), "_pinpilot_draft": True})

    def test_interface_event_runs_a_published_workflow(self):
        import asyncio
        from fastapi import BackgroundTasks
        from backend.automation.models import Draft, Publish
        from backend.automation.workflows import Workflows
        from backend.storage.db import connect, initialize_database

        hardware = self.manager
        events = []
        hardware.add_device("register", "fixture_output_interface", {"pins": [22]},
                            on_event=lambda name: lambda payload=None, **_: events.append((name, payload)))
        hardware.add_device("led", "led", {"connection": {"interface_id": "register", "terminals": {"SIGNAL": "Q0"}}})
        hardware.add_device("other", "led", {"connection": {"interface_id": "register", "terminals": {"SIGNAL": "Q1"}}})
        workflows = Workflows(hardware.definition, None, Mock())
        draft = Draft.model_validate({"name": "Register event", "steps": [
            {"id": "start", "kind": "trigger", "device_id": "register", "capability": "output_changed"},
            {"id": "gate", "kind": "if", "after": "start", "comparison": "eq",
             "inputs": {"left": {"$ref": {"step": "start", "path": ["payload", "pin"]}}, "right": "Q0"}},
            {"id": "finish", "kind": "fields", "after": "gate", "route": "true",
             "inputs": {"pin": {"$ref": {"step": "start", "path": ["payload", "pin"]}}}},
        ]})
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")}):
            initialize_database()
            ident = workflows.create(draft)["id"]
            workflows.publish(ident, Publish(revision=1), BackgroundTasks())
            events.clear()
            hardware.execute_action("led", "on")
            self.assertEqual(len(events), 1)
            name, payload = events[0]
            with connect() as db:
                rows = workflows.triggered(db, "register", name)
            asyncio.run(workflows.dispatch(rows, payload, "event-chain", ()))
            runs = workflows.runs(ident, 10)
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]["status"], "succeeded")
            self.assertEqual(runs[0]["steps"]["finish"]["output"]["result"], {"pin": "Q0"})
            events.clear()
            hardware.execute_action("other", "on")
            name, payload = events[0]
            asyncio.run(workflows.dispatch(rows, payload, "second-event-chain", ()))
            runs = workflows.runs(ident, 10)
            self.assertEqual(len(runs), 2)
            self.assertEqual(runs[0]["steps"]["finish"]["status"], "skipped")

    def test_third_party_interface_draft_exercises_and_exports_driver(self):
        files = {
            "plugin.json": (INTERFACE / "plugin.json").read_text(),
            "plugin.py": (INTERFACE / "plugin.py").read_text(),
        }
        draft = development.DraftTest(files=files, kind="fixture_output_interface", pins=[22],
                                      operation="exchange", capability="digital_write", parameters={"Q0": True})
        result = development.run_test(draft, self.manager.board)
        self.assertIsNone(result["error"])
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), files)
            self.assertIsInstance(package, Package)
            self.manager.add_device("third_party", "fixture_output_interface", {"pins": [22]}, package=package)
            self.assertTrue(self.manager.definition("third_party").public_dict()["hardware_interface"]["pin_state"])
            self.assertEqual(self.manager.pin_states("third_party"), {
                "status": "ready", "source": "commanded", "simulated": True,
                "pins": {f"Q{i}": {"level": False} for i in range(3)},
            })
            # A third-party GPIO Zero worker also contributes its already-open Pi pins.
            self.assertEqual(self.manager.pin_states()["pins"]["22"], {"level": True, "source": "commanded"})
            self.manager.remove("third_party")
            package.close()

    def test_third_party_interface_automatically_tracks_standard_transactions(self):
        manifest = json.loads((INTERFACE / "plugin.json").read_text())
        manifest["plugin_id"] = "legacy-interface"
        device = manifest["devices"][0]
        device["kind"] = "legacy_interface"
        device["hardware_interface"].pop("pin_state")
        device["hardware_interface"]["endpoints"] = [
            {"id": "switch", "pin": "Q0", "capabilities": ["digital_write"]},
            {"id": "sample", "pin": "Q1", "capabilities": ["analog_read"]},
            {"id": "dim", "pin": "Q2", "capabilities": ["digital_write", "pwm_write"]},
        ]
        files = {"plugin.json": json.dumps(manifest), "plugin.py": """
class LegacyInterface:
    def exchange(self, capability, values):
        if capability == 'analog_read':
            return {key: 0.25 for key in values}
        if capability == 'digital_write' and values.get('switch') is False:
            if getattr(self, 'switched_on', False):
                raise ValueError('write interrupted')
        if values.get('switch') is True:
            self.switched_on = True

def open_device(kind, options, context):
    return LegacyInterface()
"""}
        hardware = self.manager
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), files)
            try:
                hardware.add_device("legacy", "legacy_interface", {"pins": [22]}, package=package)
                self.assertEqual(hardware.pin_states("legacy")["pins"], {})
                for name, kind, endpoint in (("indicator", "led", "switch"), ("meter", "analog_input", "sample"),
                                              ("dimmer", "led", "dim")):
                    hardware.add_device(name, kind, {"connection": {
                        "interface_id": "legacy", "terminals": {"OUT" if kind == "analog_input" else "SIGNAL": endpoint},
                    }})
                hardware.execute_action("indicator", "on")
                hardware.execute_action("meter", "read")
                hardware.execute_action("dimmer", "set_brightness", {"brightness": 0.5})
                self.assertEqual(hardware.pin_states("legacy")["pins"], {
                    "Q0": {"level": True, "source": "commanded"},
                    "Q1": {"normalized_value": 0.25, "source": "cached"},
                    "Q2": {"duty_cycle": 0.5, "source": "commanded"},
                })
                with self.assertRaisesRegex(ValueError, "write interrupted"):
                    hardware.execute_action("indicator", "off")
                self.assertNotIn("Q0", hardware.pin_states("legacy")["pins"])
                with patch.dict(hardware._devices["legacy"]["object"].status, {"available": False}):
                    self.assertEqual(hardware.pin_states("legacy")["status"], "unavailable")
                self.assertEqual(hardware.pin_states("legacy")["pins"], {})
            finally:
                for name in ("dimmer", "meter", "indicator", "legacy"):
                    if name in hardware._devices:
                        hardware.remove(name)
                package.close()

    def test_manifest_declares_pin_snapshot_support(self):
        manifest = json.loads((INTERFACE / "plugin.json").read_text())
        manifest["plugin_id"] = "manifest-pin-monitor"
        device = manifest["devices"][0]
        device["kind"] = "manifest_pin_monitor"
        interface = device["hardware_interface"]
        source = """
class Provider:
    def exchange(self, capability, values):
        pass

def open_device(kind, options, context):
    return Provider()
"""
        interface["pin_state"] = "true"
        with tempfile.TemporaryDirectory() as path, self.assertRaisesRegex(ValueError, "pin_state: expected a boolean"):
            development.stage(Path(path), {"plugin.json": json.dumps(manifest), "plugin.py": source})

        interface["pin_state"] = True
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), {"plugin.json": json.dumps(manifest), "plugin.py": source})
            try:
                with self.assertRaisesRegex(ValueError, r"pin_state requires read_pin_states\(\)"):
                    self.manager.add_device("provider", device["kind"], {"pins": [22]}, package=package)
            finally:
                package.close()

        interface["pin_state"] = False
        source = source.replace("    def exchange", "    def read_pin_states(self):\n        raise ValueError('snapshot disabled')\n\n    def exchange")
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), {"plugin.json": json.dumps(manifest), "plugin.py": source})
            try:
                self.manager.add_device("provider", device["kind"], {"pins": [22]}, package=package)
                self.assertEqual(self.manager.pin_states("provider"), {"pins": {}, "status": "ready", "simulated": True})
                self.manager.remove("provider")
            finally:
                package.close()
