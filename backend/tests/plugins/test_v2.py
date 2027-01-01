from backend.plugins import load_packages, refresh_plugins, package_directory
"""Integration tests for protocol v2 using local HTTP and mock GPIO."""

import io
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from fastapi.testclient import TestClient

from backend import main as application
from backend.runtime import service as main
from backend.security.auth import require_user
from backend.storage.db import connect, initialize_database
from backend.devices.hardware import HardwareManager
from backend.plugins import v2
from backend.tests.plugins.fixtures import READINGS, registered_package


class PluginV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enterClassContext(registered_package(v2.PROJECT / "docs/examples/gpio_reference"))
        cls.enterClassContext(registered_package(READINGS))

    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.folder = Path(folder)
        self.enterContext(patch.dict(os.environ, {
            "PINPILOT_DB_PATH": str(self.folder / "pinpilot.db"),
            "PINPILOT_PLUGIN_DIR": str(self.folder / "plugins"),
        }))
        self.enterContext(patch.object(main, "manager", HardwareManager("mock")))
        self.enterContext(patch.dict(application.api.dependency_overrides, {require_user: lambda: "test"}))
        self.client = self.enterContext(TestClient(application.api))

    def request(self, method, path, **kwargs):
        response = self.client.request(method, "/api/" + path, **kwargs)
        self.assertLess(response.status_code, 300, response.text)
        return response.json()

    def device(self, kind, **kwargs):
        return self.request("POST", "devices", json={"name": kind, "kind": kind, **kwargs})["id"]

    def publish_workflow(self, source, event, target, action, inputs=None, condition=None):
        steps = [{"id": "trigger", "kind": "trigger", "device_id": source, "capability": event}]
        if condition:
            steps.append({"id": "condition", "kind": "if", "after": "trigger", "comparison": "eq",
                          "inputs": {"left": self.event_value(condition[0]), "right": condition[1]}})
        steps.append({"id": "action", "kind": "action", "after": steps[-1]["id"],
                      "route": "true" if condition else "next", "device_id": target,
                      "capability": action, "inputs": inputs or {}})
        draft = self.request("POST", "workflows", json={"name": f"{event} to {action}", "steps": steps})
        return self.request("POST", f"workflows/{draft['id']}/publish", json={"revision": draft["revision"]})

    @staticmethod
    def event_value(name):
        return {"$ref": {"step": "trigger", "path": ["payload", name]}}

    def action(self, device, action, **parameters):
        return self.request("POST", f"devices/{device}/actions", json={"action": action, "parameters": parameters})

    def wait_for(self, predicate):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(.025)
        self.fail("Automation did not reach the expected state")

    def test_panel_modes_match_device_category(self):
        (self.folder / "plugin.py").write_text("def open_device(kind, options, context): pass\n")
        (self.folder / "web").mkdir()
        (self.folder / "web/panel.html").write_text("<!doctype html><p>Panel</p>")
        for category in ("source", "hardware"):
            for mode in ("setup", "source", "live"):
                with self.subTest(category=category, mode=mode):
                    manifest = {
                        "protocol": 2, "plugin_id": "panel-test", "entry": "plugin.py",
                        "devices": [{"kind": "panel_test", "name": "Panel test", "category": category,
                                     "panels": {mode: "panel.html"}}],
                    }
                    (self.folder / "plugin.json").write_text(json.dumps(manifest))
                    if mode == "setup" or mode == ("source" if category == "source" else "live"):
                        self.assertIn("panel_test", v2.Package(self.folder).devices)
                    else:
                        with self.assertRaisesRegex(ValueError, "Invalid panel"):
                            v2.Package(self.folder)

    def test_single_file_plugins_are_ignored(self):
        plugin_dir = self.folder / "plugins"
        plugin_dir.mkdir()
        (plugin_dir / "plugin_retired.py").write_text("raise RuntimeError('retired plugin was loaded')")
        (plugin_dir / "retired.json").write_text("invalid json")

        refresh_plugins()
        catalog = self.request("GET", "plugins")
        self.assertTrue(catalog["plugins"])
        self.assertEqual(catalog["errors"], [])
        response = self.client.post("/api/plugins", json={"filename": "retired.py", "source": "pass"})
        self.assertEqual(response.status_code, 405)

    def test_workflow_source_copy_keeps_saved_secrets_and_uses_its_own_settings(self):
        source_id = self.device("fixture_readings", options={"mode": "first", "token": "test-token"})
        payload = {"name": "Workflow reading", "kind": "fixture_readings", "copy_source_id": source_id,
                   "options": {"mode": "second"}}
        self.assertEqual(self.client.post("/api/devices", json=payload).status_code, 422)
        copied = self.request("POST", "devices", json={**payload, "workflow_only": True})

        with connect() as db:
            configs = {row["id"]: json.loads(row["config_json"]) for row in db.execute("SELECT id,config_json FROM devices")}
        self.assertEqual(configs[source_id]["options"]["mode"], "first")
        self.assertEqual(configs[copied["id"]]["options"]["mode"], "second")
        self.assertEqual(configs[copied["id"]]["options"]["token"], "test-token")
        self.assertTrue(configs[copied["id"]]["workflow_only"])
        self.assertNotIn("test-token", json.dumps(self.request("GET", "devices")))

    def test_declared_status_and_panel_are_exposed_with_the_action_outputs(self):
        device = self.device("fixture_readings")
        reading = self.action(device, "read")
        definition = reading["definition"]
        names = [entry["output"] for entry in definition["status"]["outputs"]]
        self.assertEqual(names, ["label", "value"])
        self.assertEqual(reading["action_result"], {"label": "ready", "value": 0})
        self.assertEqual([reading["ports"][name] for name in names], ["ready", 0])
        self.assertEqual(main.manager.definition(device).public_dict()["status"], definition["status"])
        for invalid in (
            {"output": "unknown"},
            {"outputs": []},
            {"outputs": ["label", "label"]},
            {"outputs": ["label", "unknown"]},
            {"output": "value", "outputs": names},
        ):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "fixture_readings.status"):
                v2._status_spec(invalid, definition["outputs"], "fixture_readings.status")

        panel = self.client.get(definition["panels"]["source"])
        self.assertEqual(panel.status_code, 200)
        self.assertIn("Fixture readings", panel.text)
        self.assertIn("sandbox allow-scripts", panel.headers["Content-Security-Policy"])

    def test_draft_and_live_workflows_use_samples_from_the_declared_event(self):
        source = self.device("fixture_readings")
        workflow = self.request("POST", "workflows", json={"name": "Show sample", "steps": [
            {"id": "trigger", "kind": "trigger", "device_id": source, "capability": "sample"},
            {"id": "action", "kind": "show", "after": "trigger",
             "inputs": {"value": self.event_value("label")}},
        ]})
        path = f"workflows/{workflow['id']}"
        workflow = self.request("POST", f"{path}/publish", json={"revision": workflow["revision"]})
        draft = {"draft": workflow["draft"], "mode": "through", "step_id": "action"}
        missing = self.request("POST", "workflows/test", json=draft)
        self.assertIn("Capture an event or enter a sample", missing["steps"]["action"]["error"])
        fallback = {**draft, "fallback_sample": {"label": "fallback"}}
        result = self.request("POST", "workflows/test", json=fallback)
        self.assertEqual(result["steps"]["action"]["output"]["result"], "fallback")

        self.action(source, "send", event="sample", label="live")
        self.wait_for(lambda: bool(self.request("GET", f"{path}/runs")))
        runs = self.request("GET", f"{path}/runs")
        self.assertEqual(runs[0]["steps"]["action"]["output"]["result"], "live")
        self.action(source, "send", event="cleared", label="unrelated")
        self.wait_for(lambda: (source, "cleared") in main.workflows.trigger_samples)
        self.client.portal.call(main.dispatch_event, source, "sample", {})
        runs = self.request("GET", f"{path}/runs")
        self.assertEqual(runs[0]["status"], "failed")

        captured = self.request("POST", "workflows/test", json=fallback)
        self.assertEqual(captured["steps"]["action"]["output"]["result"], "live")
        explicit = self.request("POST", "workflows/test", json={**draft, "sample": {"label": "explicit"}})
        self.assertEqual(explicit["steps"]["action"]["output"]["result"], "explicit")

    def test_setup_help_links_to_declared_package_download(self):
        downloads = self.folder / "downloads"
        downloads.mkdir()
        (downloads / "template.txt").write_text("Example device configuration")
        (downloads / "unlisted.txt").touch()
        (self.folder / "plugin.py").touch()
        (self.folder / "plugin.json").write_text(json.dumps({
            "protocol": 2, "plugin_id": "example", "name": "Example", "version": "1",
            "entry": "plugin.py", "downloads": {"configure.txt": "template.txt"},
            "devices": [{
                "kind": "example", "category": "hardware", "name": "Example",
                "setup_help": {
                    "title": {"en": "Configure", "de": "Einrichten"},
                    "description": "Copy this template to the device.",
                    "links": [{"label": "Download template", "download": "configure.txt"}],
                },
            }],
        }))
        package = v2.Package(self.folder)
        help_spec = package.contract("example").public_dict()["setup_help"]
        self.assertEqual(help_spec["title"]["de"], "Einrichten")
        link, = help_spec["links"]
        with patch.dict(v2.PACKAGES, {package.id: package}):
            response = self.client.get(link["url"])
            self.assertEqual(response.text, "Example device configuration")
            self.assertEqual(response.headers["content-disposition"], 'attachment; filename="configure.txt"')
            self.assertEqual(self.client.get("/api/plugin-downloads/example/unlisted.txt").status_code, 404)

    def test_button_file_led_and_failure(self):
        path = self.folder / "enabled.json"
        path.write_text('{"enabled":true}')
        button = self.device("button_v2", pins=[17])
        reader = self.device("file_reader_v2", options={"path": str(path)})
        led = self.device("led_v2", pins=[18])
        self.publish_workflow(button, "pressed", reader, "read")
        self.publish_workflow(reader, "completed_read", led, "set_enabled", {"enabled": self.event_value("enabled")})
        for _ in range(2):
            self.action(led, "set_enabled", enabled=False)
            self.action(button, "simulate", enabled=True)
            self.wait_for(lambda: main.manager.describe(led)["value"] is True)
            self.action(button, "simulate", enabled=False)
        self.action(led, "set_enabled", enabled=False)
        path.unlink()
        self.action(button, "simulate", enabled=True)
        self.wait_for(lambda: any(e.get("level") == "error" and "read" in e["message"]
                                  for e in self.request("GET", "activity")))
        self.assertFalse(main.manager.describe(led)["value"])
        # Supervision reopens the saved runtime instance on the next operation.
        v2.KINDS["file_reader_v2"].worker.process.kill()
        v2.KINDS["file_reader_v2"].worker.process.wait()
        path.write_text("false")
        self.assertEqual(self.action(reader, "read")["action_result"]["enabled"], False)

    def test_third_party_history_resolves_and_records_each_output_independently(self):
        archive = io.BytesIO()
        with ZipFile(archive, "w") as bundle:
            bundle.writestr("plugin.json", json.dumps({
                "protocol": 2, "plugin_id": "history-test", "name": "History test", "version": "1",
                "entry": "plugin.py", "devices": [{
                    "kind": "history_test", "name": "History test", "category": "source",
                    "actions": [{"name": "push", "label": "Push"}],
                }],
            }))
            bundle.writestr("plugin.py", """
from threading import Thread

def resolve(kind, options):
    return {"outputs": [
        {"name": "pushed", "type": "integer", "history_mode": "published"},
        {"name": "required_sibling", "type": "integer", "history_mode": "published", "required": True},
        {"name": "defaulted_sibling", "type": "integer", "history_mode": "published", "default": 0},
        {"name": "sampled", "type": "integer"},
    ]}

class Device:
    def __init__(self, context):
        self.context = context

    def run(self, name, parameters):
        self.context.publish({"pushed": 2, "required_sibling": 3, "sampled": 5})
        self.context.publish_reading({"pushed": 7})
        thread = Thread(target=self.context.publish_reading, args=({"pushed": 7, "sampled": 99},))
        thread.start()
        thread.join()

def open_device(kind, options, context):
    return Device(context)
""")
        try:
            self.request("POST", "plugin-packages", content=archive.getvalue())
            source = self.device("history_test")
            paths = {port: f"sensors/{source}/{port}/history"
                     for port in ("pushed", "required_sibling", "defaulted_sibling", "sampled")}
            for port, path in paths.items():
                settings = self.request("PUT", path, json={"enabled": True, "interval_seconds": 1})
                self.assertEqual(settings["mode"], "sampled" if port == "sampled" else "published")
            self.action(source, "push")
            self.wait_for(lambda: len(self.request("GET", paths["pushed"])["samples"]) == 2)
            self.wait_for(lambda: bool(self.request("GET", paths["sampled"])["samples"]))
            self.assertEqual([sample["value"] for sample in self.request("GET", paths["pushed"])["samples"]], [7, 7])
            self.assertEqual({sample["value"] for sample in self.request("GET", paths["sampled"])["samples"]}, {5})
            for port in ("required_sibling", "defaulted_sibling"):
                self.assertEqual(self.request("GET", paths[port])["samples"], [])
        finally:
            installed = v2.PACKAGES.pop("history-test", None)
            if installed:
                installed.close()
            v2.KINDS.pop("history_test", None)
            refresh_plugins()

    def test_original_builtins_use_v2_workers(self):
        from backend.plugins import plugin_summaries

        plugins = plugin_summaries()
        logger_plugin = next(plugin for plugin in plugins if plugin["plugin_id"] == "pinpilot-file-logger")
        self.assertEqual(logger_plugin["group"], "data_sources")
        interface_plugins = [plugin for plugin in plugins if plugin["builtin"] and
                             any(device.get("hardware_interface") for device in plugin["devices"])]
        self.assertTrue(interface_plugins)
        self.assertTrue(all(plugin["group"] == "hardware_interfaces" for plugin in interface_plugins))
        builtins = [device for plugin in plugins if plugin["builtin"] for device in plugin["devices"]]
        self.assertTrue(all(p["version"] == "0.1.0" for p in plugins if p["builtin"]))
        self.assertTrue(all(device["protocol"] == 2 for device in builtins))
    def test_controls_must_reference_a_declared_action(self):
        with self.assertRaisesRegex(ValueError, "must reference a declared action"):
            v2._control_specs([{"action": "missing"}], [], [], "controls")

    def test_http_url_override_keeps_saved_headers_on_their_origin(self):
        from backend.plugins.core.http_inputs import request_with_inputs

        _, headers, query, changed = request_with_inputs(
            "https://saved.example", {"Authorization": "saved"}, {"token": "saved"},
            {"url": "https://other.example", "headers": {"X-Log": "explicit"}},
        )
        self.assertTrue(changed)
        self.assertEqual(headers, {"X-Log": "explicit"})
        self.assertEqual(query, {})
        _, headers, _, changed = request_with_inputs("https://saved.example", {"X-Key": "saved"}, {},
                                                       {"headers": {"x-key": "bound"}})
        self.assertFalse(changed)
        self.assertEqual(headers, {"x-key": "bound"})

    def test_workflow_publishes_and_reports_field_error(self):
        button = self.device("button_v2", pins=[17])
        led = self.device("led", pins=[18])
        workflow = self.publish_workflow(button, "pressed", led, "toggle")
        self.action(button, "simulate", enabled=True)
        path = f"workflows/{workflow['id']}/runs"
        self.wait_for(lambda: bool(self.request("GET", path)))
        self.assertEqual(len(self.request("GET", path)), 1)
        self.assertEqual(main.manager.describe(led)["value"], 1.0)

        draft = workflow["draft"]
        action = draft["steps"][1]
        action["capability"] = "set_brightness"
        action["inputs"] = {"brightness": {"$ref": {"step": "trigger", "path": ["payload", "missing"]}}}
        run = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
        self.assertEqual(run["status"], "failed")
        self.assertIn("missing", run["steps"]["action"]["input_errors"]["brightness"])
        self.assertEqual(main.manager.describe(led)["value"], 1.0)

    def test_capture_next_workflow_event(self):
        button = self.device("button_v2", pins=[17])
        with ThreadPoolExecutor(max_workers=1) as executor:
            pending = executor.submit(self.request, "GET", "workflows/capture",
                                      params={"device_id": button, "event": "pressed"})
            self.wait_for(lambda: bool(main.workflows.captures))
            self.action(button, "simulate", enabled=True)
            self.assertEqual(pending.result(timeout=4), {"payload": {}})

    def test_parallel_workflow_runs_keep_trigger_values_separate(self):
        logger = self.device("file_logger", options={"path": str(self.folder / "parallel.log"), "template": "{message}"})
        led = self.device("led_v2", pins=[18])
        draft = {"name": "Snapshot", "steps": [
            {"id": "t", "kind": "trigger", "device_id": logger, "capability": "value_changed"},
            {"id": "fields", "kind": "fields", "after": "t",
             "inputs": {"value": {"$ref": {"step": "t", "path": ["payload", "last_line"]}}}},
            {"id": "invalid", "kind": "action", "after": "t", "device_id": led, "capability": "set_enabled",
             "inputs": {"enabled": {"$ref": {"step": "t", "path": ["payload", "missing"]}}}},
            {"id": "dependent", "kind": "fields", "after": "invalid", "inputs": {"unexpected": True}},
        ]}
        workflow = self.request("POST", "workflows", json=draft)
        path = f"workflows/{workflow['id']}"
        self.request("POST", path + "/publish", json={"revision": 1})
        with ThreadPoolExecutor(max_workers=2) as executor:
            pending = [executor.submit(self.client.portal.call, main.dispatch_event, logger, "value_changed",
                                       {"last_line": message}) for message in ("first", "second")]
            for result in pending:
                result.result(timeout=5)
        runs = self.request("GET", path + "/runs")
        self.assertEqual({run["steps"]["fields"]["output"]["result"]["value"] for run in runs}, {"first", "second"})
        self.assertTrue(all(run["steps"]["invalid"]["status"] == "failed" for run in runs))
        self.assertTrue(all(run["steps"]["dependent"]["status"] == "skipped" for run in runs))
        self.assertFalse(main.manager.describe(led)["value"])

    def test_parallel_events_and_cycle_limit(self):
        path = self.folder / "value.json"
        path.write_text("true")
        first = self.device("file_reader_v2", options={"path": str(path)})
        second = self.device("file_reader_v2", name="Second file reader", options={"path": str(path)})
        led = self.device("led_v2", pins=[18])
        loop = self.publish_workflow(first, "completed_read", first, "read")
        for source in (first, second):
            self.publish_workflow(source, "completed_read", led, "set_enabled", {"enabled": self.event_value("enabled")})
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = [executor.submit(self.action, source, "read") for source in (first, second)]
            for result in results:
                self.assertTrue(result.result()["action_result"]["enabled"])
        self.wait_for(lambda: any(entry["detail"].get("workflow_id") == loop["id"] and "chain depth limit" in entry["message"]
                                  for entry in self.request("GET", "activity")))
        self.assertTrue(main.manager.describe(led)["value"])

    def test_resource_conflicts_and_release(self):
        manager = main.manager
        addr = {"type": "i2c", "bus": 1, "address": 32}
        manager.claim_resources("a", [addr])
        manager.claim_resources("b", [{**addr, "address": 33}])
        with self.assertRaisesRegex(ValueError, "conflict"):
            manager.claim_resources("c", [addr])
        with self.assertRaisesRegex(ValueError, "reserved"):
            manager.allocate_pins("c", [2])
        manager.remove("a")
        manager.claim_resources("c", [addr])

    def test_package_activation_and_failed_upgrade(self):
        self.enterContext(patch("backend.plugins.core.compatibility.APP_VERSION", "2.10.0"))
        wheel = io.BytesIO()
        with ZipFile(wheel, "w") as dependency:
            dependency.writestr("fixture_dep.py", "VALUE = 42")
            dist = "fixture_dep-1.0.dist-info"
            dependency.writestr(f"{dist}/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
            dependency.writestr(f"{dist}/METADATA", "Metadata-Version: 2.1\nName: fixture-dep\nVersion: 1.0\n")
            dependency.writestr(f"{dist}/RECORD", "")

        def package(source, **metadata):
            archive = io.BytesIO()
            with ZipFile(archive, "w") as bundle:
                bundle.writestr("plugin.json", json.dumps({
                    "protocol": 2, "plugin_id": "example-test", "name": "Test", "version": "1",
                    "entry": "plugin.py", "devices": [{"kind": "example_test", "name": "Test", "category": "source",
                    "panels": {"source": "panel.html"},
                    "outputs": [{"name": "available", "type": "integer"}],
                    "actions": [{"name": "read", "label": "Read", "result": [{"name": "value", "type": "integer"}]}]}],
                    **metadata,
                }))
                bundle.writestr("plugin.py", source)
                bundle.writestr("web/panel.html", "<!doctype html><p>Example panel</p>")
                bundle.writestr("fixture_dep-1.0-py3-none-any.whl", wheel.getvalue())
                bundle.writestr("requirements.txt", "./fixture_dep-1.0-py3-none-any.whl\n")
            return archive.getvalue()

        try:
            catalog = self.request("POST", "plugin-packages", content=package(
                "import fixture_dep\n"
                "class Device:\n"
                "    def run(self, name, parameters): return {'value': fixture_dep.VALUE}\n"
                "def open_device(kind, options, context):\n"
                "    context.publish({'available': fixture_dep.VALUE})\n"
                "    return Device()\n",
                requires_pinpilot="==2.10.0",
            ))
            installed_summary = next(p for p in catalog["plugins"] if p["plugin_id"] == "example-test")
            self.assertEqual(installed_summary["requires_pinpilot"], "==2.10.0")
            pointer = package_directory() / "example-test.active"
            original = pointer.read_text()
            ident = self.device("example_test")
            self.assertEqual(main.manager.describe(ident)["ports"]["available"], 42)
            run = self.request("POST", "workflows/test", json={"mode": "workflow", "draft": {
                "name": "Third-party workflow", "steps": [
                    {"id": "t", "kind": "trigger", "device_id": ident, "capability": "value_changed"},
                    {"id": "custom", "kind": "action", "after": "t", "device_id": ident, "capability": "read"},
                ],
            }})
            self.assertEqual(run["steps"]["custom"]["output"]["result"], {"value": 42})

            self.assertEqual(self.client.get("/api/plugin-assets/example-test/panel.html").status_code, 200)
            with patch("backend.plugins.core.installation.subprocess.run") as dependencies:
                for requirement, error in ((">=999.0", "Plugin requires PinPilot"), ("999.0", "requires_pinpilot")):
                    with self.subTest(requirement=requirement):
                        result = self.client.post("/api/plugin-packages", content=package(
                            "raise RuntimeError('must not run')", version="2", requires_pinpilot=requirement,
                        ))
                        self.assertEqual(result.status_code, 422, result.text)
                        self.assertIn(error, result.json()["detail"])
                        self.assertEqual(pointer.read_text(), original)
                        self.assertEqual(main.manager.describe(ident)["ports"]["available"], 42)
                dependencies.assert_not_called()
            result = self.client.post("/api/plugin-packages", content=package("raise ImportError('missing dependency')"))
            self.assertEqual(result.status_code, 422, result.text)
            self.assertEqual(pointer.read_text(), original)
            self.assertEqual(main.manager.describe(ident)["ports"]["available"], 42)
            result = self.client.post("/api/plugin-packages", content=package(
                "def open_device(kind, options, context): raise ValueError('device initialization failed')"
            ))
            self.assertEqual(result.status_code, 422, result.text)
            self.assertIn("device initialization failed", result.text)
            self.assertEqual(pointer.read_text(), original)
            self.assertEqual(main.manager.describe(ident)["ports"]["available"], 42)
        finally:
            installed = v2.PACKAGES.pop("example-test", None)
            if installed:
                installed.close()
            v2.KINDS.pop("example_test", None)
            refresh_plugins()

    def test_incompatible_package_is_reported_at_startup_and_retained(self):
        root = package_directory()
        location = root / "package-rejected"
        location.mkdir(parents=True)
        pointer = root / "host-version-test.active"
        pointer.write_text(location.name)
        (location / "plugin.py").write_text("raise RuntimeError('must not run')")
        (location / "plugin.json").write_text(json.dumps({
            "protocol": 2, "plugin_id": "host-version-test", "name": "Test", "version": "1",
            "entry": "plugin.py", "requires_pinpilot": ">=999.0",
            "devices": [{"kind": "host_version_test", "name": "Test", "category": "source"}],
        }))

        with (
            patch("backend.plugins.builtin_directories", return_value=[]),
            patch("backend.plugins.PLUGIN_ERRORS", []),
            patch("backend.plugins.REJECTED_PACKAGES", {}),
        ):
            load_packages()
            catalog = self.request("GET", "plugins")
            self.assertNotIn("host-version-test", v2.PACKAGES)
            self.assertNotIn("host_version_test", v2.KINDS)
            self.assertEqual(catalog["errors"], [{
                "plugin_id": "host-version-test", "file": str(location / "plugin.json"),
                "error": f"Plugin requires PinPilot >=999.0. This instance is running PinPilot {application.api.version}.",
            }])
        self.assertEqual(pointer.read_text(), location.name)
        self.assertTrue((location / "plugin.json").is_file())


if __name__ == "__main__":
    unittest.main()
