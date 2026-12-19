"""Regression checks for errors that previously disappeared or lost their cause."""

import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from backend import main
from backend.devices.hardware import HardwareManager
from backend.plugins.runtime.driver_runtime import DriverRuntime
from backend.runtime.errors import error_message


class ErrorReportingTests(unittest.TestCase):
    def test_empty_exception_keeps_its_type(self):
        self.assertEqual(error_message(TimeoutError()), "TimeoutError")

    def test_cleanup_does_not_replace_setup_error(self):
        factory = Mock(side_effect=ValueError("GPIO2 has a physical pull-up resistor"))
        with patch.object(DriverRuntime, "close", side_effect=RuntimeError("GPIO busy")):
            with self.assertRaisesRegex(ValueError, "physical pull-up"):
                DriverRuntime({"kind": "button"}, factory, {}, SimpleNamespace(pins=[2]))

    def test_sample_failure_is_visible_until_a_successful_read(self):
        manager = HardwareManager.__new__(HardwareManager)
        manager._lock = threading.RLock()
        manager.mock = True
        manager._resources = {}
        obj = SimpleNamespace(pinpilot_action=Mock(side_effect=ValueError("I2C read timed out")),
                              state_at=None, observed_at=None, state={}, status={}, worker_error=None)
        definition = SimpleNamespace(kind="sensor", direction="input", outputs=[], hardware_interface=None,
                                     actions=[{"name": "read", "sample_interval_ms": 1000}], public_dict=lambda: {})
        manager._devices = {"sensor": {"kind": "sensor", "pins": [], "object": obj, "definition": definition}}
        with self.assertRaisesRegex(ValueError, "timed out"):
            manager.execute_action("sensor", "read")
        failed = manager.describe("sensor")
        self.assertEqual(failed["sensor_error"], "I2C read timed out")
        # A failed read must leave manual controls available for a retry.
        self.assertTrue(failed["available"])
        obj.pinpilot_action.side_effect = None
        recovered = manager.execute_action("sensor", "read")
        self.assertIsNone(recovered["sensor_error"])
        self.assertTrue(recovered["available"])

    def test_unexpected_error_returns_a_searchable_reference(self):
        with patch.object(main.service.manager, "mock", new_callable=Mock) as mock_mode:
            mock_mode.__bool__ = Mock(side_effect=RuntimeError("private implementation detail"))
            with self.assertLogs("backend.main", level="ERROR") as logs:
                response = TestClient(main.api, raise_server_exceptions=False).get("/api/health")
        self.assertEqual(response.status_code, 500)
        detail = response.json()
        self.assertIn(detail["error_reference"], detail["detail"])
        self.assertIn(detail["error_reference"], logs.output[0])
        self.assertNotIn("private implementation detail", response.text)
