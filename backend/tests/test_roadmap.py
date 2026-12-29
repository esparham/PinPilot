"""Regression checks for the new automation and project paths."""

import json
import logging
import os
import shutil
import tempfile
import time
import unittest
from contextlib import closing
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

import httpx
from fastapi.testclient import TestClient

from backend import main as application
from backend.runtime import service as main
from backend.storage.db import connect, initialize_database
from backend.runtime.diagnostics import MAX_ENTRIES, RETENTION_SECONDS
from backend.devices.hardware import HardwareManager
from backend.tests.plugins.fixtures import READINGS, registered_package
from backend.storage.sensor_history import SensorHistory
from backend.automation.timed_triggers import TimedTriggers, next_occurrence, validate_schedule


class RoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enterClassContext(registered_package(READINGS))

    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {
            "PINPILOT_DB_PATH": str(folder / "pinpilot.db"), "PINPILOT_PLUGIN_DIR": str(folder / "plugins"),
            "PINPILOT_SECRET_KEY": "fixture-only", "PINPILOT_WEB_SETUP": "1",
            "PINPILOT_ENABLE_PYTHON_SCRIPTS": "1", "PINPILOT_ENABLE_NODE_SCRIPTS": "1",
        }))
        self.enterContext(patch.object(main, "manager", HardwareManager("mock")))
        self.client = self.enterContext(TestClient(application.api))
        self.assertEqual(self.client.get("/api/diagnostics/logs").status_code, 401)
        self.request("POST", "/api/auth/setup", {
            "username": "fixture-admin", "password": "fixture-admin-password",
        })

    def request(self, method, path, body=None):
        response = self.client.request(method, path, json=body)
        self.assertLess(response.status_code, 300, response.text)
        return response.json()

    def workflow(self, trigger, action):
        draft = self.request("POST", "/api/workflows", {"name": "Fixture", "steps": [
            {"id": "trigger", "kind": "trigger", **trigger},
            {"id": "action", "kind": "action", "after": "trigger", **action},
        ]})
        return self.request("POST", f"/api/workflows/{draft['id']}/publish", {"revision": draft["revision"]})

    def wait_for_log(self, message, path="/api/diagnostics/logs"):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            feed = self.request("GET", path)
            if any(entry["message"] == message for entry in feed["entries"]):
                return feed
            time.sleep(0.05)
        self.fail(f"Diagnostics did not receive {message!r}")

    def test_device_removal_checks_enabled_published_workflow_actions(self):
        led = self.request("POST", "/api/devices", {"kind": "led", "name": "Status LED", "pin": 17})
        device_path = f"/api/devices/{led['id']}"
        trigger = {"id": "start", "kind": "trigger", "capability": "manual"}
        action = {"id": "light", "kind": "action", "after": "start", "device_id": led["id"], "capability": "on"}

        paths = []
        for name in ("Turn on status LED", "Show ready"):
            draft = self.request("POST", "/api/workflows", {"name": name, "steps": [trigger, action]})
            path = f"/api/workflows/{draft['id']}"
            self.assertTrue(self.request("POST", f"{path}/publish", {"revision": draft["revision"]})["enabled"])
            paths.append(path)

        def check_blocked():
            response = self.client.delete(device_path)
            self.assertEqual(response.status_code, 409, response.text)
            detail = response.json()["detail"]
            self.assertIn("Turn on status LED", detail)
            self.assertIn("Show ready", detail)
            self.assertNotIn("Replacement draft", detail)
            self.assertIn(led["id"], {device["id"] for device in self.request("GET", "/api/devices")})
            self.request("POST", f"{device_path}/output", {"value": False})
            run = self.request("POST", f"{paths[0]}/run")
            self.assertEqual(run["status"], "succeeded", run)
            self.assertTrue(main.manager.describe(led["id"])["value"])

        check_blocked()
        self.request("PUT", paths[0], {"name": "Replacement draft", "revision": 1, "steps": [
            trigger, {"id": "done", "kind": "fields", "after": "start", "inputs": {"ok": True}},
        ]})
        check_blocked()

        spare = self.request("POST", "/api/devices", {"kind": "led", "name": "Spare LED", "pin": 18})
        self.assertEqual(self.client.delete(f"/api/devices/{spare['id']}").status_code, 204)
        self.assertNotIn(spare["id"], {device["id"] for device in self.request("GET", "/api/devices")})
        with self.assertRaises(KeyError):
            main.manager.definition(spare["id"])

        for path in paths:
            self.request("POST", f"{path}/pause")
        self.assertEqual(self.client.delete(device_path).status_code, 204)
        self.assertEqual(self.client.post(f"{paths[0]}/resume").status_code, 422)

    def test_device_removal_checks_published_event_and_threshold_sources(self):
        button = self.request("POST", "/api/devices", {"kind": "button", "name": "Start button", "pin": 17})
        clock = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        finish = {"id": "done", "kind": "fields", "after": "start", "inputs": {"ok": True}}
        for name, device, trigger in (
            ("Button pressed", button, {"capability": "pressed"}),
            ("Time threshold", clock, {"capability": "__threshold",
                                       "inputs": {"port": "timestamp", "direction": "above",
                                                  "value": 20, "reset": 19, "seconds": 0}}),
        ):
            source = {"id": "start", "kind": "trigger", "device_id": device["id"], **trigger}
            draft = self.request("POST", "/api/workflows", {"name": name, "steps": [source, finish]})
            self.request("POST", f"/api/workflows/{draft['id']}/publish", {"revision": draft["revision"]})
            response = self.client.delete(f"/api/devices/{device['id']}")
            self.assertEqual(response.status_code, 409, response.text)
            self.assertIn(name, response.json()["detail"])

    def test_logs_and_script_output_are_bounded_and_separate(self):
        logging.getLogger("backend.test.fixture").warning("token=fixture-secret")
        self.wait_for_log("token=[redacted]")
        with closing(connect()) as db:
            self.assertEqual(db.execute(
                "SELECT message FROM diagnostic_logs WHERE logger = 'backend.test.fixture' ORDER BY id DESC LIMIT 1"
            ).fetchone()[0], "token=[redacted]")
        self.assertEqual(self.request("GET", "/api/diagnostics/runtimes")["python"], "available")
        runtimes = [("python", "def run(data):\n    print('from Python')\n    return {'value': 3}", "from Python")]
        if shutil.which("node"):
            runtimes.append(("node", "function run() { console.log('from Node'); return {value: 3} }", "from Node"))
        for runtime, code, expected in runtimes:
            with self.subTest(runtime=runtime):
                device = self.request("POST", "/api/devices", {
                    "kind": "script_source", "name": f"{runtime} diagnostics script", "options": {"runtime": runtime, "code": code},
                })
                flow = self.workflow({"capability": "manual"}, {"device_id": device["id"], "capability": "run"})
                step = self.request("POST", f"/api/workflows/{flow['id']}/run")["steps"]["action"]
                self.assertEqual(step["status"], "succeeded", step)
                self.assertEqual(step["output"]["result"], {"value": 3})
                self.assertIn(expected, step["script_output"])

    def test_activity_appears_in_diagnostics_log_tail(self):
        path = "/api/diagnostics/logs"
        logging.getLogger("backend.test.fixture").warning("Diagnostics cursor")
        previous = self.wait_for_log("Diagnostics cursor")
        cursor = previous["entries"][-1]["id"]
        with patch.object(logging.getLogger(), "level", logging.ERROR):
            entry = main.log_activity("workflow", "Workflow warning token=fixture-secret", level="warn")

        updates = self.wait_for_log("Workflow warning token=[redacted]",
                                    f"{path}?stream={previous['stream']}&after={cursor}")
        activity_log, = [item for item in updates["entries"] if item["logger"] == "backend.activity.workflow"]
        self.assertEqual(activity_log["at"], entry["at"])
        self.assertEqual(activity_log["level"], "WARNING")
        self.assertEqual(activity_log["message"], "Workflow warning token=[redacted]")

    def test_diagnostics_prunes_by_age_and_count_and_pages_older_logs(self):
        insert = """INSERT INTO diagnostic_logs (at, level, logger, message, traceback)
                    VALUES (?, 'INFO', 'backend.test.fixture', ?, '')"""
        now = time.time()
        with closing(connect()) as db, db:
            db.executemany(insert, ((now, f"Fixture {index}") for index in range(MAX_ENTRIES + 2)))
            db.execute(insert, (now - RETENTION_SECONDS - 60, "Expired fixture"))
        main.log_activity("workflow", "Retention check")
        self.wait_for_log("Retention check")

        with closing(connect()) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM diagnostic_logs").fetchone()[0], MAX_ENTRIES)
            self.assertIsNone(db.execute("SELECT id FROM diagnostic_logs WHERE message = 'Expired fixture'").fetchone())
            oldest = db.execute("SELECT id FROM diagnostic_logs ORDER BY id LIMIT 1").fetchone()[0]

        latest = self.request("GET", "/api/diagnostics/logs?limit=1")
        self.assertEqual(latest["oldest_id"], oldest)
        cursor = latest["entries"][0]["id"]
        older = self.request("GET", f"/api/diagnostics/logs?limit=1&before={cursor}")
        self.assertLess(older["entries"][0]["id"], cursor)
        self.assertEqual(older["entries"][0]["message"], f"Fixture {MAX_ENTRIES + 1}")

    def test_schedule_claims_and_threshold_state_survive_restart(self):
        self.enterContext(patch.object(main.manager, "list_devices", return_value=[]))
        device = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        action = {"device_id": device["id"], "capability": "__record_reading", "inputs": {"port": "timestamp"}}
        scheduled = self.workflow({"capability": "__schedule", "inputs": {"mode": "interval", "minutes": 1}}, action)
        ident = scheduled["id"]
        self.assertGreater(scheduled["next_run"], 0)
        with closing(connect()) as db, db:
            db.execute("UPDATE workflows SET trigger_armed_at=1 WHERE id=?", (ident,))
        triggers = TimedTriggers()
        triggers.last_tick = 119
        self.assertEqual(triggers.scheduled(120)[0][0]["id"], ident)
        triggers = TimedTriggers()
        triggers.last_tick = 119
        self.assertEqual(triggers.scheduled(120), [])
        self.request("POST", f"/api/workflows/{ident}/pause")
        self.assertEqual(triggers.scheduled(180), [])
        threshold = self.workflow({"device_id": device["id"], "capability": "__threshold", "inputs": {
            "port": "timestamp", "direction": "above", "value": 30, "reset": 28, "seconds": 2,
        }}, action)
        self.assertTrue(threshold["enabled"])
        sample = {"id": device["id"], "ports": {"timestamp": 31}, "poll_interval_ms": 1000}
        self.assertEqual(triggers.sensor_events([sample], 0), [])
        self.assertEqual(triggers.sensor_events([sample], 5), [])
        self.assertEqual(triggers.sensor_events([sample], 7)[0][1]["value"], 31)
        triggers = TimedTriggers()
        self.assertEqual(triggers.sensor_events([sample], 8), [])
        self.assertEqual(triggers.sensor_events([{**sample, "ports": {"timestamp": 27}}], 9), [])
        self.assertEqual(triggers.sensor_events([sample], 10), [])
        self.assertEqual(len(triggers.sensor_events([sample], 12)), 1)

    def test_running_sensor_recordings(self):
        self.enterContext(patch.object(main.manager, "list_devices", return_value=[]))
        device = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        device_id = device["id"]
        history = f"/api/sensors/{device_id}/timestamp/history"
        recordings = "/api/sensors/recordings"
        self.assertEqual(self.request("GET", recordings), [])
        self.assertEqual(self.request("GET", history)["interval_seconds"], 60)
        self.assertEqual(self.client.put(history, json={"enabled": True, "interval_seconds": 0}).status_code, 422)
        self.request("PUT", history, {"enabled": True, "interval_seconds": 1})
        self.assertEqual(self.request("GET", recordings), [{"device_id": device_id, "port": "timestamp"}])

        sensor_history = SensorHistory(main.manager.definition, main.manager.describe)
        reading = {"id": device_id, "ports": {"timestamp": 1}}
        start = (int(time.time() // 60) - 20) * 60
        sensor_history.poll([reading], start)
        sensor_history.poll([reading], start + 0.5)
        sensor_history.poll([reading], start + 1)
        result = self.request("GET", history)
        self.assertTrue(result["enabled"])
        self.assertEqual(result["interval_seconds"], 1)
        self.assertEqual([sample["at"] for sample in result["samples"]], [start, start + 1])
        self.assertEqual([sample["interval_seconds"] for sample in result["samples"]], [1, 1])
        self.assertAlmostEqual(result["end"] - result["start"], 24 * 3600)
        self.request("PUT", history, {"enabled": False})
        sensor_history.poll([reading], start + 10)
        self.assertEqual(self.request("GET", recordings), [])
        stopped = self.request("GET", history)
        self.assertEqual(stopped["interval_seconds"], 1)
        self.assertEqual(len(stopped["samples"]), 2)
        self.assertEqual(self.request("PUT", history, {"enabled": True})["interval_seconds"], 1)

    def test_output_history_pages_extrema_and_incremental_updates(self):
        device = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        path = f"/api/sensors/{device['id']}/timestamp/history"
        self.request("PUT", path, {"enabled": False})
        start = int(time.time()) - 7200
        with closing(connect()) as db, db:
            db.executemany("INSERT INTO sensor_samples(device_id,port,at,value) VALUES (?,'timestamp',?,?)",
                           [(device["id"], start + i / 100, i) for i in range(60)])
        sparse = self.request("GET", f"{path}?hours=168")
        self.assertEqual(sparse["chart_bucket_seconds"], 0)
        self.assertEqual([sample["value"] for sample in sparse["chart"]], list(range(60)))
        self.assertEqual(len(sparse["samples"]), 25)
        with closing(connect()) as db, db:
            db.execute("DELETE FROM sensor_samples WHERE device_id=?", (device["id"],))
            db.executemany("INSERT INTO sensor_samples(device_id,port,at,value) VALUES (?,'timestamp',?,?)",
                           [(device["id"], start + i / 100, i % 53) for i in range(1200)])
        head = self.request("GET", f"{path}?since={sparse['end']}&chart_bucket_seconds=0")
        self.assertEqual(head["chart_start"], head["start"])
        self.assertEqual(len(head["samples"]), 25)
        self.assertGreater(len(head["chart"]), 25)
        self.assertLessEqual(len(head["chart"]), 964)
        self.assertEqual({min(s["value"] for s in head["chart"]), max(s["value"] for s in head["chart"])},
                         {0, 52})
        cursor = head["samples"][0]
        older = self.request("GET", f"{path}?before_at={cursor['at']}&before_id={cursor['id']}&end_at={head['end']}")
        self.assertEqual(older["chart"], [])
        self.assertEqual(older["sample_ids"], list(range(cursor["id"] - 25, cursor["id"])))
        self.assertTrue(older["has_older"])
        known = ",".join(f"{row['id']}@{row['at']}" for row in head["samples"])
        refresh = f"{path}?since={head['end']}&known={known}&chart_bucket_seconds={head['chart_bucket_seconds']}"
        delta = self.request("GET", refresh)
        self.assertEqual(delta["samples"], [])
        self.assertEqual(delta["chart"], [])
        self.assertEqual(delta["sample_ids"], head["sample_ids"])
        with closing(connect()) as db, db:
            db.execute("INSERT INTO sensor_samples(device_id,port,at,value) VALUES (?,'timestamp',?,?)",
                       (device["id"], time.time(), 1234))
        delta = self.request("GET", refresh)
        self.assertEqual([s["value"] for s in delta["samples"]], [1234])
        self.assertNotEqual(delta["chart_bucket_seconds"], head["chart_bucket_seconds"])
        self.assertEqual(delta["chart_start"], delta["start"])
        self.assertEqual(delta["chart"][-1]["value"], 1234)
        self.assertEqual(self.client.delete(path).status_code, 204)
        cleared = self.request("GET", f"{path}?since={head['end']}&known={known}")
        self.assertEqual(cleared["chart_start"], cleared["start"])
        self.assertEqual(cleared["sample_ids"], [])
        self.assertEqual(self.client.get(f"{path}?before_id=1").status_code, 422)

    def test_history_can_follow_a_measurement_action_without_a_workflow(self):
        device = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        history = f"/api/sensors/{device['id']}/timestamp/history"
        self.assertEqual(self.request("GET", history)["polling_interval_ms"], 1000)
        self.request("PUT", history, {"enabled": False, "interval_seconds": 30})
        self.request("PUT", history, {"enabled": True, "use_polling_interval": True})
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            result = self.request("GET", history)
            if len(result["samples"]) >= 2:
                break
            time.sleep(0.05)
        self.assertTrue(result["use_polling_interval"])
        self.assertEqual(result["interval_seconds"], 30)
        self.assertGreaterEqual(len(result["samples"]), 2)
        self.assertEqual(result["samples"][0]["published"], 0)
        self.assertEqual(result["samples"][0]["interval_seconds"], 1)
        self.assertGreater(result["samples"][1]["at"] - result["samples"][0]["at"], 0.75)
        stopped = self.request("PUT", history, {"enabled": False})
        self.assertTrue(stopped["use_polling_interval"])
        custom = self.request("PUT", history, {"enabled": False, "use_polling_interval": False})
        self.assertFalse(custom["use_polling_interval"])
        self.assertEqual(custom["interval_seconds"], 30)

    def test_custom_interval_history_samples_without_a_workflow(self):
        device = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        history = f"/api/sensors/{device['id']}/timestamp/history"
        recording = self.request("PUT", history, {
            "enabled": True, "interval_seconds": 1, "use_polling_interval": False,
        })
        self.assertTrue(recording["enabled"])
        self.assertFalse(recording["use_polling_interval"])

        deadline = time.monotonic() + 5
        samples = []
        while time.monotonic() < deadline:
            samples = self.request("GET", history)["samples"]
            if len(samples) >= 2:
                break
            time.sleep(0.05)
        self.assertGreaterEqual(len(samples), 2)
        first, second = samples[:2]
        self.assertGreater(second["value"], first["value"])
        self.assertGreaterEqual(second["at"] - first["at"], 1)
        self.assertEqual([first["interval_seconds"], second["interval_seconds"]], [1, 1])

    def test_sensor_samples_without_a_workflow_and_shares_reads_with_thresholds(self):
        led = self.request("POST", "/api/devices", {"kind": "led", "name": "Alert", "pin": 18})
        action = {"device_id": led["id"], "capability": "on"}
        reads = []
        run_device_action = main.run_device_action

        async def track_action(device_id, action_name, *args, **kwargs):
            if action_name == "read":
                reads.append((device_id, time.monotonic(), kwargs.get("background", False)))
            return await run_device_action(device_id, action_name, *args, **kwargs)

        with patch.object(main, "run_device_action", side_effect=track_action):
            device = self.request("POST", "/api/devices", {"kind": "fixture_sampled_readings", "name": "Sensor"})
            ident = device["id"]
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline and main.manager.describe(ident)["reading_at"] is None:
                time.sleep(.025)
            initial = main.manager.describe(ident)["reading_at"]
            self.assertIsNotNone(initial)
            self.assertEqual(main.manager.describe(ident)["ports"]["value"], 0)
            trigger = {"device_id": ident, "capability": "__threshold",
                       "inputs": {"port": "value", "direction": "below", "value": 0.2, "reset": 0.4, "seconds": 0}}
            first = self.workflow(trigger, action)
            second = self.workflow(trigger, action)
            completed = self.workflow({"device_id": ident, "capability": "completed_read"}, action)
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                if all(self.request("GET", f"/api/workflows/{flow['id']}/runs") for flow in (first, second)):
                    break
                time.sleep(.025)
            for flow in (first, second):
                self.assertTrue(self.request("GET", f"/api/workflows/{flow['id']}/runs"))
                self.request("POST", f"/api/workflows/{flow['id']}/pause")
            last = main.manager.describe(ident)["reading_at"]
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline and main.manager.describe(ident)["reading_at"] == last:
                time.sleep(.025)
            self.assertGreater(main.manager.describe(ident)["reading_at"], last)
            started = [at for device, at, _ in reads if device == ident]
            self.assertGreaterEqual(len(started), 2)
            self.assertTrue(all(background for device, _, background in reads if device == ident))
            # Both workflows share the sensor's two-second sampling cadence.
            for before, after in zip(started, started[1:]):
                self.assertGreaterEqual(after - before, 1.8)
            self.assertEqual(self.request("GET", f"/api/workflows/{completed['id']}/runs"), [])

    def test_plugin_draft_simulates_gpio_while_live_mode_keeps_running(self):
        led = self.request("POST", "/api/devices", {
            "kind": "led", "name": "Live light", "pins": [17], "options": {"initial_value": 1},
        })
        flow = self.workflow({"capability": "manual"}, {"device_id": led["id"], "capability": "on"})
        manifest = {
            "protocol": 2, "plugin_id": "draft-led", "name": "Draft LED", "version": "1.0.0", "entry": "plugin.py",
            "devices": [{"kind": "draft_led", "name": "Draft LED", "category": "hardware",
                         "pin_roles": ["digital_out"], "outputs": [{"name": "enabled", "type": "boolean"}]}],
        }
        source = (
            "from gpiozero import PWMLED\n"
            "from gpiozero.pins.mock import MockPWMPin\n"
            "light = PWMLED(17)\n"
            "def open_device(kind, options, context):\n"
            "    assert context.mock and isinstance(light.pin, MockPWMPin)\n"
            "    context.publish({'enabled': light.is_lit})\n"
            "    return light\n"
        )
        with patch.object(main.manager, "mock", False), patch.dict(os.environ, {
            "PINPILOT_GPIO_MODE": "real", "GPIOZERO_PIN_FACTORY": "native",
        }):
            result = self.request("POST", "/api/plugin-development/test", {
                "files": {"plugin.json": json.dumps(manifest), "plugin.py": source},
                "kind": "draft_led", "operation": "open", "pins": [17],
            })
            self.assertIsNone(result["error"])
            self.assertEqual(result["state"], {"enabled": False})
            self.assertEqual(self.request("GET", "/api/board")["gpio_mode"], "real")
            self.assertEqual(main.manager.describe(led["id"])["value"], 1)
            self.assertEqual(self.request("POST", f"/api/workflows/{flow['id']}/run")["status"], "succeeded")

    def test_replay_blocks_hardware_and_rollback_preserves_draft(self):
        led = self.request("POST", "/api/devices", {"kind": "led", "name": "Fixture light", "pins": [17]})
        flow = self.workflow({"capability": "manual"}, {"device_id": led["id"], "capability": "on"})
        path = f"/api/workflows/{flow['id']}"
        result = self.request("POST", "/api/workflows/test", {
            "draft": flow["draft"], "mode": "step", "step_id": "action", "replay": True,
        })
        self.assertIn("fixture", result["steps"]["action"]["error"])
        result = self.request("POST", "/api/workflows/test", {
            "draft": flow["draft"], "mode": "step", "step_id": "action", "replay": True,
            "previous": {"action": {"state": {"value": True}}},
        })
        self.assertEqual(result["status"], "succeeded")
        self.assertFalse(main.manager.describe(led["id"])["value"])
        draft = self.request("PUT", path, {**flow["draft"], "name": "New draft", "revision": flow["revision"]})
        self.request("POST", f"{path}/pause")
        restored = self.request("POST", f"{path}/revisions/{flow['published_revision']}/restore", {"revision": draft["revision"]})
        self.assertFalse(restored["enabled"])
        self.assertEqual(restored["draft"]["name"], "New draft")
        self.assertGreater(restored["published_revision"], flow["published_revision"])

    def test_device_names_are_unique_across_sources_and_hardware(self):
        led_payload = {"kind": "led", "name": "Fixture light", "pins": [17]}
        led = self.request("POST", "/api/devices", led_payload)
        source_payload = {"kind": "system_clock", "name": "  FIXTURE LIGHT  "}
        self.assertEqual(self.client.post("/api/devices", json=source_payload).status_code, 409)

        source = self.request("POST", "/api/devices", {**source_payload, "name": "  Clock  "})
        self.assertEqual(source["name"], "Clock")
        self.request("PUT", f"/api/devices/{led['id']}", led_payload)
        response = self.client.put(f"/api/devices/{led['id']}", json={**led_payload, "name": "clock"})
        self.assertEqual(response.status_code, 409)

    def test_project_conflict_and_failed_import_leave_pin_available(self):
        led = self.request("POST", "/api/devices", {"kind": "led", "name": "Fixture light", "pins": [17]})
        self.workflow({"capability": "manual"}, {"device_id": led["id"], "capability": "on"})
        project = self.request("GET", "/api/project/export")
        self.assertTrue(self.request("POST", "/api/project/preview", {"project": project})["errors"])
        project["devices"][0]["pins"] = [18]
        self.assertIn("already uses this name", " ".join(
            self.request("POST", "/api/project/preview", {"project": project})["errors"]
        ))
        project["devices"][0]["name"] = "Imported light"
        published = project["workflows"][0]["published"]
        good = json.loads(json.dumps(project))
        published["steps"][1]["capability"] = "unavailable_action"
        for mapping in ({}, {project["devices"][0]["id"]: led["id"]}):
            with self.subTest(mapping=mapping):
                payload = {"project": project, "mapping": mapping}
                preview = self.request("POST", "/api/project/preview", payload)
                self.assertEqual(preview["errors"], ["Fixture: 'action' references an unavailable device capability"])
                response = self.client.post("/api/project/import", json=payload)
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json()["detail"], preview["errors"][0])
        self.assertEqual(len(self.request("GET", "/api/devices")), 1)
        self.assertEqual(self.request("POST", "/api/project/preview", {"project": good})["errors"], [])
        self.assertEqual(self.request("POST", "/api/project/import", {"project": good}), {"devices": 1, "workflows": 1})
        flows = self.request("GET", "/api/workflows")
        self.assertEqual(sum(not flow["enabled"] for flow in flows), 1)

    def test_project_round_trip_preserves_outbound_webhook_request(self):
        target = "https://example.test/events?format=compact&tag=a%2Bb&tag=second"
        headers = {"X-Request-Format": "compact"}
        flow = self.workflow({"capability": "manual"}, {
            "capability": "__webhook_send",
            "inputs": {
                "url": target + "&%74oken=query-secret",
                "headers": {**headers, "AUTHORIZATION": "Bearer header-secret", "X-Api-Key": "header-secret"},
            },
        })
        draft = flow["draft"]
        draft_target = "https://example.test/events?format=pretty"
        draft["steps"][1]["inputs"] = {"url": draft_target, "headers": {"X-Request-Format": "pretty"}}
        self.request("PUT", f"/api/workflows/{flow['id']}", {**draft, "revision": flow["revision"]})

        project = self.request("GET", "/api/project/export")
        snapshot = project["workflows"][0]
        self.assertEqual(snapshot["draft"]["steps"][1]["inputs"], draft["steps"][1]["inputs"])
        self.assertEqual(snapshot["published"]["steps"][1]["inputs"], {"url": target, "headers": headers})
        payload = {"project": project}
        self.assertEqual(self.request("POST", "/api/project/preview", payload)["errors"], [])
        self.assertEqual(self.request("POST", "/api/project/import", payload), {"devices": 0, "workflows": 1})
        imported = next(row for row in self.request("GET", "/api/workflows") if row["id"] != flow["id"])
        self.assertFalse(imported["enabled"])
        self.assertEqual(imported["draft"]["steps"][1]["inputs"], draft["steps"][1]["inputs"])

        path = f"/api/workflows/{imported['id']}"
        self.request("POST", f"{path}/resume")
        with patch.object(httpx.HTTPTransport, "handle_request", autospec=True,
                          return_value=httpx.Response(202, json={})) as send:
            result = self.request("POST", f"{path}/run")
            self.assertEqual(result["status"], "succeeded", result)
        send.assert_called_once()
        request = send.call_args.args[1]
        self.assertEqual(request.method, "POST")
        self.assertEqual(str(request.url), target)
        self.assertEqual(request.headers["X-Request-Format"], headers["X-Request-Format"])
        self.assertNotIn("Authorization", request.headers)
        self.assertNotIn("X-Api-Key", request.headers)


class ScheduleClockTests(unittest.TestCase):
    def test_delayed_tick_claims_every_due_occurrence(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {"PINPILOT_DB_PATH": str(directory / "pinpilot.db")}))
        initialize_database()
        published = json.dumps({"steps": [{"kind": "trigger", "inputs": {
            "mode": "interval", "amount": 1, "unit": "seconds",
        }}]})
        with closing(connect()) as db, db:
            db.execute(
                """INSERT INTO workflows
                   (id, draft_json, published_json, published_revision, enabled, trigger_event, trigger_armed_at)
                   VALUES (?, ?, ?, 1, 1, '__schedule', 60)""",
                ("scheduled", published, published),
            )

        triggers = TimedTriggers()
        triggers.last_tick = 60
        self.assertEqual(
            [payload["scheduled_at"] for _, payload in triggers.scheduled(63.1)],
            ["1970-01-01T00:01:01+00:00", "1970-01-01T00:01:02+00:00", "1970-01-01T00:01:03+00:00"],
        )
        self.assertEqual(triggers.scheduled(63.9), [])
        self.assertEqual(
            [payload["scheduled_at"] for _, payload in triggers.scheduled(64)],
            ["1970-01-01T00:01:04+00:00"],
        )

    def test_reports_retired_timer_once_without_creating_a_workflow(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {"PINPILOT_DB_PATH": str(directory / "pinpilot.db")}))
        initialize_database()
        with closing(connect()) as db, db:
            db.execute("DELETE FROM settings WHERE key='retired_plugin_timers'")
            config = {"options": {"url": "http://localhost", "interval_seconds": 2}}
            db.execute("INSERT INTO devices(id,name,kind,config_json) VALUES(?,?,?,?)",
                       ("sample", "Sample", "http_json_source", json.dumps(config)))
        initialize_database()
        initialize_database()
        with closing(connect()) as db:
            report = db.execute("SELECT value FROM settings WHERE key='retired_plugin_timers'").fetchone()[0]
            self.assertEqual(json.loads(report), [{"id": "sample", "name": "Sample", "interval_seconds": 2.0, "action": "request"}])
            config = db.execute("SELECT config_json FROM devices WHERE id='sample'").fetchone()[0]
            self.assertEqual(json.loads(config)["options"], {"url": "http://localhost"})
            self.assertEqual(db.execute("SELECT COUNT(*) FROM workflows").fetchone()[0], 0)

    def test_intervals_and_weekly_local_time(self):
        for config, expected in (
            ({"mode": "interval", "amount": 5, "unit": "seconds"}, 125),
            ({"mode": "interval", "amount": 2, "unit": "minutes"}, 240),
            ({"mode": "interval", "amount": 2, "unit": "hours"}, 7200),
            ({"mode": "interval", "minutes": 2}, 240),
        ):
            with self.subTest(config=config):
                validate_schedule(config)
                self.assertEqual(next_occurrence(config, 120), expected)

        zone = ZoneInfo("Europe/Berlin")
        weekly = {"mode": "weekly", "weekday": 6, "at": "02:30", "timezone": zone.key}
        validate_schedule(weekly)
        saturday = datetime(2026, 3, 28, 12, tzinfo=zone)
        expected = datetime(2026, 4, 5, 2, 30, tzinfo=zone)
        self.assertEqual(next_occurrence(weekly, saturday.timestamp()), expected.timestamp())
        self.assertEqual(next_occurrence(weekly, expected.timestamp()),
                         datetime(2026, 4, 12, 2, 30, tzinfo=zone).timestamp())
        for invalid in ({**weekly, "weekday": 7}, {"mode": "interval", "amount": 0, "unit": "seconds"}):
            with self.assertRaises(ValueError):
                validate_schedule(invalid)

    def test_monthly_schedule_skips_short_months_and_rolls_over(self):
        zone = ZoneInfo("Europe/Berlin")
        monthly = {"mode": "monthly", "day": 31, "at": "09:00", "timezone": zone.key}
        validate_schedule(monthly)
        for start, expected in (
            ((2026, 1, 31), (2026, 3, 31)),
            ((2026, 12, 31), (2027, 1, 31)),
        ):
            self.assertEqual(next_occurrence(monthly, datetime(*start, 9, tzinfo=zone).timestamp()),
                             datetime(*expected, 9, tzinfo=zone).timestamp())
        with self.assertRaises(ValueError):
            validate_schedule({**monthly, "day": 32})

    def test_daylight_saving_and_legacy_database_upgrade(self):
        zone = ZoneInfo("Europe/Berlin")
        daily = {"mode": "daily", "at": "02:30", "timezone": zone.key}
        spring = datetime(2026, 3, 29, 0, tzinfo=zone)
        self.assertEqual(datetime.fromtimestamp(next_occurrence(daily, spring.timestamp()), zone).day, 30)
        first = datetime(2026, 10, 25, 2, 30, tzinfo=zone, fold=0)
        self.assertEqual(datetime.fromtimestamp(next_occurrence(daily, first.timestamp()), zone).day, 26)
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"PINPILOT_DB_PATH": f"{folder}/test.db"}):
            with closing(connect()) as db, db:
                db.execute("""CREATE TABLE workflows (id TEXT PRIMARY KEY, draft_json TEXT,
                           revision INTEGER, published_json TEXT, published_revision INTEGER,
                           enabled INTEGER, trigger_device_id TEXT, trigger_event TEXT)""")
                db.execute("INSERT INTO workflows VALUES('legacy','{}',3,'{}',2,1,NULL,'manual')")
                db.execute("CREATE TABLE devices (id TEXT PRIMARY KEY, kind TEXT, config_json TEXT, state_json TEXT)")
                db.execute("INSERT INTO devices VALUES('legacy', 'sensor', '{}', '{}')")
                db.execute("CREATE TABLE sensor_recording (device_id TEXT, port TEXT, PRIMARY KEY(device_id, port))")
                db.execute("INSERT INTO sensor_recording VALUES('legacy', 'sensor')")
                db.execute("""CREATE TABLE sensor_samples (device_id TEXT, port TEXT, bucket INTEGER,
                           at REAL, value REAL, unit TEXT, PRIMARY KEY(device_id, port, bucket))""")
                db.execute("INSERT INTO sensor_samples VALUES('legacy', 'sensor', 10, 603.25, 4, NULL)")
            initialize_database()
            initialize_database()
            with closing(connect()) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM diagnostic_logs").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT trigger_armed_at FROM workflows").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT revision FROM workflow_revisions").fetchone()[0], 2)
                self.assertEqual(tuple(db.execute("SELECT enabled, interval_seconds FROM sensor_recording").fetchone()), (1, 60))
                self.assertEqual(tuple(db.execute("SELECT bucket, at, interval_seconds FROM sensor_samples").fetchone()),
                                 (603, 603.25, 60))
