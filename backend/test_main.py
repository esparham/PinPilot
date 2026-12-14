import asyncio
import io
import tempfile
import threading
import unittest
from collections import deque
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import ANY, call, patch

from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

from backend import cli, diagnostics, main
from backend.auth import COOKIE_NAME, create_session
from backend.db import connect, initialize_database


class RecoveryTests(unittest.TestCase):
    def test_local_setup_and_reset_preserve_data_and_revoke_sessions(self):
        old_password, new_password = "fixture-password-one", "fixture-password-two"
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {
            "PINPILOT_DB_PATH": str(Path(directory) / "pinpilot.db"),
            "PINPILOT_SECRET_KEY": "isolated-test-key",
            "PINPILOT_WEB_SETUP": "0",
        }), redirect_stdout(io.StringIO()) as output, redirect_stderr(io.StringIO()):
            client = TestClient(main.api)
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
            async with AsyncClient(transport=ASGITransport(app=main.api), base_url="http://testserver") as client:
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
            async with AsyncClient(transport=ASGITransport(app=main.api), base_url="http://testserver") as client:
                setup = await client.post("/api/auth/setup", json={
                    "username": "fixture-admin", "password": "fixture-admin-password",
                })
                self.assertEqual(setup.status_code, 201)
                created = await client.post("/api/workflows", json={"name": "Webhook", "steps": [
                    {"id": "start", "kind": "trigger", "capability": main.WEBHOOK_TRIGGER},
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
            lifespan = main.lifespan(main.api)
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
