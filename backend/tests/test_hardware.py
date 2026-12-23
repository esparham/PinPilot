"""Regression tests for shared hardware-manager behavior."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from queue import Queue
from struct import pack
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, PropertyMock, call, patch

from gpiozero import Device
from gpiozero.pins.mock import MockFactory, MockPWMPin
from gpiozero.pins.native import NativeFactory
from backend.devices.board import board_info, i2c_header_routes, validate_pin_use
from backend.devices.hardware import HardwareManager
from backend.plugins import device_catalog
from backend.plugins.base import FieldType, PinRole, option, output
from backend.plugins.data_sources.http_json.plugin import HttpJsonSource
from backend.plugins.runtime.gpiozero_factory import LGPIOLightSensor, create_driver
from backend.plugins.hardware.dht22.plugin import open_device as open_dht
from backend.plugins.hardware.mpu6050.plugin import MPU6050
from backend.plugins.hardware.rc522.plugin import RC522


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


class DHTTests(unittest.TestCase):
    def test_selected_model_reads_bcm_pin_and_releases_driver(self):
        pin = object()
        for model in ("DHT11", "DHT22"):
            sensor = Mock(temperature=21.5, humidity=48.0)
            drivers = SimpleNamespace(DHT11=Mock(return_value=sensor), DHT22=Mock(return_value=sensor))
            context = Mock(mock=False, pins=[22], access=None)
            with self.subTest(model=model), patch.dict("sys.modules", {
                "adafruit_dht": drivers,
                "board": SimpleNamespace(D22=pin),
            }):
                device = open_dht("dht22", {"model": model}, context)
                getattr(drivers, model).assert_called_once_with(pin, use_pulseio=False)
                reading = {"temperature_c": 21.5, "humidity_percent": 48.0}
                self.assertEqual(device.run("read", {}), reading)
                context.publish.assert_called_once_with(reading)
                context.publish_status.assert_called_once_with({"value": reading})
                device.close()
                sensor.exit.assert_called_once_with()


class MPU6050Tests(unittest.TestCase):
    @patch("backend.plugins.hardware.mpu6050.plugin.sleep")
    @patch("backend.plugins.hardware.mpu6050.plugin.SMBus")
    def test_reads_signed_axes_at_alternate_address_and_closes_bus(self, open_bus, _sleep):
        context = Mock(mock=False, access=None)
        bus = open_bus.return_value
        bus.read_byte_data.return_value = 0x68
        bus.read_i2c_block_data.return_value = list(pack(">7h", -16_384, 8_192, 16_384, -3_400, -164, 82, 328))

        device = MPU6050(0x69, context)
        open_bus.assert_called_once_with(1)
        bus.read_byte_data.assert_called_once_with(0x69, 0x75)
        self.assertEqual(bus.write_byte_data.call_args_list, [
            call(0x69, 0x6B, 0x80), call(0x69, 0x6B, 0x01), call(0x69, 0x1A, 4),
            call(0x69, 0x19, 19), call(0x69, 0x1B, 0x18), call(0x69, 0x1C, 0),
        ])
        reading = {
            "accel_x_g": -1.0, "accel_y_g": 0.5, "accel_z_g": 1.0,
            "gyro_x_dps": -10.0, "gyro_y_dps": 5.0, "gyro_z_dps": 20.0, "temperature_c": 26.53,
        }
        self.assertEqual(device.run("read", {}), reading)
        bus.read_i2c_block_data.assert_called_once_with(0x69, 0x3B, 14)
        context.publish.assert_called_once_with(reading)
        device.close()
        bus.close.assert_called_once_with()

    @patch("backend.plugins.hardware.mpu6050.plugin.SMBus")
    def test_closes_bus_without_configuring_an_unrecognized_chip(self, open_bus):
        bus = open_bus.return_value
        bus.read_byte_data.return_value = 0x70
        with self.assertRaisesRegex(ValueError, "got device ID 0x70"):
            MPU6050(0x68, Mock(mock=False, access=None))
        bus.write_byte_data.assert_not_called()
        bus.close.assert_called_once_with()


class RC522Tests(unittest.TestCase):
    def test_reads_cascade_uid_without_checksum_or_cascade_marker(self):
        chip = object.__new__(RC522)
        first = bytes.fromhex("88041234AA")
        second = bytes.fromhex("56789ABC08")
        chip.transceive = Mock(side_effect=[
            b"\x00\x44", first, b"\x04\x00\x00", second, b"\x00\x00\x00", b"",
        ])
        chip.crc = Mock(return_value=b"\x00\x00")
        self.assertEqual(chip.read_uid(), "04123456789ABC")
        self.assertEqual(chip.transceive.call_args_list, [
            call(b"\x52", last_bits=7),
            call(b"\x93\x20"),
            call(b"\x93\x70" + first + b"\x00\x00"),
            call(b"\x95\x20"),
            call(b"\x95\x70" + second + b"\x00\x00"),
            call(b"\x50\x00\x00\x00"),
        ])

    def test_write_sends_data_only_after_four_bit_acknowledgment(self):
        chip = object.__new__(RC522)
        chip.crc = Mock(return_value=b"\x00\x00")
        data = bytes(range(16))
        chip.transceive = Mock(side_effect=[b"\x0A", b"\x0A"])
        chip.write_block(4, data)
        self.assertEqual(chip.transceive.call_args_list, [
            call(b"\xA0\x04\x00\x00", response_bits=4),
            call(data + b"\x00\x00", response_bits=4),
        ])
        chip.transceive = Mock(return_value=b"\x00")
        with self.assertRaisesRegex(ValueError, "did not acknowledge writing block 4"):
            chip.write_block(4, data)
        chip.transceive.assert_called_once()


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

    def test_rgb_initial_color_accepts_lists_and_saved_json_text(self) -> None:
        manager = HardwareManager(mode="mock")
        try:
            pins = [17, 18, 27]
            with self.assertRaisesRegex(ValueError, "three numbers between 0 and 1"):
                manager.add_device("rgb", "rgb_led", {"pins": pins, "options": {"initial_value": [0, "1", 0]}})
            for value in ([0, 0.5, 1], "[0, 0.5, 1]"):
                with self.subTest(initial_value=value):
                    state = manager.add_device("rgb", "rgb_led", {"pins": pins, "options": {"initial_value": value}})
                    self.assertEqual(state["value"], [0, 0.5, 1])
                    state = manager.execute_action("rgb", "set_color", {"color": "#017FFF"})
                    self.assertEqual(state["value"], [1 / 255, 127 / 255, 1])
                    state = manager.execute_action("rgb", "set_color", {"color": "#f00"})
                    self.assertEqual(state["value"], [1, 0, 0])
                    manager.remove("rgb")
        finally:
            manager.close()

    def test_rgb_led_restores_its_last_color_after_turning_off(self) -> None:
        manager = HardwareManager(mode="mock")
        try:
            manager.add_device("rgb", "rgb_led", {"pins": [17, 18, 27]})
            self.assertEqual(manager.set_output("rgb", True)["value"], [1, 1, 1])
            manager.execute_action("rgb", "set_color", {"color": "#017FFF"})
            self.assertEqual(manager.execute_action("rgb", "off")["value"], [0, 0, 0])
            self.assertEqual(manager.execute_action("rgb", "on")["value"], [1 / 255, 127 / 255, 1])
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


class RotaryEncoderTests(unittest.TestCase):
    def test_driver_applies_debounce_to_both_pins(self) -> None:
        with patch.object(Device, "pin_factory", MockFactory()):
            with create_driver("rotary_encoder", [17, 18], {"bounce_time": 0.02}, None) as encoder:
                self.assertEqual(encoder.a.pin.bounce, 0.02)
                self.assertEqual(encoder.b.pin.bounce, 0.02)


class MotionSensorTests(unittest.TestCase):
    def test_bundled_pir_reports_motion_and_clear(self) -> None:
        definition = next(device for device in device_catalog() if device["kind"] == "pir")
        self.assertEqual(definition["name"], {"en": "Motion sensor (PIR)", "de": "Bewegungsmelder (PIR)"})
        events = Queue()

        def on_event(name):
            def receive(payload, **_context):
                if name in {"motion", "clear"}:
                    events.put((name, payload))
            return receive

        manager = HardwareManager(mode="mock")
        self.addCleanup(manager.close)
        initial = manager.add_device("pir", "pir", {"pins": [4]}, on_event=on_event)
        self.assertIs(initial["value"], False)
        for active, event in ((True, "motion"), (False, "clear")):
            manager.simulate_button("pir", active)
            self.assertEqual(events.get(timeout=3), (event, {"value": active}))
            self.assertIs(manager.describe("pir")["value"], active)


class LightSensorTests(unittest.TestCase):
    def test_lgpio_measures_charge_without_edge_callbacks(self) -> None:
        for pin_states, times, expected in (
            ([False, True], [0, 0.001, 0.002, 0.003], 0.7),
            ([False], [0, 0.001, 0.01], 0.0),
        ):
            with self.subTest(expected=expected):
                pin = Mock()
                type(pin).state = PropertyMock(side_effect=pin_states)
                sensor = SimpleNamespace(pin=pin, charge_time_limit=0.01)
                with patch("backend.plugins.runtime.gpiozero_factory.sleep"), \
                     patch("backend.plugins.runtime.gpiozero_factory.monotonic", side_effect=times):
                    self.assertAlmostEqual(LGPIOLightSensor._read(sensor), expected)
                pin.output_with_state.assert_called_once_with(False)
                pin.input_with_pull.assert_called_once_with('down')


class HttpSourceValidationTests(unittest.TestCase):
    def test_invalid_request_json_is_rejected_before_polling(self) -> None:
        with self.assertRaisesRegex(ValueError, "headers_json must contain valid JSON"):
            HttpJsonSource({"url": "https://example.com", "headers_json": "{"})


if __name__ == "__main__":
    unittest.main()
