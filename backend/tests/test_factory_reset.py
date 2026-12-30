import base64
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import api
from backend.runtime import service
from backend.security import two_factor
from backend.security.auth import COOKIE_NAME


class FactoryResetTests(unittest.TestCase):
    def test_reset_erases_instance_and_allows_first_run_setup(self):
        setup = {"username": "admin", "password": "original-password"}
        endpoint = service.FACTORY_RESET_PATH
        confirmation = {"password": setup["password"], "confirmation": "RESET"}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            settings = {
                "PINPILOT_DB_PATH": str(root / "pinpilot.db"),
                "PINPILOT_PLUGIN_DIR": str(root / "plugins"),
                "PINPILOT_SECRET_KEY": "isolated-factory-reset-test",
                "PINPILOT_WEB_SETUP": "1",
                "PINPILOT_MQTT_HOST": "",
            }
            with patch.dict(os.environ, settings), TestClient(api) as client:
                self.assertEqual(client.post(endpoint, json=confirmation).status_code, 401)
                self.assertEqual(client.post("/api/auth/setup", json=setup).status_code, 201)
                self.assertEqual(client.post(endpoint, json={**confirmation, "confirmation": "no"}).status_code, 422)
                self.assertEqual(client.post(endpoint, json={**confirmation, "password": "wrong"}).status_code, 401)

                factor_setup = client.post("/api/auth/2fa/setup", json={"password": setup["password"]})
                secret = base64.b32decode(factor_setup.json()["secret"])
                token = two_factor.totp(secret).generate(time.time()).decode()
                enabled = client.post("/api/auth/2fa/enable", json={"password": setup["password"], "code": token})
                self.assertEqual(enabled.status_code, 200, enabled.text)
                original_cookie = client.cookies[COOKIE_NAME]
                self.assertEqual(client.post(endpoint, json=confirmation).status_code, 401)

                device = {"kind": "system_clock", "name": "Test Clock"}
                self.assertEqual(client.post("/api/devices", json=device).status_code, 201)
                credential = {"name": "Test credential", "secret": "secret-value"}
                self.assertEqual(client.post("/api/credentials", json=credential).status_code, 201)
                service.log_activity("test", "Activity before reset")
                managed = ("plugins/packages/old.active", "plugins/bundled/old.active",
                           "databases/records/sample.db", "logs/pinpilot.log.1")
                for relative in (*managed, "logs/unrelated.txt", "export.json"):
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("test data")

                response = client.post(endpoint, json={
                    **confirmation, "code": enabled.json()["recovery_codes"][0],
                })
                self.assertEqual(response.status_code, 200, response.text)
                self.assertNotIn(COOKIE_NAME, client.cookies)
                self.assertTrue(client.get("/api/auth/session").json()["setup_required"])
                self.assertEqual(client.get("/api/devices", headers={
                    "Cookie": f"{COOKIE_NAME}={original_cookie}",
                }).status_code, 401)
                self.assertEqual(client.post("/api/auth/login", json=setup).status_code, 401)
                for relative in managed:
                    self.assertFalse((root / relative).exists(), relative)
                for relative in ("logs/unrelated.txt", "export.json"):
                    self.assertTrue((root / relative).exists(), relative)

                new_account = {"username": "new-admin", "password": "replacement-password"}
                self.assertEqual(client.post("/api/auth/setup", json=new_account).status_code, 201)
                self.assertEqual(client.get("/api/devices").json(), [])
                self.assertEqual(client.get("/api/credentials").json(), [])
                self.assertEqual(client.get("/api/activity").json(), [])
                catalog = client.get("/api/plugins").json()
                self.assertEqual(catalog["errors"], [])
                self.assertTrue(any(item["builtin"] for item in catalog["plugins"]))
                self.assertEqual(service.manager.list_devices(), [])
                self.assertEqual(client.post("/api/devices", json=device).status_code, 201)
