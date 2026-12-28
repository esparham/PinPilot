import asyncio
import io
import json
import os
import tempfile
import threading
import unittest
from collections import deque
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import ANY, call, patch

from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

from backend import cli, main as application
from backend.runtime import diagnostics, service as main
from backend.security.auth import COOKIE_NAME, create_session, require_user, secret_key
from backend.automation.models import WEBHOOK_TRIGGER
from backend.storage.db import connect, get_db_path, initialize_database


class HealthTests(unittest.TestCase):
    def test_health_uses_the_assembled_app_version(self):
        response = TestClient(application.api).get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "status": "ok", "gpio_mode": "mock", "version": application.api.version,
        })


    def test_system_overview_requires_authentication_and_reports_resources(self):
        client = TestClient(application.api)
        self.assertEqual(client.get("/api/system/overview").status_code, 401)
        with patch.dict(application.api.dependency_overrides, {require_user: lambda: {"id": "test"}}):
            response = client.get("/api/system/overview")
        self.assertEqual(response.status_code, 200)
        reading = response.json()
        self.assertEqual(reading["version"], application.api.version)
        self.assertIn("mqtt_status", reading)
        for name in ("cpu_percent", "memory_percent", "disk_percent"):
            if reading[name] is not None:
                self.assertGreaterEqual(reading[name], 0)
                self.assertLessEqual(reading[name], 100)
        for name in ("temperature_c", "uptime_seconds"):
            self.assertIn(name, reading)

    def test_workflow_mqtt_stores_only_the_saved_credential_reference(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(os.environ, {"PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db"),
                                    "PINPILOT_PLUGIN_DIR": str(Path(directory) / "plugins"),
                                    "PINPILOT_SECRET_KEY": "isolated-mqtt-test-key"}),
            patch.dict(application.api.dependency_overrides, {require_user: lambda: {"id": "test"}}),
            patch.object(main.mqtt, "close"),
            patch.object(main, "start_workflow_mqtt"),
        ):
            initialize_database()
            client = TestClient(application.api)
            credential = client.post("/api/credentials", json={"name": "Broker", "secret": "mqtt-test-password"})
            self.assertEqual(credential.status_code, 201)
            credential_id = credential.json()["id"]
            endpoint = "/api/settings/workflow-mqtt"
            settings = {"enabled": True, "host": "localhost", "username": "mqtt", "password_credential_id": credential_id}
            response = client.put(endpoint, json=settings)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), client.get(endpoint).json())
            self.assertNotIn("password", response.json())
            self.assertFalse(response.json()["has_password"])
            self.assertEqual(json.loads(main.get_setting("workflow_mqtt")), {**settings, "port": None, "tls": False})

            rejected = client.put(endpoint, json={**settings, "password_credential_id": "missing"})
            self.assertEqual(rejected.status_code, 422)
            self.assertEqual(client.get(endpoint).json()["password_credential_id"], credential_id)

    def test_workflow_mqtt_reuses_host_password_for_matching_broker(self):
        password = "host-mqtt-test-password"
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(os.environ, {
                "PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db"),
                "PINPILOT_SECRET_KEY": "isolated-mqtt-test-key",
                "PINPILOT_MQTT_HOST": "broker.local",
                "PINPILOT_MQTT_PORT": "1883",
                "PINPILOT_MQTT_TLS": "0",
                "PINPILOT_MQTT_USERNAME": "mqtt",
                "PINPILOT_MQTT_PASSWORD": password,
            }),
            patch.dict(application.api.dependency_overrides, {require_user: lambda: {"id": "test"}}),
            patch("backend.api.system.test_connection", return_value=None) as test_connection,
            patch.object(main.mqtt, "close"),
            patch.object(main.mqtt, "start") as start,
        ):
            initialize_database()
            client = TestClient(application.api)
            endpoint = "/api/settings/workflow-mqtt"
            prefilled = client.get(endpoint).json()
            self.assertEqual(prefilled.pop("source"), "host")
            prefilled.pop("has_password")
            self.assertNotIn("password", prefilled)
            payload = {**prefilled, "password": None}

            for changes, expected_password in (
                ({}, password),
                ({"port": None}, password),
                ({"host": "other.local"}, None),
                ({"port": 2883}, None),
                ({"tls": True}, None),
                ({"username": "other"}, None),
                ({"password": ""}, None),
            ):
                with self.subTest(changes=changes):
                    response = client.post(f"{endpoint}/test", json={**payload, **changes})
                    self.assertEqual(response.json(), {"ok": True, "error": None})
                    self.assertEqual(test_connection.call_args.args[0].password_value(), expected_password)

            response = client.put(endpoint, json=payload)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["source"], "app")
            self.assertTrue(response.json()["has_password"])
            self.assertNotIn(password, main.get_setting("workflow_mqtt"))
            self.assertEqual(start.call_args.args[1].password_value(), password)

            response = client.put(endpoint, json={**payload, "password": ""})
            self.assertEqual(response.status_code, 200)
            self.assertFalse(response.json()["has_password"])
            self.assertIsNone(start.call_args.args[1].password_value())
            self.assertEqual(client.post(f"{endpoint}/test", json=payload).status_code, 200)
            self.assertIsNone(test_connection.call_args.args[0].password_value())


