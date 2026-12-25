"""Dashboard storage keeps user layouts private and validates widget options."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api.dashboards import router
from backend.security.auth import require_user
from backend.storage.db import connect, initialize_database


class DashboardTests(unittest.TestCase):
    def test_create_update_list_delete_and_validate_owner(self):
        app = FastAPI()
        app.include_router(router)
        client = TestClient(app)
        route = "/api/dashboards"
        widget = {"id": "first", "title": "Reading", "kind": "gauge", "target_id": "missing-device",
                  "binding": "temperature", "minimum": -10, "maximum": 50, "width": 2}
        payload = {"name": "Room", "widgets": [widget]}
        with tempfile.TemporaryDirectory() as directory, patch.dict(
                "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")}):
            initialize_database()
            with connect() as db:
                db.executemany("INSERT INTO users (id, username, password_hash) VALUES (?, ?, 'unused')",
                               [("owner", "owner"), ("other", "other")])
            self.assertEqual(client.get(route).status_code, 401)
            app.dependency_overrides[require_user] = lambda: {"id": "owner"}
            created = client.post(route, json=payload)
            self.assertEqual(created.status_code, 201, created.text)
            saved = created.json()
            path = f"{route}/{saved['id']}"
            self.assertEqual(client.get(route).json(), [saved])
            self.assertEqual(client.post(route, json={**payload, "widgets": [widget, widget]}).status_code, 422)
            self.assertEqual(client.put(path, json={**payload, "widgets": [{**widget, "maximum": -20}]}).status_code, 422)
            self.assertEqual(client.put(path, json={**payload, "name": "Garden"}).json()["name"], "Garden")
            app.dependency_overrides[require_user] = lambda: {"id": "other"}
            self.assertEqual(client.get(route).json(), [])
            self.assertEqual(client.put(path, json=payload).status_code, 404)
            self.assertEqual(client.delete(path).status_code, 404)
            app.dependency_overrides[require_user] = lambda: {"id": "owner"}
            self.assertEqual(client.delete(path).status_code, 204)
            self.assertEqual(client.get(route).json(), [])
