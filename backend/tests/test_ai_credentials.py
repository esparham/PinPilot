import json
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.security.auth import require_user
from backend.security.credentials import router
from backend.storage.db import connect, initialize_database


class CredentialTests(unittest.TestCase):
    def test_plugin_secret_references_are_resolved_without_exposing_values(self):
        from backend.automation.values import resolve_action_input
        from backend.plugins.core.contracts import action_inputs, public_options
        from backend.plugins.core.package import Package
        from backend.security.credentials import CredentialInput, save_credential

        with tempfile.TemporaryDirectory() as folder, patch.dict("os.environ", {
            "PINPILOT_DB_PATH": str(Path(folder) / "pinpilot.db"), "PINPILOT_SECRET_KEY": "test-key",
        }):
            initialize_database()
            ident = "ftp-credential"
            secret = "fixture-password"
            save_credential(ident, CredentialInput(name="FTP", secret=secret), creating=True)
            root = Path(folder)
            (root / "plugin.py").touch()
            (root / "plugin.json").write_text(json.dumps({
                "protocol": 2, "plugin_id": "test-ftp", "name": "FTP", "version": "0.1.0",
                "entry": "plugin.py", "devices": [{
                    "kind": "ftp", "name": "FTP", "category": "source", "direction": "source",
                    "options": [{"name": "password", "type": "secret", "label": "Password"}],
                }],
            }))
            package = Package(root)
            raw = {"password": {"credential_id": ident}}
            schema = package.public_schema("ftp")
            with patch.object(package, "call", return_value={}) as worker:
                options, _, _ = package.resolve("ftp", raw)
                self.assertEqual(options["password"], secret)
                self.assertEqual(worker.call_args.kwargs["options"]["password"], secret)
                self.assertEqual(public_options(schema, raw, keep_references=True)["password"], raw["password"])
                self.assertNotIn("password", public_options(schema, options, keep_references=True))
                self.assertNotIn("password", public_options(schema, raw))

                worker.side_effect = ValueError(f"Rejected {secret}")
                with self.assertRaisesRegex(ValueError, r"^Rejected \[redacted\]$"):
                    package.resolve("ftp", raw)

            field = {"name": "password", "type": "secret", "required": True}
            reference = resolve_action_input(field, raw["password"], raw["password"])
            save_credential(ident, CredentialInput(name="FTP", secret="replacement"), creating=False)
            self.assertEqual(action_inputs({"parameters": [field]}, {"password": reference}), {"password": "replacement"})
            with self.assertRaisesRegex(ValueError, "Saved credential is missing"):
                action_inputs({"parameters": [field]}, {"password": {"credential_id": "missing"}})

    def test_saved_credential_is_encrypted_rotated_and_redacted(self):
        app = FastAPI()
        app.include_router(router)
        with tempfile.TemporaryDirectory() as folder, patch.dict("os.environ", {
            "PINPILOT_DB_PATH": str(Path(folder) / "pinpilot.db"), "PINPILOT_SECRET_KEY": "test-key",
        }):
            initialize_database()
            client = TestClient(app)
            self.assertEqual(client.get("/api/credentials").status_code, 401)
            app.dependency_overrides[require_user] = lambda: None
            key = r"test-key\initial"
            invalid = client.post("/api/credentials", json={"name": "", "secret": key})
            self.assertEqual(invalid.status_code, 422)
            self.assertNotIn(key, invalid.text)
            response = client.post("/api/credentials", json={"name": "Model key", "secret": key})
            self.assertEqual(response.status_code, 201)
            item = response.json()
            self.assertEqual(client.get("/api/credentials").json(), [item])
            self.assertNotIn(key, response.text)
            with closing(connect()) as db:
                self.assertNotIn(key.encode(), db.execute("SELECT value FROM credentials").fetchone()[0])

            rotated = client.put(f"/api/credentials/{item['id']}", json={
                "name": "Renamed", "secret": "replacement-test-key",
            })
            self.assertEqual(rotated.status_code, 200)
            self.assertEqual(rotated.json()["id"], item["id"])
            self.assertNotIn("replacement-test-key", rotated.text)
            self.assertEqual(client.delete(f"/api/credentials/{item['id']}").status_code, 204)
