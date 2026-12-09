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

from fastapi.testclient import TestClient

from backend import main
from backend.db import connect, initialize_database
from backend.diagnostics import MAX_ENTRIES, RETENTION_SECONDS
from backend.hardware import HardwareManager
from backend.sensor_history import SensorHistory
from backend.timed_triggers import TimedTriggers, next_occurrence, validate_schedule


class RoadmapTests(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {
            "PINPILOT_DB_PATH": str(folder / "pinpilot.db"), "PINPILOT_PLUGIN_DIR": str(folder / "plugins"),
            "PINPILOT_SECRET_KEY": "fixture-only", "PINPILOT_WEB_SETUP": "1",
            "PINPILOT_ENABLE_PYTHON_SCRIPTS": "1", "PINPILOT_ENABLE_NODE_SCRIPTS": "1",
        }))
        self.enterContext(patch.object(main, "manager", HardwareManager("mock")))
        self.client = self.enterContext(TestClient(main.api))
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

    def test_script_helpers_in_preview_and_saved_workflow(self):
        runtimes = [
            ("quickjs", "function run() { return {value: expand(3)} }",
             [("double.js", "const double = n => n * 2;  // helper"),
              ("expand.js", "const expand = n => double(n) + 1;")]),
            ("python", "from expand import expand\ndef run(data): return {'value': expand(3)}",
             [("double.py", "def double(n): return n * 2"),
              ("expand.py", "from double import double\ndef expand(n): return double(n) + 1")]),
        ]
        if shutil.which("node"):
            runtimes.append(
                ("node", "import { expand } from './expand.mjs'; function run() { return {value: expand(3)} }",
                 [("double.mjs", "export const double = n => n * 2;"),
                  ("expand.mjs", "import { double } from './double.mjs'; export const expand = n => double(n) + 1;")])
            )
        for runtime, code, helpers in runtimes:
            with self.subTest(runtime=runtime):
                options = {"runtime": runtime, "code": code, "helper_files": {
                    runtime: [{"name": name, "code": source} for name, source in helpers],
                }}
                url = "/api/plugin-packages/preview/script_source"
                self.assertEqual(self.request("POST", url, {"options": options})["preview"], {"value": 7})
                device = self.request("POST", "/api/devices", {
                    "kind": "script_source", "name": f"{runtime} multi-file script", "options": options,
                })
                flow = self.workflow({"capability": "manual"}, {"device_id": device["id"], "capability": "run"})
                step = self.request("POST", f"/api/workflows/{flow['id']}/run")["steps"]["action"]
                self.assertEqual(step["status"], "succeeded", step)
                self.assertEqual(step["output"]["result"], {"value": 7})
                options["helper_files"][runtime][0]["name"] = "../" + helpers[0][0]
                response = self.client.post(url, json={"options": options})
                self.assertEqual(response.status_code, 422, response.text)
                self.assertIn("Invalid", response.json()["detail"])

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

    def test_active_thresholds_share_reads_and_stop_when_paused(self):
        device = self.request("POST", "/api/devices", {"kind": "dht22", "name": "Temperature", "pin": 17})
        led = self.request("POST", "/api/devices", {"kind": "led", "name": "Alert", "pin": 18})
        self.assertIsNone(main.manager.describe(device["id"])["reading_at"])
        trigger = {"device_id": device["id"], "capability": "__threshold",
                   "inputs": {"port": "temperature_c", "direction": "above", "value": 20, "reset": 19, "seconds": 0}}
        action = {"device_id": led["id"], "capability": "on"}
        with patch.object(main, "run_device_action", wraps=main.run_device_action) as runner:
            first = self.workflow(trigger, action)
            second = self.workflow(trigger, action)
            deadline = time.monotonic() + 1.8
            while time.monotonic() < deadline:
                if all(self.request("GET", f"/api/workflows/{flow['id']}/runs") for flow in (first, second)):
                    break
                time.sleep(.025)
            for flow in (first, second):
                self.assertTrue(self.request("GET", f"/api/workflows/{flow['id']}/runs"))
                self.request("POST", f"/api/workflows/{flow['id']}/pause")
            time.sleep(2.1)
            reads = [call for call in runner.await_args_list if call.args[:2] == (device["id"], "read")]
            self.assertEqual(len(reads), 1)

    def test_clock_history_records_explicit_reads_at_their_observation_time(self):
        device = self.request("POST", "/api/devices", {"kind": "system_clock", "name": "Clock"})
        ident = device["id"]
        path = f"/api/sensors/{ident}/timestamp/history"
        self.request("PUT", path, {"enabled": True, "interval_seconds": 1})
        self.assertEqual(self.request("GET", path)["samples"], [])
        observed = self.request("POST", f"/api/devices/{ident}/actions", {"action": "read"})
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            if self.request("GET", path)["samples"]:
                break
            time.sleep(.05)
        time.sleep(1.05)
        samples = self.request("GET", path)["samples"]
        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0]["at"], observed["last_read_at"])
        self.assertEqual(samples[0]["value"], observed["action_result"]["timestamp"])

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
        response = self.client.post("/api/project/import", json={"project": project})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(len(self.request("GET", "/api/devices")), 1)
        self.assertEqual(self.request("POST", "/api/project/import", {"project": good}), {"devices": 1, "workflows": 1})
        flows = self.request("GET", "/api/workflows")
        self.assertEqual(sum(not flow["enabled"] for flow in flows), 1)


class ScheduleClockTests(unittest.TestCase):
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