class DefaultStatePathTests(unittest.TestCase):
    def test_module_moves_preserve_default_database_and_secret_locations(self):
        data = Path(__file__).resolve().parents[1] / "data"
        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(Path, "mkdir"),
            patch.object(Path, "read_bytes", autospec=True, return_value=b"fixture-secret") as read,
        ):
            self.assertEqual(get_db_path(), data / "pinpilot.db")
            self.assertEqual(secret_key(), b"fixture-secret")
            read.assert_called_once_with(data / "secret.key")


class RecoveryTests(unittest.TestCase):
    def test_local_setup_and_reset_preserve_data_and_revoke_sessions(self):
        old_password, new_password = "fixture-password-one", "fixture-password-two"
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {
            "PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db"),
            "PINPILOT_SECRET_KEY": "isolated-test-key",
            "PINPILOT_WEB_SETUP": "0",
        }), redirect_stdout(io.StringIO()) as output, redirect_stderr(io.StringIO()):
            client = TestClient(application.api)
            login = {"username": "fixture-admin", "password": old_password}
            self.assertEqual(client.post("/api/auth/setup", json=login).status_code, 403)
            with patch.object(cli, "getpass", side_effect=[old_password, old_password]):
                self.assertEqual(cli.main(["admin", "init", "fixture-admin"]), 0)
            with patch.object(cli, "getpass", side_effect=[new_password, new_password]):
                self.assertEqual(cli.main(["admin", "init", "second-admin"]), 1)
            self.assertEqual(cli.main(["admin", "list"]), 0)
            self.assertIn("fixture-admin", output.getvalue().splitlines())
            self.assertFalse(client.get("/api/auth/session").json()["setup_required"])
            self.assertEqual(client.post("/api/auth/login", json=login).status_code, 200)
            token = client.cookies.get(COOKIE_NAME)
            with connect() as db:
                user = db.execute("SELECT id,password_hash FROM users").fetchone()
                db.execute("INSERT INTO settings(key,value) VALUES('fixture','preserved')")

            with patch.object(cli, "getpass", side_effect=[new_password, old_password]):
                self.assertEqual(cli.main(["admin", "reset-password"]), 1)
            self.assertTrue(client.get("/api/auth/session").json()["authenticated"])
            with patch.object(cli, "getpass", side_effect=[new_password, new_password]):
                self.assertEqual(cli.main(["admin", "reset-password"]), 0)
            self.assertIsNone(create_session(user["id"], user["password_hash"]))
            self.assertIsNotNone(token)
            self.assertFalse(client.get("/api/auth/session").json()["authenticated"])
            self.assertEqual(client.post("/api/auth/login", json=login).status_code, 401)
            self.assertEqual(client.post("/api/auth/login", json={**login, "password": new_password}).status_code, 200)
            with connect() as db:
                self.assertEqual(db.execute("SELECT value FROM settings WHERE key='fixture'").fetchone()[0], "preserved")


class DeviceSetupTests(unittest.IsolatedAsyncioTestCase):
    async def test_driver_open_failure_is_returned_and_logged(self):
        error = "[Errno 2] No such file or directory: '/dev/spidev0.0'"
        payload = {"name": "SPI reader", "kind": "spi_custom", "pins": [10, 9, 11, 8]}
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict("os.environ", {
                "PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db"),
                "PINPILOT_SECRET_KEY": "isolated-test-key",
                "PINPILOT_WEB_SETUP": "1",
            }),
            patch.object(diagnostics, "pending", deque()),
        ):
            initialize_database()
            async with AsyncClient(transport=ASGITransport(app=application.api), base_url="http://testserver") as client:
                setup = await client.post("/api/auth/setup", json={
                    "username": "fixture-admin", "password": "fixture-admin-password",
                })
                self.assertEqual(setup.status_code, 201)
                with patch.object(main.manager, "add_device", side_effect=ValueError(error)):
                    response = await client.post("/api/devices", json=payload)
                self.assertEqual(response.status_code, 409)
                self.assertEqual(response.json(), {"detail": error})
                self.assertEqual((await client.get("/api/devices")).json(), [])
                self.assertTrue(diagnostics.flush_logs())
                entries = (await client.get("/api/diagnostics/logs")).json()["entries"]
            self.assertIn(
                ("WARNING", f"Could not add device 'SPI reader' (spi_custom): {error}"),
                [(entry["level"], entry["message"]) for entry in entries],
            )


