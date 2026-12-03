"""Regression tests for shared hardware-manager behavior."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin
from gpiozero.pins.native import NativeFactory
from backend.board import board_info, validate_pin_use
from backend.hardware import HardwareManager, extract_published_ports
from backend.plugins.base import FieldType, PinRole, option, output
from backend.plugins.data_sources.http_json.plugin import HttpJsonSource
from backend.plugins.gpiozero_factory import create_driver


class PublishedPortsTests(unittest.TestCase):
    def test_declared_status_outputs_survive_nested_ports(self) -> None:
        state = {
            "status_code": 200,
            "ok": True,
            "error": None,
            "ports": {"temperature": 21.5},
        }

        self.assertEqual(
            extract_published_ports("http_json_source", state),
            {
                "status_code": 200,
                "ok": True,
                "error": None,
                "temperature": 21.5,
            },
        )


class PluginDeclarationTests(unittest.TestCase):
    def test_field_helpers_accept_named_types_and_reject_typos(self) -> None:
        self.assertEqual(output("level", "Level", FieldType.NUMBER), output("level", "Level", "number"))
        self.assertEqual(option("enabled", "Enabled", FieldType.BOOLEAN, True)["type"], "boolean")
        with self.assertRaisesRegex(ValueError, "numbr"):
            output("level", "Level", "numbr")

    def test_named_pin_role_checks_board_routing(self) -> None:
        board = board_info("pi4-b")
        validate_pin_use(board, 10, PinRole.SPI_MOSI)
        with self.assertRaisesRegex(ValueError, "does not support spi_mosi"):
            validate_pin_use(board, 17, PinRole.SPI_MOSI)
        validate_pin_use(board, 17, "signal")


class PinAllocationTests(unittest.TestCase):
    def test_native_driver_disables_software_pwm_after_board_change(self) -> None:
        with patch.object(Device, "pin_factory", object.__new__(NativeFactory)):
            manager = HardwareManager(mode="real", selected_board="pi4-b")
            try:
                for board in (manager.board, manager.set_board("pi5")):
                    validate_pin_use(board, 2, PinRole.DIGITAL)
                    with self.assertRaisesRegex(ValueError, "active GPIO driver cannot provide software PWM"):
                        validate_pin_use(board, 2, PinRole.SOFTWARE_PWM)
                with self.assertRaisesRegex(ValueError, "active GPIO driver cannot provide software PWM"):
                    manager.add_device("led", "led", {"pins": [2]})
            finally:
                manager.close()

    def test_invalid_resource_does_not_leave_a_partial_claim(self) -> None:
        manager = HardwareManager(mode="mock")
        try:
            with self.assertRaisesRegex(ValueError, "Invalid bus endpoint"):
                manager.claim_resources("broken", json.loads('[{"type":"gpio","pin":17},{"type":"spi","bus":0}]'))
            manager.claim_resources("working", [{"type": "gpio", "pin": 17}])
        finally:
            manager.close()

    def test_invalid_options_do_not_keep_pin_reserved(self) -> None:
        manager = HardwareManager(mode="mock")
        try:
            with self.assertRaisesRegex(Exception, "initial_value"):
                manager.add_device(
                    "broken",
                    "led",
                    {"pins": [17], "options": {"initial_value": "not-a-number"}},
                )

            state = manager.add_device(
                "working",
                "led",
                {"pins": [17], "options": {"initial_value": 0}},
            )
            self.assertEqual(state["pins"], [17])
        finally:
            manager.close()

    def test_led_uses_software_pwm_on_gpio2(self) -> None:
        manager = HardwareManager(mode="mock", selected_board="pi4-b")
        try:
            validate_pin_use(manager.board, 2, PinRole.SOFTWARE_PWM)
            manager.add_device("led", "led", {"pins": [2]})
            state = manager.set_brightness("led", 0.5)
            self.assertEqual(state["brightness"], 0.5)
        finally:
            manager.close()

    def test_led_turns_back_on_at_its_last_brightness(self) -> None:
        manager = HardwareManager(mode="mock")
        try:
            manager.add_device("led", "led", {"pins": [17]})
            self.assertEqual(manager.set_output("led", True)["brightness"], 1)
            manager.set_brightness("led", 0.5)
            self.assertEqual(manager.execute_action("led", "off")["brightness"], 0)
            self.assertEqual(manager.execute_action("led", "on")["brightness"], 0.5)
        finally:
            manager.close()

    def test_pulled_up_led_pin_returns_high_after_removal_with_either_polarity(self) -> None:
        for active_high in (True, False):
            with self.subTest(active_high=active_high):
                factory = MockFactory(pin_class=MockPWMPin)
                with patch.object(Device, "pin_factory", factory):
                    with create_driver("led", [2], {"active_high": active_high}, None) as led:
                        pin = led.pin
                        led.on()
                        self.assertEqual(pin.state, active_high)
                        led.off()
                        self.assertEqual(pin.state, not active_high)
                    self.assertEqual(pin.function, "input")
                    self.assertEqual(pin.state, 1)


class HttpSourceValidationTests(unittest.TestCase):
    def test_invalid_request_json_is_rejected_before_polling(self) -> None:
        with self.assertRaisesRegex(ValueError, "headers_json must contain valid JSON"):
            HttpJsonSource({"url": "https://example.com", "headers_json": "{"})


if __name__ == "__main__":
    unittest.main()
