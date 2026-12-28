"""Regression tests for shared hardware-manager behavior."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gpiozero import Device
from gpiozero.pins.native import NativeFactory
from backend.devices.board import board_info, i2c_header_routes, validate_pin_use
from backend.devices.hardware import HardwareManager
from backend.plugins.base import FieldType, PinRole, option, output


class PluginDeclarationTests(unittest.TestCase):
    def test_detects_hardware_and_gpio_i2c_routes_from_enabled_adapters(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tree, adapters, dev = (root / name for name in ("tree", "adapters", "dev"))
            dev.mkdir()

            def prop(path, value):
                file = tree / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(value)

            def adapter(bus, node, *, exposed=True):
                path = adapters / f"i2c-{bus}"
                path.mkdir(parents=True)
                (path / "of_node").symlink_to(tree / node, target_is_directory=True)
                if exposed:
                    (dev / path.name).touch()

            prop("__symbols__/gpio", b"/soc/gpio\0")
            prop("soc/gpio/phandle", pack(">I", 1))
            prop("soc/gpio/i2c1-gpio2/phandle", pack(">I", 2))
            prop("soc/gpio/i2c1-gpio2/brcm,pins", pack(">II", 2, 3))
            prop("soc/i2c1/pinctrl-0", pack(">I", 2))
            prop("soc/gpio/i2c3-gpio4/phandle", pack(">I", 3))
            prop("soc/gpio/i2c3-gpio4/pin-sda/pins", b"gpio4\0")
            prop("soc/gpio/i2c3-gpio4/pin-scl/pins", b"gpio5\0")
            prop("soc/i2c3/pinctrl-0", pack(">I", 3))
            prop("i2c-gpio/compatible", b"i2c-gpio\0")
            prop("i2c-gpio/gpios", pack(">IIIIII", 1, 24, 0, 1, 23, 0))
            adapter(1, "soc/i2c1")
            adapter(3, "soc/i2c3")
            adapter(7, "i2c-gpio")
            adapter(8, "soc/i2c3", exposed=False)
            self.assertEqual(i2c_header_routes(board_info("pi4-b"), tree=tree, adapters=adapters, dev=dev), [
                {"bus": 1, "pins": [2, 3]},
                {"bus": 3, "pins": [4, 5]},
                {"bus": 7, "pins": [24, 23]},
            ])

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
    def test_pin_monitor_reads_existing_gpio_worker_without_claiming_unused_pins(self):
        manager = HardwareManager(mode="mock")
        try:
            manager.add_device("led", "led", {"pins": [17]})
            manager.set_brightness("led", 0.5)
            self.assertEqual(manager.pin_states(), {
                "pins": {"17": {"duty_cycle": 0.5, "source": "commanded"}}, "status": "ready", "simulated": True,
            })
            manager.remove("led")
            self.assertEqual(manager.pin_states()["pins"], {})
        finally:
            manager.close()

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

if __name__ == "__main__":
    unittest.main()