class WebhookTests(unittest.IsolatedAsyncioTestCase):
    async def test_published_webhook_passes_payload_to_send_action(self):
        target = "https://example.test/events"
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {
            "PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db"),
            "PINPILOT_SECRET_KEY": "isolated-test-key",
            "PINPILOT_WEB_SETUP": "1",
        }):
            initialize_database()
            async with AsyncClient(transport=ASGITransport(app=application.api), base_url="http://testserver") as client:
                setup = await client.post("/api/auth/setup", json={
                    "username": "fixture-admin", "password": "fixture-admin-password",
                })
                self.assertEqual(setup.status_code, 201)
                created = await client.post("/api/workflows", json={"name": "Webhook", "steps": [
                    {"id": "start", "kind": "trigger", "capability": WEBHOOK_TRIGGER},
                    {"id": "show", "kind": "show", "after": "start",
                     "inputs": {"value": {"$ref": {"step": "start", "path": ["payload"]}}}},
                    {"id": "send", "kind": "action", "after": "start", "capability": main.WEBHOOK_SEND,
                     "inputs": {"url": target, "body": {"$ref": {"step": "start", "path": ["payload"]}}}},
                ]})
                self.assertEqual(created.status_code, 200, created.text)
                workflow_path = f"/api/workflows/{created.json()['id']}"
                published = await client.post(f"{workflow_path}/publish", json={"revision": created.json()["revision"]})
                self.assertEqual(published.status_code, 200, published.text)
                credentials = await client.get(f"{workflow_path}/webhook")
                self.assertEqual(credentials.status_code, 200, credentials.text)
                path = credentials.json()["path"]
                headers = {"X-PinPilot-Token": credentials.json()["token"]}
                with (
                    patch.object(main, "request_sample", return_value={"ok": True, "status_code": 202}) as send,
                    patch.object(main.sio, "emit") as emit,
                ):
                    self.assertEqual((await client.post(path, json={"value": True})).status_code, 401)
                    self.assertEqual((await client.post(path, json=[], headers=headers)).status_code, 422)
                    response = await client.post(path, json={"value": True}, headers=headers)
                    self.assertEqual(response.status_code, 204, response.text)
                    history = await client.get(f"{workflow_path}/runs", params={"limit": 1})
                    self.assertEqual(history.status_code, 200, history.text)
                    self.assertEqual(history.json()[0]["steps"]["show"]["output"], {"result": {"value": True}})
                    send.assert_called_once_with({"url": target, "method": "POST"},
                                                 {"url": target, "body": {"value": True}})
                    self.assertEqual((await client.post(f"{workflow_path}/pause")).status_code, 200)
                    self.assertEqual((await client.post(path, json={}, headers=headers)).status_code, 404)
                    receipts = [event for event in emit.await_args_list if event.args[0] == "workflow_webhook_received"]
                    self.assertEqual(receipts, [call("workflow_webhook_received", {
                        "workflow_id": created.json()["id"], "received_at": ANY, "payload": {"value": True},
                    })])


class LifespanTests(unittest.IsolatedAsyncioTestCase):
    async def test_shutdown_waits_for_in_flight_poll_before_closing_devices(self):
        loop = asyncio.get_running_loop()
        started = asyncio.Event()
        release = threading.Event()
        order = []

        def poll():
            loop.call_soon_threadsafe(started.set)
            if not release.wait(timeout=5):
                raise TimeoutError("Test did not release the poll")
            order.append("poll finished")
            return []

        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict("os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db")}),
            patch.object(main.manager, "list_devices", side_effect=poll),
            patch.object(main.manager, "close", side_effect=lambda: order.append("devices closed")),
            patch.dict(main.v2.KINDS, clear=True),
        ):
            lifespan = main.lifespan(application.api)
            await lifespan.__aenter__()
            try:
                await asyncio.wait_for(started.wait(), timeout=2)
            finally:
                shutdown = asyncio.create_task(lifespan.__aexit__(None, None, None))
                try:
                    await asyncio.wait({shutdown}, timeout=0.05)
                finally:
                    release.set()
                    await shutdown

        self.assertEqual(order, ["poll finished", "devices closed"])
