from backend.plugins import load_packages, refresh_plugins, package_directory
"""Integration tests for protocol v2 using local HTTP and mock GPIO."""

import io
import json
import os
import shutil
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from queue import Queue
from urllib.parse import parse_qs, urlsplit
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


class FixtureHTTP(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(503 if self.path == "/unavailable" else 200)
        self.end_headers()
        self.wfile.write(b'{"enabled":true,"other":42}')

    def do_POST(self):
        record = {"url": self.path, "headers": dict(self.headers),
                  "body": self.rfile.read(int(self.headers.get("Content-Length", 0)))}
        self.server.requests.put(record)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"enabled":true}')

    def log_message(self, *args):
        pass


class PluginV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Workflow fixtures exercise the example without shipping it in the device catalog.
        example = v2.Package(v2.PROJECT / "docs/examples/gpio_reference")
        if example.id in v2.PACKAGES:
            return

        def unregister():
            example.close()
            v2.PACKAGES.pop(example.id, None)
            for kind in example.devices:
                v2.KINDS.pop(kind, None)
            refresh_plugins()

        cls.addClassCleanup(unregister)
        v2.register(example)
        refresh_plugins()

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
        source_id = self.device("http_json_source", options={
            "url": "http://example.test/reading", "method": "GET",
            "auth_type": "bearer", "token": "test-token",
        })
        payload = {"name": "Workflow HTTP", "kind": "http_json_source", "copy_source_id": source_id,
                   "options": {"url": "http://example.test/reading", "method": "POST", "auth_type": "bearer"}}
        self.assertEqual(self.client.post("/api/devices", json=payload).status_code, 422)
        copied = self.request("POST", "devices", json={**payload, "workflow_only": True})

        with connect() as db:
            configs = {row["id"]: json.loads(row["config_json"]) for row in db.execute("SELECT id,config_json FROM devices")}
        self.assertEqual(configs[source_id]["options"]["method"], "GET")
        self.assertEqual(configs[copied["id"]]["options"]["method"], "POST")
        self.assertEqual(configs[copied["id"]]["options"]["token"], "test-token")
        self.assertTrue(configs[copied["id"]]["workflow_only"])
        self.assertNotIn("test-token", json.dumps(self.request("GET", "devices")))

    @unittest.skipUnless("pir" in v2.KINDS, "Requires official PIR plugin")
    def test_device_status_uses_a_declared_output_and_is_exposed_to_the_ui(self):
        device = self.request("POST", "devices", json={"name": "Motion", "kind": "pir", "pin": 17})
        self.assertEqual(device["definition"]["status"], {
            "output": "value", "labels": {"true": {"en": "Motion detected", "de": "Bewegung erkannt"},
                       "false": {"en": "No motion", "de": "Keine Bewegung"}},
        })
        package = main.manager.definition(device["id"])
        self.assertEqual(package.public_dict()["status"], device["definition"]["status"])
        with self.assertRaisesRegex(ValueError, "must name a visible output"):
            v2._status_spec({"output": "unknown"}, list(package.outputs), "pir.status")

    @unittest.skipUnless("dht22" in v2.KINDS, "Requires official DHT plugin")
    def test_device_status_can_select_multiple_outputs_in_display_order(self):
        device_id = self.device("dht22", pin=22)
        device = self.action(device_id, "read")
        status = device["definition"]["status"]
        names = [entry["output"] for entry in status["outputs"]]
        self.assertEqual(names, ["temperature_c", "humidity_percent"])
        self.assertEqual([device["ports"][name] for name in names], [22.0, 50.0])
        outputs = device["definition"]["outputs"]
        for invalid in (
            {"outputs": []},
            {"outputs": ["temperature_c", "temperature_c"]},
            {"outputs": ["temperature_c", "unknown"]},
            {"output": "temperature_c", "outputs": names},
        ):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "dht22.status"):
                v2._status_spec(invalid, outputs, "dht22.status")

    def test_device_ui_metadata_matches_catalog_and_configured_contract(self):
        catalog = {item["kind"]: item for item in self.request("GET", "board")["devices"]}
        device = self.request("POST", "devices", json={"name": "Color", "kind": "rgb_led", "pins": [17, 22, 23]})
        for key in ("controls", "pin_ui"):
            self.assertEqual(device["definition"][key], catalog["rgb_led"][key])
        control = next(item for item in device["definition"]["controls"] if item["type"] == "color")
        updated = self.action(device["id"], control["action"], **{control["parameter"]: "#ff0000"})
        self.assertEqual(updated["ports"][control["output"]], [1, 0, 0])
        with self.assertRaisesRegex(ValueError, "must reference a declared action"):
            v2._control_specs([{"action": "missing"}], [], [], "controls")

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

    @unittest.skipUnless("mpu6050" in v2.KINDS, "Requires official mpu6050 plugin")
    def test_mpu6050_publishes_mock_readings_and_shares_i2c_pins_by_address(self):
        device = self.device("mpu6050", pins=[2, 3])
        self.device("i2c_custom", pins=[2, 3], options={"address": 0x69})
        duplicate = self.client.post("/api/devices", json={
            "name": "Duplicate address", "kind": "i2c_custom", "pins": [2, 3], "options": {"address": 0x68},
        })
        self.assertIn("Resource conflict", duplicate.json()["detail"])

        self.wait_for(lambda: main.manager.describe(device)["ports"].get("accel_z_g") == 1.0)
        state = self.action(device, "read")
        self.assertEqual(state["shared_i2c_pins"], [2, 3])
        self.assertEqual(state["ports"], state["action_result"])
        self.assertEqual(state["ports"], {
            "accel_x_g": 0.0, "accel_y_g": 0.0, "accel_z_g": 1.0,
            "gyro_x_dps": 0.0, "gyro_y_dps": 0.0, "gyro_z_dps": 0.0, "temperature_c": 25.0,
        })

    @unittest.skipUnless("mpu6050" in v2.KINDS, "Requires official mpu6050 plugin")
    def test_mpu6050_completed_read_sends_zero_acceleration_to_result_viewer(self):
        sensor = self.device("mpu6050", pins=[2, 3])
        viewer = self.device("result_viewer")
        self.publish_workflow(sensor, "completed_read", viewer, "show_result", {
            "value": self.event_value("accel_x_g"),
        })

        self.action(sensor, "read")

        self.wait_for(lambda: main.manager.describe(viewer)["ports"].get("value") == 0.0)

    def test_clock_and_temperature_can_be_read_by_workflow_steps(self):
        temperature_file = self.folder / "temperature"
        temperature_file.write_text("42750\n")
        clock = self.device("system_clock", options={"timezone": "utc"})
        temperature = self.device("cpu_temperature", options={"path": str(temperature_file)})
        draft = {"name": "Read system status", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "clock", "kind": "action", "after": "start", "device_id": clock, "capability": "read"},
            {"id": "cpu", "kind": "action", "after": "clock", "device_id": temperature, "capability": "read"},
            {"id": "status", "kind": "fields", "after": "cpu", "inputs": {
                "time": {"$ref": {"step": "clock", "path": ["result", "iso_time"]}},
                "temperature": {"$ref": {"step": "cpu", "path": ["result", "temperature_c"]}},
            }},
        ]}
        result = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
        self.assertEqual(result["status"], "succeeded", result)
        status = result["steps"]["status"]["output"]["result"]
        self.assertEqual(datetime.fromisoformat(status["time"]).utcoffset().total_seconds(), 0)
        self.assertEqual(status["temperature"], 42.75)

    def test_inline_script_preview_manual_run_and_workflow_binding(self):
        options = {
            "code": """function run(input) {
                return input?.value === 7 ? { "answer value": input.value * 2 }
                    : { answer: input === null ? null : input.value * 2, network: typeof fetch, ok: null };
            }""",
            "input": {"value": 3},
            "output_names": ["legacy_output"],
        }
        preview = self.request("POST", "plugin-packages/preview/script_source", json={"options": options})
        self.assertEqual(preview["preview"], {"answer": None, "network": "undefined", "ok": None})
        source = self.device("script_source", options=options)
        device = next(device for device in self.request("GET", "devices") if device["id"] == source)
        self.assertNotIn("input", device["options"])
        definition = device["definition"]
        self.assertNotIn("input", {field["name"] for field in definition["options_schema"]})
        spec = next(action for action in definition["actions"] if action["name"] == "run")
        self.assertEqual([field["name"] for field in spec["parameters"]], ["input"])
        bound_preview = self.request("POST", "plugin-packages/preview/script_source", json={
            "options": options, "instance_id": source, "input": {"value": 7},
        })
        self.assertEqual(bound_preview["preview"], {"answer value": 14})
        manual = self.action(source, "run")
        self.assertEqual(manual["action_result"], preview["preview"])
        self.assertEqual(manual["ports"], preview["preview"])

        source_result = {"$ref": {"step": "script", "path": ["result", "answer value"]}}
        draft = {"name": "Run calculation", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "values", "kind": "fields", "after": "start", "inputs": {"value": 7}},
            {"id": "script", "kind": "action", "after": "values", "device_id": source, "capability": "run",
             "inputs": {"input": {"$ref": {"step": "values", "path": ["result"]}}}},
            {"id": "finish", "kind": "fields", "after": "script", "inputs": {"answer": source_result}},
        ]}
        result = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
        self.assertEqual(result["status"], "succeeded", result)
        self.assertEqual(result["steps"]["finish"]["output"]["result"], {"answer": 14})
        self.assertEqual(main.manager.describe(source)["ports"], preview["preview"])

        invalid = self.client.post("/api/plugin-packages/preview/script_source", json={
            "options": {**options, "code": "function run(input) { return 1; }"},
        })
        self.assertEqual(invalid.status_code, 422)
        self.assertIn("must return a JSON object", invalid.json()["detail"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the Node runtime test")
    def test_node_script_uses_require_import_and_host_modules(self):
        modules = self.folder / "node_modules" / "script-fixture"
        modules.mkdir(parents=True)
        (modules / "index.js").write_text("module.exports = value => value * 2;")
        (self.folder / "text.txt").write_text("fixture")
        options = {"runtime": "node", "code": """
import { readFile } from 'node:fs/promises';
const double = require('script-fixture');
async function run(input) {
  const file = await readFile('text.txt', 'utf8');
  return { value: double(input.value), file };
}
"""}
        url = "plugin-packages/preview/script_source"
        with patch.dict(os.environ, {"PINPILOT_ENABLE_NODE_SCRIPTS": "0"}):
            disabled = self.client.post(f"/api/{url}", json={"options": options})
            self.assertEqual(disabled.status_code, 422)
            self.assertIn("Node.js scripts are disabled", disabled.json()["detail"])
        with patch.dict(os.environ, {
            "PINPILOT_ENABLE_NODE_SCRIPTS": "1", "PINPILOT_NODE_SCRIPT_DIR": str(self.folder),
        }):
            preview = self.request("POST", url, json={"options": options, "input": {"value": 4}})
            self.assertEqual(preview["preview"], {"value": 8, "file": "fixture"})
            source = self.device("script_source", options=options)
            result = self.action(source, "run", input={"value": 6})
            self.assertEqual(result["action_result"], {"value": 12, "file": "fixture"})

    def test_python_script_previews_publishes_and_passes_workflow_data(self):
        options = {"runtime": "python", "code": """
from statistics import mean

async def run(input):
    print("Running calculation")
    return {"average": mean(input["numbers"]), "numbers": input["numbers"]}
"""}
        url = "plugin-packages/preview/script_source"
        with patch.dict(os.environ, {"PINPILOT_ENABLE_PYTHON_SCRIPTS": "0"}):
            disabled = self.client.post(f"/api/{url}", json={"options": options})
            self.assertEqual(disabled.status_code, 422)
            self.assertIn("Python scripts are disabled", disabled.json()["detail"])
        with patch.dict(os.environ, {"PINPILOT_ENABLE_PYTHON_SCRIPTS": "1"}):
            preview = self.request("POST", url, json={"options": options, "input": {"numbers": [2, 4]}})
            self.assertEqual(preview["preview"], {"average": 3, "numbers": [2, 4]})
            invalid = self.client.post(f"/api/{url}", json={
                "options": {**options, "code": "def run(input):\n    return [1, 2]"},
            })
            self.assertEqual(invalid.status_code, 422)
            self.assertIn("must return a JSON object", invalid.json()["detail"])
            saved = {**options, "inactive_code": "function run(input) { return { javascript: true }; }"}
            source = self.device("script_source", options=saved)
            devices = self.request("GET", "devices")
            self.assertEqual(next(device for device in devices if device["id"] == source)["options"], saved)
            self.assertEqual(self.action(source, "run", input={"numbers": [2, 4]})["ports"], preview["preview"])
            draft = {"name": "Run Python", "steps": [
                {"id": "start", "kind": "trigger", "capability": "manual"},
                {"id": "values", "kind": "fields", "after": "start", "inputs": {"numbers": [6, 8]}},
                {"id": "script", "kind": "action", "after": "values", "device_id": source, "capability": "run",
                 "inputs": {"input": {"$ref": {"step": "values", "path": ["result"]}}}},
                {"id": "finish", "kind": "fields", "after": "script",
                 "inputs": {"answer": {"$ref": {"step": "script", "path": ["result", "average"]}}}},
            ]}
            result = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
            self.assertEqual(result["status"], "succeeded", result)
            self.assertEqual(result["steps"]["finish"]["output"]["result"], {"answer": 7})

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

    def test_http_instances_and_workflow_binding(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.addCleanup(server.shutdown)
            url = f"http://127.0.0.1:{server.server_port}"
            options = {"url": url, "fields": [{"name": "enabled", "path": "$.enabled", "type": "boolean"}],
                       "token": "some-secret-value", "auth_type": "bearer", "interval_seconds": 0}
            source = self.device("http_json_source", options=options)
            other = self.device("http_json_source", name="Other HTTP source", options={"url": url, "interval_seconds": 0, "fields": [{"name": "count", "path": "$.other", "type": "integer"}]})
            led = self.device("led_v2", pins=[18])
            self.publish_workflow(source, "completed_request", led, "set_enabled", {"enabled": self.event_value("enabled")},
                                ("status_code", 200))
            listing = {d["id"]: d for d in self.request("GET", "devices")}
            self.assertNotIn("token", listing[source]["options"])
            self.assertEqual([f["name"] for f in listing[other]["configured_outputs"]], ["selected_value", "status_code", "ok", "error", "count"])
            preview = self.request("POST", "sources/http/preview",
                                   json={"instance_id": source, "options": {"url": url, "fields": options["fields"]}})
            self.assertTrue(preview["data"]["enabled"])
            self.assertFalse(main.manager.describe(led)["value"])
            self.assertEqual(main.manager.describe(source)["ports"], {})
            self.action(source, "request")
            self.wait_for(lambda: main.manager.describe(led)["value"] is True)
            edit = {"name": "HTTP", "kind": "http_json_source", "options": {"url": url, "fields": [], "interval_seconds": 0}}
            self.request("PUT", f"devices/{source}", json=edit)
            with connect() as db:
                config = json.loads(db.execute("SELECT config_json FROM devices WHERE id=?", (source,)).fetchone()[0])
            self.assertEqual(config["options"]["token"], "some-secret-value")
            server.shutdown()

    def test_device_history_records_http_requests_and_file_writes(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{server.server_port}"
                source = self.device("http_json_source", options={
                    "url": url, "interval_seconds": 0,
                    "fields": [{"name": "count", "path": "$.other", "type": "integer"}],
                })
                mapped = f"sensors/{source}/count/history"
                status = f"sensors/{source}/status_code/history"
                for path in (mapped, status):
                    self.assertEqual(self.request("PUT", path, json={"enabled": True})["mode"], "published")
                self.action(source, "request")
                response = self.client.post(f"/api/devices/{source}/actions", json={
                    "action": "request", "parameters": {"url": url + "/unavailable"},
                })
                self.assertEqual(response.status_code, 422)
                self.assertEqual([sample["value"] for sample in self.request("GET", status)["samples"]], [200, 503])
                self.assertEqual([sample["value"] for sample in self.request("GET", mapped)["samples"]], [42, 42])

            finally:
                server.shutdown()

        logger = self.device("file_logger", options={
            "path": str(self.folder / "history.log"), "template": "{message}",
        })
        history = f"sensors/{logger}/last_line/history"
        self.assertEqual(self.request("PUT", history, json={"enabled": True})["mode"], "published")
        self.assertEqual(self.request("GET", history)["samples"], [])
        at = time.time() - 0.1
        record = main.record_published_reading
        with patch.object(main, "record_published_reading", side_effect=lambda device, values, _: record(device, values, at)):
            self.action(logger, "log", message="same line")
            self.action(logger, "log", message="same line")
        self.action(logger, "clear")
        self.request("PUT", history, json={"enabled": False})
        self.action(logger, "log", message="disabled")
        samples = self.request("GET", history)["samples"]
        self.assertEqual([(sample["at"], sample["value"]) for sample in samples], [(at, "same line")] * 2)
        self.assertEqual(len({sample["id"] for sample in samples}), 2)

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

    def test_retired_http_settings_work_with_workflows(self):
        led = self.device("led_v2", pins=[18])
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            server.requests = Queue()
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/migrated?embedded=yes"
                old_config = {"pins": [], "options": {
                    "url": url, "method": "POST", "poll_interval_ms": 0, "timeout": 3, "token": "saved",
                    "headers": {"X-Original": "yes"}, "query": {"tag": ["one", "two"]}, "body": "plain text",
                    "mapping": [{"name": "enabled", "path": "/enabled", "type": "boolean"},
                                {"name": "whole", "path": "", "type": "object"}],
                }}
                with connect() as db:
                    db.execute("INSERT INTO devices(id,name,kind,config_json) VALUES(?,?,?,?)",
                               ("old-http", "Saved request", "http_v2", json.dumps(old_config)))
                initialize_database()
                initialize_database()
                with connect() as db:
                    row = db.execute("SELECT kind,config_json FROM devices WHERE id='old-http'").fetchone()
                self.assertEqual(row["kind"], "http_json_source")
                main.manager.add_device("old-http", row["kind"], json.loads(row["config_json"]),
                                        lambda event: main.button_callback("old-http", event))
                self.assertNotIn("http_v2", {device["kind"] for device in self.request("GET", "board")["devices"]})
                self.publish_workflow("old-http", "completed_request", led, "set_enabled",
                                      {"enabled": self.event_value("enabled")}, ("status", 200))
                result = self.action("old-http", "request")["action_result"]
                self.assertEqual(result, {"enabled": True, "status": 200, "whole": {"enabled": True}})
                self.wait_for(lambda: main.manager.describe(led)["value"] is True)
                record = server.requests.get(timeout=4)
                self.assertEqual(record["body"], b"plain text")
                self.assertEqual(record["headers"]["Authorization"], "Bearer saved")
                self.assertEqual(parse_qs(urlsplit(record["url"]).query), {"embedded": ["yes"], "tag": ["one", "two"]})
            finally:
                server.shutdown()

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
        button = self.device("button", pins=[17])
        led = self.device("led", pins=[18])
        self.publish_workflow(button, "pressed", led, "on")
        self.request("POST", f"devices/{button}/simulate", json={"value": True})
        self.wait_for(lambda: main.manager.describe(led)["value"] == 1.0)
        dimmed = self.request("POST", f"devices/{led}/output", json={"value": .25})
        self.assertEqual(dimmed["ports"]["value"], .25)

        bus = self.device("i2c_custom", pins=[2, 3], options={"address": 32})
        second = self.device("i2c_custom", name="Second I2C device", pins=[2, 3], options={"address": 33})
        self.assertEqual(main.manager.describe(bus)["shared_i2c_pins"], [2, 3])
        self.request("POST", f"devices/{bus}/transaction", json={"operation": "write", "register": 1, "value": 42})
        self.assertEqual(self.action(bus, "read_register", register=1)["action_result"], {"data": [42]})
        self.assertEqual(self.action(second, "read_register", register=1)["action_result"], {"data": [0]})

        path = self.folder / "log.txt"
        logger = self.device("file_logger", options={"path": str(path), "template": "{message}"})
        self.action(logger, "log", message="worker snapshot")
        self.assertIn("worker snapshot", path.read_text())

    @unittest.skipUnless("dht22" in v2.KINDS, "Requires official DHT plugin")
    def test_official_sensors(self):
        sensor = self.device("dht22", pins=[22])
        self.wait_for(lambda: main.manager.describe(sensor)["ports"].get("temperature_c") == 22.0)
        dht11 = self.device("dht22", name="DHT11", pins=[23], options={"model": "DHT11"})
        for device_id in (sensor, dht11):
            reading = self.action(device_id, "read")
            self.assertEqual(reading["action_result"], {"temperature_c": 22.0, "humidity_percent": 50.0})
        devices = {device["id"]: device for device in self.request("GET", "devices")}
        self.assertEqual(devices[dht11]["options"]["model"], "DHT11")

    def test_original_http_retains_configuration_and_publishes_results(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{server.server_port}"
                options = {"url": url, "fields": [{"name": "enabled", "path": "$.enabled", "type": "boolean"}],
                           "auth_type": "bearer", "token": "old-saved-token"}
                source = self.device("http_json_source", options=options)
                led = self.device("led_v2", pins=[18])
                self.publish_workflow(source, "completed_request", led, "set_enabled", {"enabled": self.event_value("enabled")})
                preview_options = {k: v for k, v in options.items() if k != "token"}
                preview = self.request("POST", "sources/http/preview", json={"options": preview_options, "instance_id": source})
                self.assertTrue(preview["ports"]["enabled"])
                self.assertFalse(main.manager.describe(led)["value"])
                self.assertTrue(self.action(source, "request")["action_result"]["enabled"])
                self.wait_for(lambda: main.manager.describe(led)["value"] is True)
                listing = next(device for device in self.request("GET", "devices") if device["id"] == source)
                self.assertNotIn("token", listing["options"])
            finally:
                server.shutdown()

    def test_ai_preview_uses_workflow_prompt_and_context(self):
        class ModelFixture(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                self.server.prompts.put(body["messages"][-1]["content"])
                response = {"choices": [{"message": {"content": "OK"}}]}
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())

            def log_message(self, *args):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), ModelFixture) as server:
            server.prompts = Queue()
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                options = {"provider": "local", "base_url": f"http://127.0.0.1:{server.server_port}/v1",
                           "model": "fixture", "prompt": "Saved default"}
                ident = self.device("ai_source", options=options)
                path = "plugin-packages/preview/ai_source"
                payload = {"instance_id": ident, "options": options}
                self.request("POST", path, json={
                    **payload, "parameters": {"prompt": "From HTTP", "context": {"value": 42}},
                })
                self.assertEqual(server.prompts.get(timeout=2), 'From HTTP\n\nContext (JSON):\n{"value": 42}')
                invalid = self.client.post(f"/api/{path}", json={**payload, "parameters": {"prompt": ""}})
                self.assertEqual(invalid.status_code, 422)
                self.assertTrue(server.prompts.empty())
                self.request("POST", path, json=payload)
                self.assertEqual(server.prompts.get(timeout=2), "Saved default")
            finally:
                server.shutdown()

    def test_http_request_runs_only_on_explicit_action_or_schedule(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            server.requests = Queue()
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                ident = self.device("http_json_source", options={
                    "url": f"http://127.0.0.1:{server.server_port}/read", "method": "POST", "interval_seconds": 0.1,
                })
                self.request("GET", "devices")
                time.sleep(0.35)
                self.assertTrue(server.requests.empty())
                action = self.action(ident, "request", body={"mode": "manual"})
                self.assertEqual(action["execution_output"]["result"], action["action_result"])
                manual = server.requests.get(timeout=2)
                self.assertEqual(json.loads(manual["body"]), {"mode": "manual"})
                self.assertTrue(server.requests.empty())

                draft = self.request("POST", "workflows", json={"name": "Scheduled request", "steps": [
                    {"id": "start", "kind": "trigger", "capability": "__schedule",
                     "inputs": {"mode": "interval", "amount": 1, "unit": "seconds"}},
                    {"id": "request", "kind": "action", "after": "start", "device_id": ident,
                     "capability": "request", "inputs": {"body": {"scheduled_at": {"$ref": {"step": "start", "path": ["payload", "scheduled_at"]}}}}},
                ]})
                self.request("POST", f"workflows/{draft['id']}/publish", json={"revision": draft["revision"]})
                scheduled = server.requests.get(timeout=3)
                datetime.fromisoformat(json.loads(scheduled["body"])["scheduled_at"])
                self.request("POST", f"workflows/{draft['id']}/pause")
            finally:
                server.shutdown()

    def test_file_logger_supplies_http_body_query_and_headers(self):
        logger = self.device("file_logger", options={"path": str(self.folder / "log.txt"), "template": "{message}"})
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            server.requests = Queue()
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                origin = f"http://127.0.0.1:{server.server_port}"
                url = f"{origin}/configured"
                target_id = self.device("http_json_source", options={
                    "url": url, "method": "POST", "interval_seconds": 0, "query_json": '{"saved":"yes"}',
                    "headers_json": '{"X-Saved":"yes"}', "body_json": '{"saved":true}',
                })
                binding = self.event_value("last_line")
                self.publish_workflow(logger, "value_changed", target_id, "request", {
                    "url": binding, "body": {"message": binding, "source": "file"},
                    "query": {"tag": binding}, "headers": {"X-Trigger": binding},
                })
                message = f"{origin}/from-trigger?tag=replace-me&embedded=keep"
                self.wait_for(lambda: "last_line" in main.manager.describe(logger)["ports"])
                self.action(logger, "log", message=message)
                record = server.requests.get(timeout=4)
                request_url = urlsplit(record["url"])
                self.assertEqual(request_url.path, "/from-trigger")
                self.assertEqual(parse_qs(request_url.query), {"embedded": ["keep"], "saved": ["yes"], "tag": [message]})
                self.assertEqual(record["headers"]["X-Trigger"], message)
                self.assertEqual(record["headers"]["X-Saved"], "yes")
                self.assertEqual(json.loads(record["body"]), {"message": message, "source": "file"})
                self.action(target_id, "request", body="plain text")
                record = server.requests.get(timeout=4)
                self.assertEqual(urlsplit(record["url"]).path, "/configured")
                self.assertEqual(record["body"], b"plain text")
                self.action(target_id, "request")
                record = server.requests.get(timeout=4)
                self.assertEqual(json.loads(record["body"]), {"saved": True})
            finally:
                server.shutdown()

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

    def test_workflow_inspects_http_and_keeps_draft_runs_isolated(self):
        logger = self.device("file_logger", options={"path": str(self.folder / "flow.log"), "template": "{message}"})
        led = self.device("led_v2", pins=[18])
        event_led = self.device("led_v2", name="Event LED", pins=[23])
        viewer = self.device("result_viewer")
        with ThreadingHTTPServer(("127.0.0.1", 0), FixtureHTTP) as server:
            server.requests = Queue()
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                target_url = f"http://127.0.0.1:{server.server_port}/workflow"
                http = self.device("http_json_source", workflow_only=True, options={
                    "url": "",
                    "interval_seconds": 0, "method": "POST",
                    "fields": [{"name": "mapped_enabled", "path": "/enabled", "type": "boolean"}],
                    "js_transform": 'function transform(r) { return { display_status: r.enabled ? "enabled" : "disabled" }; }',
                })
                listing = {device["id"]: device for device in self.request("GET", "devices")}
                self.assertTrue(listing[http]["workflow_only"])
                self.assertFalse(listing[viewer]["workflow_only"])
                request = next(action for action in main.manager.definition(http).actions if action["name"] == "request")
                self.assertIn("mapped_enabled", {field["name"] for field in request["result"]})
                self.publish_workflow(http, "completed_request", event_led, "set_enabled", {"enabled": True})

                def output(step, *path):
                    return {"$ref": {"step": step, "path": list(path)}}

                draft = {"name": "Log to HTTP and LED", "steps": [
                    {"id": "log", "kind": "trigger", "device_id": logger, "capability": "value_changed"},
                    {"id": "endpoint", "kind": "fields", "after": "log", "inputs": {"url": target_url}},
                    {"id": "http", "kind": "action", "after": "endpoint", "device_id": http, "capability": "request",
                     "inputs": {"url": output("endpoint", "result", "url"),
                                "bearer_token": output("log", "payload", "last_line"),
                                "body": {"message": output("log", "payload", "last_line")}}},
                    {"id": "if", "kind": "if", "after": "http",
                     "inputs": {"left": output("http", "result", "mapped_enabled"), "right": True}},
                    {"id": "led", "kind": "action", "after": "if", "route": "true", "device_id": led,
                     "capability": "set_enabled", "inputs": {"enabled": True}},
                    {"id": "view", "kind": "action", "after": "http", "device_id": viewer,
                     "capability": "show_result", "inputs": {"value": output("http", "result", "display_status")}},
                ]}
                result = self.request("POST", "workflows/test", json={"draft": draft, "mode": "through",
                                                                       "step_id": "http", "sample": {"last_line": "draft line"}})
                self.assertEqual(result["status"], "succeeded", result)
                result_body = result["steps"]["http"]["output"]
                self.assertEqual(result_body["result"]["response_body"], {"enabled": True})
                record = server.requests.get(timeout=3)
                self.assertEqual(record["url"], "/workflow")
                self.assertEqual(record["headers"]["Authorization"], "Bearer draft line")
                self.assertEqual(json.loads(record["body"]), {"message": "draft line"})
                self.assertEqual(result["steps"]["http"]["inputs"]["bearer_token"], "[redacted]")
                self.assertFalse(main.manager.describe(event_led)["value"])
                self.assertFalse(main.manager.describe(led)["value"])

                draft["pins"] = {"http": result_body}
                result = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
                self.assertEqual(result["steps"]["http"]["status"], "pinned")
                self.assertEqual(result["steps"]["view"]["output"]["result"], {"value": "enabled"})
                self.assertTrue(main.manager.describe(led)["value"])
                self.assertTrue(server.requests.empty())

                workflow = self.request("POST", "workflows", json=draft)
                path = f"workflows/{workflow['id']}"
                self.request("POST", path + "/publish", json={"revision": workflow["revision"]})
                next(step for step in draft["steps"] if step["id"] == "led")["inputs"]["enabled"] = False
                self.request("PUT", path, json={**draft, "revision": workflow["revision"]})
                self.action(led, "set_enabled", enabled=False)
                self.wait_for(lambda: "last_line" in main.manager.describe(logger)["ports"])
                self.action(logger, "log", message="live line")
                record = server.requests.get(timeout=3)
                self.assertEqual(record["headers"]["Authorization"], "Bearer live line")
                self.assertEqual(json.loads(record["body"]), {"message": "live line"})
                self.wait_for(lambda: main.manager.describe(led)["value"] is True)
                self.wait_for(lambda: bool(self.request("GET", path + "/runs")))
                history = self.request("GET", path + "/runs")
                self.assertEqual(history[0]["revision"], 1)
                self.assertEqual(history[0]["steps"]["http"]["status"], "succeeded")
                self.assertEqual(history[0]["steps"]["view"]["output"]["result"], {"value": "enabled"})
                self.wait_for(lambda: main.manager.describe(event_led)["value"] is True)
            finally:
                server.shutdown()

    @unittest.skipUnless("infrared_receiver" in v2.KINDS, "Requires official infrared_receiver plugin")
    def test_infrared_code_reaches_result_viewer_in_draft_and_live_runs(self):
        receiver = self.device("infrared_receiver", pin=17)
        viewer = self.request("POST", "devices/result-viewer")["id"]
        event = next(event for event in main.manager.definition(receiver).events
                     if event["name"] == "button_pressed")
        self.assertTrue(event["sample_from_outputs"])
        workflow = self.publish_workflow(receiver, "button_pressed", viewer, "show_result",
                                         {"value": self.event_value("code")})
        draft_test = {"draft": workflow["draft"], "mode": "through", "step_id": "action"}
        missing = self.request("POST", "workflows/test", json=draft_test)
        self.assertIn("Capture an event or enter a sample", missing["steps"]["action"]["error"])
        reading = {**draft_test, "fallback_sample": {"code": "0x5678"}}
        fallback = self.request("POST", "workflows/test", json=reading)
        self.assertEqual(fallback["steps"]["action"]["output"]["result"], {"value": "0x5678"})

        sample = {"code": "0xff629d"}
        self.client.portal.call(main.dispatch_event, receiver, "button_pressed", sample)
        runs = self.request("GET", f"workflows/{workflow['id']}/runs")
        self.assertEqual(runs[0]["steps"]["action"]["output"]["result"], {"value": sample["code"]})
        self.assertEqual(main.manager.describe(viewer)["ports"], {"value": sample["code"]})

        self.client.portal.call(main.dispatch_event, receiver, "value_changed", {"code": "0x9999"})
        self.client.portal.call(main.dispatch_event, receiver, "button_pressed", {})
        runs = self.request("GET", f"workflows/{workflow['id']}/runs")
        self.assertEqual(runs[0]["status"], "failed")
        run = self.request("POST", "workflows/test", json=reading)
        self.assertEqual(run["steps"]["action"]["output"]["result"], {"value": sample["code"]})
        explicit = self.request("POST", "workflows/test", json={**draft_test, "sample": {"code": "0x1234"}})
        self.assertEqual(explicit["steps"]["action"]["output"]["result"], {"value": "0x1234"})

    @unittest.skipUnless("pir" in v2.KINDS, "Requires official PIR plugin")
    def test_motion_trigger_draft_uses_the_last_matching_sensor_event(self):
        sensor = self.device("pir", pin=17)
        viewer = self.request("POST", "devices/result-viewer")["id"]
        draft = {"name": "View motion", "steps": [
            {"id": "trigger", "kind": "trigger", "device_id": sensor, "capability": "motion"},
            {"id": "action", "kind": "action", "after": "trigger", "device_id": viewer,
             "capability": "show_result", "inputs": {"value": self.event_value("value")}},
        ]}
        self.action(sensor, "_simulate", pressed=True)
        self.wait_for(lambda: (sensor, "motion") in main.workflows.trigger_samples)
        self.action(sensor, "_simulate", pressed=False)
        self.wait_for(lambda: (sensor, "clear") in main.workflows.trigger_samples)
        run = self.request("POST", "workflows/test", json={"draft": draft, "mode": "through", "step_id": "action"})
        self.assertEqual(run["steps"]["action"]["output"]["result"], {"value": True})

    def test_result_viewer_source_publishes_only_live_results(self):
        viewer = self.request("POST", "devices/result-viewer")["id"]
        self.assertEqual(self.request("POST", "devices/result-viewer")["id"], viewer)
        devices = self.request("GET", "devices")
        self.assertEqual([(device["id"], device["direction"]) for device in devices], [(viewer, "source")])
        self.assertEqual(main.manager.definition(viewer).events, ())
        response = {"status_code": 200, "response_body": {"token": "private", "count": 3}}
        draft = {"name": "View response", "steps": [
            {"id": "trigger", "kind": "trigger", "capability": "manual"},
            {"id": "response", "kind": "fields", "after": "trigger", "inputs": response},
            {"id": "view", "kind": "action", "after": "response", "device_id": viewer, "capability": "show_result",
             "inputs": {"value": {"$ref": {"step": "response", "path": ["result", "response_body", "token"]}}}},
        ]}
        workflow = self.request("POST", "workflows", json=draft)
        path = f"workflows/{workflow['id']}"
        self.request("POST", path + "/publish", json={"revision": workflow["revision"]})
        with patch.object(main, "enqueue_event") as enqueue:
            self.request("POST", path + "/run")
        enqueue.assert_not_called()
        step = self.request("GET", path + "/runs")[0]["steps"]["view"]
        self.assertEqual(step["name"], "Show result")
        self.assertEqual(step["output"]["result"], {"value": "[redacted]"})
        self.assertNotIn("inputs", step)
        self.assertEqual(self.request("GET", "devices")[0]["ports"], {"value": "[redacted]"})

        draft["steps"][2]["inputs"]["value"]["$ref"]["path"][-1] = "count"
        test = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
        self.assertEqual(test["steps"]["view"]["output"]["result"], {"value": 3})
        self.assertEqual(self.request("GET", "devices")[0]["ports"], {"value": "[redacted]"})

    def test_sqlite_database_actions_and_workflow_persistence(self):
        source = self.device("sqlite_database", options={"storage_key": "test-db"})
        panel = main.manager.definition(source).panels["source"]
        response = self.client.get(panel)
        self.assertEqual(response.status_code, 200)
        self.assertIn("sandbox allow-scripts", response.headers["Content-Security-Policy"])
        self.assertIn("'wasm-unsafe-eval'", response.headers["Content-Security-Policy"])
        self.assertNotIn("'unsafe-eval'", response.headers["Content-Security-Policy"])
        self.assertIn("media-src 'self'", response.headers["Content-Security-Policy"])
        self.assertIn('src="/plugin-ui/v1/panels/pinpilot-sqlite-database/index.panel.js"', response.text)
        self.assertNotIn("<form", response.text)
        self.assertNotIn("autofocus", response.text)
        draft = {"name": "Save reading", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "reading", "kind": "fields", "after": "start", "inputs": {"temperature": 23}},
            {"id": "save", "kind": "action", "after": "reading", "device_id": source, "capability": "insert",
             "inputs": {"collection": "sensors", "value": {"$ref": {"step": "reading", "path": ["result"]}}}},
            {"id": "query", "kind": "action", "after": "save", "device_id": source, "capability": "query",
             "inputs": {"collection": "sensors", "field": "temperature", "comparison": "gte", "filter_value": 20}},
        ]}
        test = self.request("POST", "workflows/test", json={"draft": draft, "mode": "workflow"})
        self.assertEqual(test["status"], "succeeded", test)
        self.assertFalse((self.folder / "databases" / "test-db").exists())

        workflow = self.request("POST", "workflows", json=draft)
        path = f"workflows/{workflow['id']}"
        self.request("POST", path + "/publish", json={"revision": workflow["revision"]})
        self.request("POST", path + "/run")
        query = self.request("GET", path + "/runs")[0]["steps"]["query"]["output"]["result"]
        row, = query["rows"]
        self.assertEqual(row["value"], {"temperature": 23})

        backup = self.action(source, "backup")["action_result"]["backup"]
        added = self.action(source, "insert", collection="sensors", value={"temperature": "23"})["action_result"]
        numeric = self.action(source, "query", collection="sensors", field="temperature",
                              filter_value=23)["action_result"]
        self.assertEqual([item["id"] for item in numeric["rows"]], [row["id"]])
        first = self.action(source, "query", collection="sensors", limit=1)["action_result"]
        self.assertEqual(first["rows"][0]["id"], added["id"])
        second = self.action(source, "query", collection="sensors", before=first["next_cursor"])["action_result"]
        self.assertEqual(second, {"rows": [row], "next_cursor": None})

        updated = self.action(source, "update", collection="sensors", id=row["id"],
                              version=row["version"], value=None)["action_result"]["record"]
        self.assertIsNone(updated["value"])
        stale = self.client.post(f"/api/devices/{source}/actions", json={
            "action": "delete", "parameters": {"collection": "sensors", "id": row["id"], "version": row["version"]},
        })
        self.assertEqual(stale.status_code, 422)
        self.action(source, "delete", collection="sensors", id=row["id"], version=updated["version"])

        safety = self.action(source, "restore", name=backup)["action_result"]["backup"]
        self.assertEqual(self.action(source, "query", collection="sensors")["action_result"]["rows"], [row])
        self.action(source, "restore", name=safety)
        self.assertEqual(self.action(source, "query", collection="sensors")["action_result"]["rows"], [added["record"]])

    def test_sqlite_backup_removal_keeps_records_and_other_backups(self):
        source = self.device("sqlite_database", options={"storage_key": "test-db"})
        record = self.action(source, "insert", collection="sensors", value=23)["action_result"]["record"]
        backup = self.action(source, "backup")["action_result"]["backup"]
        other = self.action(source, "backup")["action_result"]["backup"]
        folder = self.folder / "databases" / "test-db"

        self.assertEqual(self.action(source, "remove_backup", name=backup)["action_result"], {"backup": backup})
        self.assertFalse((folder / "backups" / backup).exists())
        self.assertEqual(self.action(source, "list_backups")["action_result"]["backups"], [other])
        self.assertEqual(self.action(source, "query", collection="sensors")["action_result"]["rows"], [record])

        for name in (backup, "../records.sqlite3", "../backups/" + other, "records.sqlite3"):
            with self.subTest(name=name):
                response = self.client.post(f"/api/devices/{source}/actions", json={
                    "action": "remove_backup", "parameters": {"name": name},
                })
                self.assertEqual(response.status_code, 422)
                self.assertIn("Choose an existing backup", response.json()["detail"])
        self.assertTrue((folder / "records.sqlite3").is_file())
        self.assertTrue((folder / "backups" / other).is_file())

    def test_http_response_body_is_scoped_to_action_output(self):
        http = self.device("http_json_source", options={"url": "https://example.invalid", "interval_seconds": 0})
        state = {**main.manager.describe(http), "action_result": {"status_code": 200, "response_body": {"enabled": True}}}
        with patch.object(main, "enqueue_event") as enqueue:
            result = self.client.portal.call(main.publish_action, http, "request", state)
        self.assertEqual(result["response_body"], {"enabled": True})
        enqueue.assert_called_once_with(http, "completed_request", {"status_code": 200}, None, ())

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
