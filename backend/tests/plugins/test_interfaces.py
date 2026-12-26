import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

from backend.plugins import development
from backend.tests.plugins.optional import driver, requires
from backend.plugins.hardware_interfaces.shift_register_74hc595 import plugin as shift_register
from backend.plugins.v2 import READ_STATE, Package

from backend.devices.hardware import HardwareManager
from backend.plugins.v2 import KINDS


class HardwareInterfaceTests(unittest.TestCase):
    def setUp(self):
        self.manager = HardwareManager("mock")
        for kind in ("shift_register_74hc595", "led", "led_char_display", "mcp3008_interface", "analog_input", "pico_interface", "pca9685_interface"):
            if kind in KINDS:
                self.addCleanup(KINDS[kind].close)
        self.addCleanup(self.manager.close)

    def test_pico_models_share_pinout_but_only_wireless_supports_mqtt(self):
        wired = "pico_wired_interface"
        wireless = "pico_interface"  # Keep existing MQTT configurations compatible.
        package = KINDS[wired]
        plain, wifi = package.devices[wired], package.devices[wireless]
        for field in ("hardware_interface", "actions", "events"):
            self.assertEqual(plain[field], wifi[field])
        for device, expected in ((plain, ["serial", "uart"]), (wifi, ["serial", "uart", "mqtt"])):
            fields = {field["name"]: field for field in device["options"]}
            self.assertEqual([item["value"] for item in fields["transport"]["options"]], expected)
            self.assertEqual("wifi_ssid" in fields, "mqtt" in expected)
        with self.assertRaisesRegex(ValueError, "transport"):
            package.resolve(wired, {"transport": "mqtt"})
        self.manager.add_device("wired", wired, {"options": {"transport": "uart", "monitor_analog": "GP26"}})

    def test_interface_events_reach_host_with_action_context(self):
        from backend.plugins.core.state import ACTION_TRACE, DRAFT_ACTION

        hardware = self.manager
        events = Mock()
        hardware.add_device("register", "shift_register_74hc595", {"pins": [17, 22, 27]},
                            on_event=lambda name: lambda payload=None, **context: events(name, payload, context))
        hardware.add_device("led", "led", {"connection": {"interface_id": "register", "terminals": {"SIGNAL": "Q0"}}})
        events.reset_mock()
        trace = ACTION_TRACE.set(("chain", ("workflow",)))
        draft = DRAFT_ACTION.set(True)
        try:
            hardware.execute_action("led", "on")
            hardware.execute_action("led", "on")
        finally:
            DRAFT_ACTION.reset(draft)
            ACTION_TRACE.reset(trace)
        events.assert_called_once_with("output_changed", {"pin": "Q0", "previous": False, "value": True},
                                       {"_pinpilot_trace": ("chain", ("workflow",)), "_pinpilot_draft": True})

    def test_interface_event_runs_a_published_workflow(self):
        import asyncio
        from fastapi import BackgroundTasks
        from backend.automation.models import Draft, Publish
        from backend.automation.workflows import Workflows
        from backend.storage.db import connect, initialize_database

        hardware = self.manager
        events = []
        hardware.add_device("register", "shift_register_74hc595", {"pins": [17, 22, 27]},
                            on_event=lambda name: lambda payload=None, **_: events.append((name, payload)))
        hardware.add_device("led", "led", {"connection": {"interface_id": "register", "terminals": {"SIGNAL": "Q0"}}})
        hardware.add_device("other", "led", {"connection": {"interface_id": "register", "terminals": {"SIGNAL": "Q1"}}})
        workflows = Workflows(hardware.definition, None, Mock())
        draft = Draft.model_validate({"name": "Register event", "steps": [
            {"id": "start", "kind": "trigger", "device_id": "register", "capability": "output_changed"},
            {"id": "gate", "kind": "if", "after": "start", "comparison": "eq",
             "inputs": {"left": {"$ref": {"step": "start", "path": ["payload", "pin"]}}, "right": "Q0"}},
            {"id": "finish", "kind": "fields", "after": "gate", "route": "true",
             "inputs": {"pin": {"$ref": {"step": "start", "path": ["payload", "pin"]}}}},
        ]})
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")}):
            initialize_database()
            ident = workflows.create(draft)["id"]
            workflows.publish(ident, Publish(revision=1), BackgroundTasks())
            events.clear()
            hardware.execute_action("led", "on")
            self.assertEqual(len(events), 1)
            name, payload = events[0]
            with connect() as db:
                rows = workflows.triggered(db, "register", name)
            asyncio.run(workflows.dispatch(rows, payload, "event-chain", ()))
            runs = workflows.runs(ident, 10)
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]["status"], "succeeded")
            self.assertEqual(runs[0]["steps"]["finish"]["output"]["result"], {"pin": "Q0"})
            events.clear()
            hardware.execute_action("other", "on")
            name, payload = events[0]
            asyncio.run(workflows.dispatch(rows, payload, "second-event-chain", ()))
            runs = workflows.runs(ident, 10)
            self.assertEqual(len(runs), 2)
            self.assertEqual(runs[0]["steps"]["finish"]["status"], "skipped")

    @requires("mcp3008_interface")
    def test_analog_interface_ports_support_independent_workflow_thresholds(self):
        from fastapi import BackgroundTasks
        from backend.automation.models import Draft, Publish
        from backend.automation.timed_triggers import TimedTriggers
        from backend.automation.workflows import Workflows
        from backend.storage.db import initialize_database

        hardware = self.manager
        hardware.add_device("adc", "mcp3008_interface", {})
        sample = hardware.execute_action("adc", "sample_channels")
        self.assertEqual(set(sample["ports"]), {f"CH{i}" for i in range(8)})
        self.assertTrue(all(0 <= value <= 1 for value in sample["ports"].values()))
        hardware.add_device("pico", "pico_interface", {"options": {"monitor_analog": ["GP26", "GP28"]}})
        pico = hardware.execute_action("pico", "check_connection")
        self.assertEqual(pico["ports"], {"GP26": 0.0, "GP28": 0.0})
        self.assertEqual({field["name"] for field in pico["configured_outputs"]}, {"GP26", "GP28"})
        with self.assertRaisesRegex(ValueError, "distinct"):
            hardware.add_device("other", "pico_interface", {"options": {"monitor_analog": ["GP26", "GP26"]}})

        workflows = Workflows(hardware.definition, None, Mock())
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ):
            initialize_database()

            def threshold(device, port, value, reset, seconds=0, cadence=1):
                draft = Draft.model_validate({"name": f"{device} {port} above {value}", "steps": [
                    {"id": "start", "kind": "trigger", "device_id": device, "capability": "__threshold",
                     "inputs": {"port": port, "direction": "above", "value": value, "reset": reset,
                                "seconds": seconds, "sample_seconds": cadence}},
                    {"id": "finish", "kind": "fields", "after": "start", "inputs": {"matched": True}},
                ]})
                ident = workflows.create(draft)["id"]
                workflows.publish(ident, Publish(revision=1), BackgroundTasks())
                return ident

            low = threshold("adc", "CH0", 0.2, 0.1)
            high = threshold("adc", "CH0", 0.7, 0.6, seconds=2, cadence=3)
            remote = threshold("pico", "GP28", 0.4, 0.3)
            triggers = TimedTriggers()
            self.assertEqual(triggers.measurement_devices()[0], {"adc": 1, "pico": 1})

            def readings(at, value, remote_value=0):
                adc_state = {**sample, "reading_at": at, "ports": {**sample["ports"], "CH0": value}}
                pico_state = {**pico, "reading_at": at, "ports": {**pico["ports"], "GP28": remote_value}}
                return {row["id"]: payload for row, payload in triggers.sensor_events([adc_state, pico_state], at)}

            self.assertEqual(set(readings(1, 0.3)), {low})
            self.assertEqual(readings(2, 0.8), {})
            self.assertEqual(set(readings(3, 0.8, 0.5)), {remote})
            self.assertEqual(set(readings(4, 0.8, 0.5)), {high})
            self.assertEqual(readings(5, 0.05, 0.2), {})
            self.assertEqual(set(readings(6, 0.3, 0.5)), {low, remote})

    def test_input_interface_events_only_fire_on_transitions(self):
        Converter = driver("mcp3008_interface").Converter
        from backend.plugins.hardware_interfaces.pico_interface.plugin import Pico

        context = Mock(access=None, mock=True)
        adc = Converter(0, context, 0.5)
        with patch.object(adc, "exchange", side_effect=[{"CH0": 0.2}, {"CH0": 0.8}, {"CH0": 0.9}, {"CH0": 0.1}]):
            for _ in range(4):
                adc.run("sample_channels", {})
        self.assertEqual(context.emit.call_args_list, [
            call("above_threshold", {"pin": "CH0", "value": 0.8, "threshold": 0.5}),
            call("below_threshold", {"pin": "CH0", "value": 0.1, "threshold": 0.5}),
        ])
        context.emit.reset_mock()
        pico = Pico({"board_id": "mock", "transport": "serial"}, context)
        with patch.object(pico, "transfer", side_effect=[
            {"GP2": {"session": "one", "edges": []}},
            {"GP2": {"session": "one", "edges": [True, False]}},
            {"GP2": {"session": "two", "edges": [True]}},
        ]):
            for _ in range(3):
                pico.exchange("digital_edges", {"GP2": None})
        self.assertEqual(context.emit.call_args_list, [
            call("falling_edge", {"pin": "GP2", "value": False}),
            call("rising_edge", {"pin": "GP2", "value": True}),
        ])
        context.emit.reset_mock()
        with patch.object(pico, "transfer", side_effect=[{"GP26": 0.1}, {"GP26": 0.8}, {"GP26": 0.3}]):
            for _ in range(3):
                pico.exchange("analog_read", {"GP26": None})
        self.assertEqual(context.emit.call_args_list, [
            call("above_threshold", {"pin": "GP26", "value": 0.8, "threshold": 0.5}),
            call("below_threshold", {"pin": "GP26", "value": 0.3, "threshold": 0.5}),
        ])

        context.emit.reset_mock()
        request = dict.fromkeys(("GP2", "GP3"), {"pull": "up", "debounce_us": 0})
        with patch.object(pico, "transfer", side_effect=[
            {"GP2": {"session": "three", "edges": []}, "GP3": {"session": "three", "edges": []}},
            {"GP2": {"session": "three", "edges": [[2, 20, True]]},
             "GP3": {"session": "three", "edges": [[1, 10, False]]}},
        ]):
            pico.exchange("gpio_edges", request)
            pico.exchange("gpio_edges", request)
        self.assertEqual(context.emit.call_args_list, [
            call("falling_edge", {"pin": "GP3", "value": False}),
            call("rising_edge", {"pin": "GP2", "value": True}),
        ])

        hardware = self.manager
        hardware.add_device("monitor", "pico_interface", {"options": {"monitor_gpio": "GP2", "monitor_analog": "GP26"}})
        definition = hardware.definition("monitor")
        commands = {"connect", "disconnect", "reset", "soft_reset", "bootloader", "sleep", "info", "df",
                    "ls", "gc", "repl", "eval", "exec", "run", "mount", "umount"}
        self.assertEqual({event["name"] for event in definition.events},
                         {"rising_edge", "falling_edge", "above_threshold", "below_threshold", "value_changed"}
                         | {"completed_" + command for command in commands})
        self.assertFalse({"GP2", "GP26"} & {endpoint["id"] for endpoint in definition.hardware_interface["endpoints"]})
        self.assertEqual(hardware.execute_action("monitor", "check_connection")["ports"], {"GP26": 0.0})

    @requires("l293d_interface", "uln2003_interface")
    def test_motor_drivers_expose_outputs_to_connected_motors(self):
        hardware = self.manager
        for kind in ("l293d_interface", "dc_motor", "uln2003_interface", "unipolar_stepper"):
            self.addCleanup(KINDS[kind].close)
        events = Mock()
        hardware.add_device("bridge", "l293d_interface", {"pins": [5, 6, 12, 13, 16, 17]},
                            on_event=lambda name: lambda payload=None, **_: events(name, payload))
        with self.assertRaisesRegex(ValueError, "compatible H-bridge hardware interface"):
            hardware.add_device("direct", "dc_motor", {})
        for motor, pair in (("left", ("OUT1", "OUT2")), ("right", ("OUT3", "OUT4"))):
            hardware.add_device(motor, "dc_motor", {"connection": {"interface_id": "bridge", "terminals": {
                "FORWARD": pair[0], "BACKWARD": pair[1],
            }}})
        hardware.execute_action("left", "forward")
        hardware.execute_action("right", "backward")
        self.assertEqual(hardware.execute_action("bridge", READ_STATE)["action_result"]["outputs"], {
            "OUT1": 1, "OUT2": 0, "OUT3": 0, "OUT4": 1,
        })
        snapshot = hardware.pin_states("bridge")
        self.assertEqual(snapshot["source"], "commanded")
        self.assertEqual(snapshot["pins"]["EN12"], {"level": True})
        self.assertEqual(snapshot["pins"]["OUT1"], {"duty_cycle": 1.0})
        hardware.execute_action("left", "reverse")
        hardware.execute_action("right", "stop")
        self.assertEqual(hardware.execute_action("bridge", READ_STATE)["action_result"]["outputs"], {
            "OUT1": 0, "OUT2": 1, "OUT3": 0, "OUT4": 0,
        })
        self.assertEqual(events.call_args_list, [
            call("motor_started", {"bridge": "OUT1-OUT2", "direction": "forward"}),
            call("motor_started", {"bridge": "OUT3-OUT4", "direction": "backward"}),
            call("motor_direction_changed", {"bridge": "OUT1-OUT2", "direction": "backward"}),
            call("motor_stopped", {"bridge": "OUT3-OUT4", "direction": "stopped"}),
        ])
        pins = hardware.pin_states("bridge")["pins"]
        self.assertEqual(pins["EN34"], {"level": False})
        self.assertEqual(pins["OUT3"], {"high_impedance": True})
        self.assertEqual(pins["OUT2"], {"duty_cycle": 1.0})
        events.reset_mock()
        hardware.add_device("coils", "uln2003_interface", {"pins": [18, 19, 20, 21]},
                            on_event=lambda name: lambda payload=None, **_: events(name, payload))
        hardware.add_device("stepper", "unipolar_stepper", {"options": {"hold": True}, "connection": {
            "interface_id": "coils", "terminals": {f"COIL{i}": f"OUT{i}" for i in range(1, 5)},
        }})
        self.assertEqual(hardware.execute_action("stepper", "move", {"steps": 2})["ports"], {"position": 2})
        self.assertEqual(hardware.execute_action("coils", READ_STATE)["action_result"]["outputs"], {
            "OUT1": False, "OUT2": True, "OUT3": False, "OUT4": False,
        })
        pins = hardware.pin_states("coils")["pins"]
        self.assertEqual(pins["OUT2"], {"active": True})
        self.assertEqual(pins["OUT3"], {"active": False})
        self.assertEqual(pins["IN2"], {"level": True})
        self.assertEqual(hardware.execute_action("stepper", "move", {"steps": -1})["ports"], {"position": 1})
        self.assertEqual(events.call_args_list, [
            call("movement_completed", {"steps": 2, "position": 2}),
            call("movement_completed", {"steps": -1, "position": 1}),
        ])
        hardware.execute_action("stepper", "release")
        self.assertEqual(hardware.execute_action("coils", READ_STATE)["action_result"]["outputs"], {
            f"OUT{i}": False for i in range(1, 5)
        })

    def test_potentiometer_publishes_changes_outside_its_deadband(self):
        context = Mock()
        readings = [0.25, 0.253, 0.247, 0.27, 0.271]
        context.access.side_effect = [{"OUT": value} for value in readings]
        dial = driver("rotary_potentiometer").RotaryPotentiometer({"threshold": 0.5, "deadband": 0.01}, context)

        self.assertEqual([dial.run("read", {})["level"] for _ in readings], readings)
        self.assertEqual(context.publish.call_args_list, [
            call({"level": value}) for value in [0.25, 0.25, 0.25, 0.27, 0.27]
        ])

    def test_lcd1602_uses_configured_linux_i2c_bus_and_pins(self):
        kind = "lcd1602_pcf8574"
        lcd1602 = driver(kind)
        self.addCleanup(KINDS[kind].close)
        default = self.manager.add_device("default-lcd", kind, {})
        self.assertEqual(default["shared_i2c_pins"], [2, 3])
        options = {"bus": 3, "sda_gpio": 4, "scl_gpio": 5, "address": 39}
        custom = self.manager.add_device("other-lcd", kind, {"options": options})
        self.assertEqual(custom["shared_i2c_pins"], [4, 5])
        with self.assertRaisesRegex(ValueError, "reserved"):
            self.manager.allocate_pins("digital", [4])
        with self.assertRaisesRegex(ValueError, "distinct SDA and SCL"):
            self.manager.add_device("missing-pins", kind, {"options": {"bus": 4}})
        with self.assertRaisesRegex(ValueError, "distinct SDA and SCL"):
            self.manager.add_device("duplicate-pins", kind, {"options": {"bus": 4, "sda_gpio": 6, "scl_gpio": 6}})
        with patch("smbus2.SMBus") as open_bus, patch.object(lcd1602, "LCD1602"):
            lcd1602.open_device(kind, options, Mock(access=None, mock=False))
            open_bus.assert_called_once_with(3)

    def test_shift_register_clock_sequence_across_writes(self):
        lines = Mock()
        with patch.object(shift_register, "DigitalOutputDevice", side_effect=[lines.data, lines.clock, lines.latch]):
            register = shift_register.ShiftRegister([17, 22, 27])
        self.addCleanup(register.close)
        register.exchange("digital_write", {"Q1": True})

        for enabled in (True, False) * 4:
            lines.reset_mock()
            register.exchange("digital_write", {"Q0": enabled})
            expected = [call.latch.off()]
            for bit in (False,) * 6 + (True, enabled):
                expected.extend([call.clock.off(), call.data.on() if bit else call.data.off(), call.clock.on()])
            self.assertEqual(lines.mock_calls, [*expected, call.latch.on()])

    @requires("led_char_display")
    def test_move_display_and_claim_outputs(self):
        hardware = self.manager
        kind = "led_char_display"
        hardware.add_device("display", kind, {"pins": [5, 6, 12, 13, 16, 17, 18, 19]})
        hardware.execute_action("display", "write_text", {"text": "7"})
        hardware.add_device("register", "shift_register_74hc595", {"pins": [20, 21, 22]})
        config = {"connection": {"interface_id": "register", "terminals": dict(
            zip(("A", "B", "C", "D", "E", "F", "G", "DP"), (f"Q{i}" for i in range(8))))}}
        hardware.add_device("display", kind, config)
        self.assertEqual(hardware.execute_action("display", "write_text", {"text": "7"})["ports"], {"value": "7"})
        with self.assertRaisesRegex(ValueError, "already assigned"):
            hardware.add_device("other", kind, config)

    @requires("mcp3008_interface")
    def test_adc_channels_and_provider_compatibility(self):
        hardware = self.manager
        hardware.add_device("adc", "mcp3008_interface", {})
        hardware.add_device("pico", "pico_interface", {})
        channels = hardware.execute_action("adc", READ_STATE)["action_result"]["channels"]
        self.assertEqual(set(channels), {f"CH{i}" for i in range(8)})
        for level in channels.values():
            self.assertAlmostEqual(level, 0.0, places=3)
        snapshot = hardware.pin_states("adc")
        self.assertEqual(snapshot["source"], "measured")
        self.assertEqual(snapshot["pins"], {name: {"normalized_value": value} for name, value in channels.items()})
        for ident, parent, endpoint in (("one", "adc", "CH0"), ("two", "adc", "CH1"), ("three", "pico", "GP26")):
            hardware.add_device(ident, "analog_input", {"connection": {
                "interface_id": parent, "terminals": {"OUT": endpoint},
            }})
            level = hardware.execute_action(ident, "read")["action_result"]["level"]
            self.assertGreaterEqual(level, 0)
            self.assertLessEqual(level, 1)
        with self.assertRaisesRegex(ValueError, "analog_read"):
            hardware.add_device("invalid", "analog_input", {"connection": {
                "interface_id": "pico", "terminals": {"OUT": "GP0"},
            }})

    @unittest.skipUnless("dht22" in KINDS, "Requires official DHT plugin")
    def test_dht_over_pico(self):
        hardware = self.manager
        hardware.add_device("pico", "pico_interface", {})
        hardware.add_device("temperature", "dht22", {"connection": {
            "interface_id": "pico", "terminals": {"DATA": "GP12"},
        }})
        self.assertEqual(hardware.execute_action("temperature", "read")["action_result"]["temperature_c"], 22.0)

    def test_stock_devices_use_pico_and_keep_their_actions(self):
        hardware = self.manager
        hardware.add_device("pico", "pico_interface", {})
        cases = {
            "relay": ("on", {}, "value", True),
            "buzzer": ("toggle", {}, "value", True),
            "led_board": ("on", {}, "value", [1] * 5),
            "led_bar_graph": ("on", {}, "value", 1),
            "rgb_led": ("set_color", {"color": "#807020"}, "value", [128 / 255, 112 / 255, 32 / 255]),
            "servo": ("set_position", {"position": 0.5}, "value", 0.5),
            "button": ("_poll_interface", {}, "value", False),
            "pir": ("_poll_interface", {}, "value", False),
            "rotary_encoder": ("_poll_interface", {}, "value", 0),
            "infrared_receiver": ("_poll_interface", {}, "code", None),
            "distance": ("read", {}, "distance_m", 0.343),
            "light_sensor": ("read", {}, "level", 0.75),
            "mpu6050": ("read", {}, "accel_z_g", 1),
            "lcd1602_pcf8574": ("read_state", {}, None, None),
            "rc522": ("scan_tag", {}, "uid", None),
            "i2c_custom": ("read_register", {"register": 0, "length": 1}, None, None),
            "spi_custom": ("transfer_register", {"register": 0}, None, None),
            "rotary_potentiometer": ("read", {}, "level", 0),
        }
        for kind, (action, params, port, expected) in cases.items():
            with self.subTest(kind=kind):
                if kind not in KINDS:
                    self.skipTest(f"Requires official {kind} plugin")
                package = KINDS[kind]
                self.addCleanup(package.close)
                terminals = package.contract(kind).terminals
                endpoints = ["GP26"] if kind == "rotary_potentiometer" else [f"GP{i + 2}" for i in range(len(terminals))]
                hardware.add_device("stock", kind, {"connection": {"interface_id": "pico", "terminals": dict(
                    zip((terminal["id"] for terminal in terminals), endpoints))}})
                try:
                    result = hardware.execute_action("stock", action, params)
                    if port:
                        self.assertEqual(result["ports"][port], expected)
                finally:
                    hardware.remove("stock")

    def test_digital_devices_use_shift_register(self):
        hardware = self.manager
        hardware.add_device("register", "shift_register_74hc595", {"pins": [20, 21, 22]})
        for kind, action, params in (
            ("relay", "on", {}), ("buzzer", "on", {}), ("led_board", "on", {}),
            ("led_bar_graph", "on", {}), ("rgb_led", "set_color", {"color": "#ff00ff"}),
        ):
            with self.subTest(kind=kind):
                if kind not in KINDS:
                    self.skipTest(f"Requires official {kind} plugin")
                package = KINDS[kind]
                self.addCleanup(package.close)
                terminals = package.contract(kind).terminals
                hardware.add_device("digital", kind, {"connection": {"interface_id": "register", "terminals": {
                    terminal["id"]: f"Q{i}" for i, terminal in enumerate(terminals)
                }}})
                try:
                    hardware.execute_action("digital", action, params)
                    if kind == "rgb_led":
                        self.assertEqual(hardware.describe("digital")["ports"]["value"], [1, 0, 1])
                        self.assertNotIn("hue_up", [action["name"] for action in hardware.definition("digital").actions])
                        with self.assertRaisesRegex(ValueError, "fully on or off"):
                            hardware.execute_action("digital", "set_color", {"color": "#aaaaaa"})
                finally:
                    hardware.remove("digital")

    @requires("rotary_potentiometer", "mcp3008_interface")
    def test_adc_potentiometer(self):
        hardware = self.manager
        hardware.add_device("register", "shift_register_74hc595", {"pins": [20, 21, 22]})
        self.addCleanup(KINDS["rotary_potentiometer"].close)
        hardware.add_device("pico", "pico_interface", {})
        hardware.add_device("adc", "mcp3008_interface", {"connection": {
            "interface_id": "pico", "terminals": {"MOSI": "GP2", "MISO": "GP3", "SCLK": "GP4", "CS": "GP5"},
        }})
        self.assertEqual(hardware.execute_action("adc", READ_STATE)["action_result"], {
            "channels": dict.fromkeys((f"CH{i}" for i in range(8)), 0.0),
        })
        self.assertEqual(hardware.pin_states("adc")["pins"], {
            f"CH{i}": {"normalized_value": 0.0} for i in range(8)
        })
        hardware.add_device("dial", "rotary_potentiometer", {"connection": {
            "interface_id": "adc", "terminals": {"OUT": "CH7"},
        }})
        self.assertEqual(hardware.execute_action("dial", "read")["ports"], {"level": 0})
        with self.assertRaisesRegex(ValueError, "analog_read"):
            hardware.add_device("invalid", "rotary_potentiometer", {"connection": {
                "interface_id": "register", "terminals": {"OUT": "Q0"},
            }})

    def test_third_party_interface_draft_exercises_and_exports_driver(self):
        bundled = KINDS["shift_register_74hc595"]
        files = {
            "plugin.json": (bundled.root / "plugin.json").read_text()
            .replace("shift-register-74hc595", "example-shifter")
            .replace("shift_register_74hc595", "example_shifter"),
            "plugin.py": (bundled.root / "plugin.py").read_text(),
        }
        draft = development.DraftTest(files=files, kind="example_shifter", pins=[20, 21, 22],
                                      operation="exchange", capability="digital_write", parameters={"Q0": True})
        result = development.run_test(draft, self.manager.board)
        self.assertIsNone(result["error"])
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), files)
            self.assertIsInstance(package, Package)
            self.manager.add_device("third_party", "example_shifter", {"pins": [20, 21, 22]}, package=package)
            self.assertTrue(self.manager.definition("third_party").public_dict()["hardware_interface"]["pin_state"])
            self.assertEqual(self.manager.pin_states("third_party"), {
                "status": "ready", "source": "commanded", "simulated": True,
                "pins": {f"Q{i}": {"level": False} for i in range(8)},
            })
            # A third-party GPIO Zero worker also contributes its already-open Pi pins.
            self.assertEqual(self.manager.pin_states()["pins"]["22"], {"level": True, "source": "commanded"})
            self.manager.remove("third_party")
            package.close()

    def test_third_party_interface_automatically_tracks_standard_transactions(self):
        manifest = json.loads((KINDS["shift_register_74hc595"].root / "plugin.json").read_text())
        manifest["plugin_id"] = "legacy-interface"
        device = manifest["devices"][0]
        device["kind"] = "legacy_interface"
        device["hardware_interface"].pop("pin_state")
        device["hardware_interface"]["endpoints"] = [
            {"id": "switch", "pin": "Q0", "capabilities": ["digital_write"]},
            {"id": "sample", "pin": "Q1", "capabilities": ["analog_read"]},
            {"id": "dim", "pin": "Q2", "capabilities": ["digital_write", "pwm_write"]},
        ]
        files = {"plugin.json": json.dumps(manifest), "plugin.py": """
class LegacyInterface:
    def exchange(self, capability, values):
        if capability == 'analog_read':
            return {key: 0.25 for key in values}
        if capability == 'digital_write' and values.get('switch') is False:
            if getattr(self, 'switched_on', False):
                raise ValueError('write interrupted')
        if values.get('switch') is True:
            self.switched_on = True

def open_device(kind, options, context):
    return LegacyInterface()
"""}
        hardware = self.manager
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), files)
            try:
                hardware.add_device("legacy", "legacy_interface", {"pins": [20, 21, 22]}, package=package)
                self.assertEqual(hardware.pin_states("legacy")["pins"], {})
                for name, kind, endpoint in (("indicator", "led", "switch"), ("meter", "analog_input", "sample"),
                                              ("dimmer", "led", "dim")):
                    hardware.add_device(name, kind, {"connection": {
                        "interface_id": "legacy", "terminals": {"OUT" if kind == "analog_input" else "SIGNAL": endpoint},
                    }})
                hardware.execute_action("indicator", "on")
                hardware.execute_action("meter", "read")
                hardware.execute_action("dimmer", "set_brightness", {"brightness": 0.5})
                self.assertEqual(hardware.pin_states("legacy")["pins"], {
                    "Q0": {"level": True, "source": "commanded"},
                    "Q1": {"normalized_value": 0.25, "source": "cached"},
                    "Q2": {"duty_cycle": 0.5, "source": "commanded"},
                })
                with self.assertRaisesRegex(ValueError, "write interrupted"):
                    hardware.execute_action("indicator", "off")
                self.assertNotIn("Q0", hardware.pin_states("legacy")["pins"])
                with patch.dict(hardware._devices["legacy"]["object"].status, {"available": False}):
                    self.assertEqual(hardware.pin_states("legacy")["status"], "unavailable")
                self.assertEqual(hardware.pin_states("legacy")["pins"], {})
            finally:
                for name in ("dimmer", "meter", "indicator", "legacy"):
                    if name in hardware._devices:
                        hardware.remove(name)
                package.close()

    def test_manifest_declares_pin_snapshot_support(self):
        manifest = json.loads((KINDS["shift_register_74hc595"].root / "plugin.json").read_text())
        manifest["plugin_id"] = "manifest-pin-monitor"
        device = manifest["devices"][0]
        device["kind"] = "manifest_pin_monitor"
        interface = device["hardware_interface"]
        source = """
class Provider:
    def exchange(self, capability, values):
        pass

def open_device(kind, options, context):
    return Provider()
"""
        interface["pin_state"] = "true"
        with tempfile.TemporaryDirectory() as path, self.assertRaisesRegex(ValueError, "pin_state: expected a boolean"):
            development.stage(Path(path), {"plugin.json": json.dumps(manifest), "plugin.py": source})

        interface["pin_state"] = True
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), {"plugin.json": json.dumps(manifest), "plugin.py": source})
            try:
                with self.assertRaisesRegex(ValueError, r"pin_state requires read_pin_states\(\)"):
                    self.manager.add_device("provider", device["kind"], {"pins": [20, 21, 22]}, package=package)
            finally:
                package.close()

        interface["pin_state"] = False
        source = source.replace("    def exchange", "    def read_pin_states(self):\n        raise ValueError('snapshot disabled')\n\n    def exchange")
        with tempfile.TemporaryDirectory() as path:
            package, _ = development.stage(Path(path), {"plugin.json": json.dumps(manifest), "plugin.py": source})
            try:
                self.manager.add_device("provider", device["kind"], {"pins": [20, 21, 22]}, package=package)
                self.assertEqual(self.manager.pin_states("provider"), {"pins": {}, "status": "ready", "simulated": True})
                self.manager.remove("provider")
            finally:
                package.close()

    def test_led_uses_binary_controls_with_shift_register(self):
        hardware = self.manager
        hardware.add_device("register", "shift_register_74hc595", {"pins": [20, 21, 22]})
        outputs = dict.fromkeys((f"Q{i}" for i in range(8)), False)
        self.assertEqual(hardware.execute_action("register", READ_STATE)["action_result"], {"latched_outputs": outputs})
        for name, pin in (("indicator", "Q0"), ("status", "Q1")):
            hardware.add_device(name, "led", {"connection": {
                "interface_id": "register", "terminals": {"SIGNAL": pin},
            }})
        self.assertEqual(hardware.execute_action("indicator", "on")["ports"], {"value": 1.0})
        self.assertEqual(hardware.execute_action("status", "toggle")["ports"], {"value": 1.0})
        self.assertEqual(hardware.execute_action("indicator", "off")["ports"], {"value": 0.0})
        self.assertEqual(hardware.describe("status")["ports"], {"value": 1.0})
        outputs["Q1"] = True
        self.assertEqual(hardware.execute_action("register", READ_STATE)["action_result"], {"latched_outputs": outputs})
        self.assertEqual([control["type"] for control in hardware.definition("indicator").controls], ["toggle"])
        with self.assertRaisesRegex(ValueError, "Unknown action: set_brightness"):
            hardware.execute_action("indicator", "set_brightness", {"brightness": 0.5})

    def test_move_register_under_pico_with_attached_led(self):
        hardware = self.manager
        hardware.add_device("register", "shift_register_74hc595", {"pins": [17, 22, 27]})
        hardware.add_device("pico", "pico_interface", {})
        hardware.add_device("test_led", "led", {"connection": {
            "interface_id": "register", "terminals": {"SIGNAL": "Q2"},
        }})
        hardware.add_device("register", "shift_register_74hc595", {"connection": {
            "interface_id": "pico", "terminals": {"SER": "GP2", "SRCLK": "GP3", "RCLK": "GP4"},
        }})
        self.assertEqual(hardware.execute_action("test_led", "on")["ports"], {"value": 1.0})
        snapshot = hardware.pin_states("register")
        self.assertEqual(snapshot["source"], "commanded")
        self.assertEqual(snapshot["pins"], {f"Q{i}": {"level": i == 2} for i in range(8)})
        # A disconnected parent invalidates a stacked interface's live view.
        with patch.dict(hardware._devices["pico"]["object"].status, {"available": False}):
            self.assertEqual(hardware.pin_states("register")["status"], "unavailable")
        with self.assertRaisesRegex(ValueError, "already assigned"):
            hardware.add_device("other", "led", {"connection": {
                "interface_id": "pico", "terminals": {"SIGNAL": "GP2"},
            }})
        with self.assertRaisesRegex(ValueError, "cycle"):
            hardware.add_device("pico", "shift_register_74hc595", {"connection": {
                "interface_id": "register", "terminals": {"SER": "Q0", "SRCLK": "Q1", "RCLK": "Q3"},
            }})
        with self.assertRaisesRegex(ValueError, "Disconnect attached"):
            hardware.remove("register")
        hardware.add_device("register", "shift_register_74hc595", {"pins": [17, 22, 27]})
        self.assertEqual(hardware.execute_action("test_led", "off")["ports"], {"value": 0.0})
        self.assertEqual(hardware.pin_states("register")["pins"], {f"Q{i}": {"level": False} for i in range(8)})

    @requires("pca9685_interface")
    def test_pca9685_uses_pwm_channels_with_existing_led_actions(self):
        hardware = self.manager
        hardware.add_device("pico", "pico_interface", {})
        hardware.add_device("i2c_pwm", "pca9685_interface", {})
        hardware.add_device("remote_pwm", "pca9685_interface", {"connection": {
            "interface_id": "pico", "terminals": {"SDA": "GP0", "SCL": "GP1"},
        }})
        for led, parent in (("desk", "i2c_pwm"), ("remote", "remote_pwm")):
            duty_cycles = dict.fromkeys((f"LED{i}" for i in range(16)), 0.0)
            self.assertEqual(hardware.execute_action(parent, READ_STATE)["action_result"], {
                "configured_frequency_hz": 200, "last_written_duty_cycles": duty_cycles,
            })
            hardware.add_device(led, "led", {"connection": {
                "interface_id": parent, "terminals": {"SIGNAL": "LED2"},
            }, "options": {"initial_value": 0.25}})
            self.assertEqual(hardware.describe(led)["ports"], {"value": 0.25})
            self.assertEqual([control["type"] for control in hardware.definition(led).controls], ["toggle", "range"])
            self.assertEqual(hardware.execute_action(led, "set_brightness", {"brightness": 0.5})["ports"], {"value": 0.5})
            hardware.execute_action(led, "off")
            self.assertEqual(hardware.execute_action(led, "on")["ports"], {"value": 0.5})
            duty_cycles["LED2"] = 0.5
            self.assertEqual(hardware.execute_action(parent, READ_STATE)["action_result"]["last_written_duty_cycles"],
                             duty_cycles)
            snapshot = hardware.pin_states(parent)
            self.assertEqual(snapshot["source"], "commanded")
            self.assertEqual(snapshot["pins"], {name: {"duty_cycle": value} for name, value in duty_cycles.items()})

    def pico_firmware(self, machine):
        import ast
        import sys
        from types import SimpleNamespace

        source = KINDS["pico_interface"].root / "downloads" / "main.py"
        firmware = ast.parse(source.read_text())
        firmware.body.pop()  # The last statement starts the board's transport loop.
        namespace = {}
        with patch.dict(sys.modules, {"machine": machine, "settings": SimpleNamespace(BOARD_ID="test", TRANSPORT="usb")}):
            exec(compile(firmware, str(source), "exec"), namespace)
        return namespace

    @requires("neopixel")
    def test_addressable_leds_connected_to_pico(self):
        self.addCleanup(KINDS["neopixel"].close)
        self.manager.add_device("pico", "pico_interface", {})
        self.manager.add_device("pixels", "neopixel", {
            "options": {"num_leds": 2, "color_order": "GRBW", "auto_show": False},
            "connection": {"interface_id": "pico", "terminals": {"DIN": "GP21"}},
        })
        result = self.manager.execute_action("pixels", "set_frame", {"pixels": [[1, 2, 3, 4], [5, 6, 7, 8]]})
        self.assertEqual(result["ports"]["shown_pixels"], [[0] * 4, [0] * 4])
        result = self.manager.execute_action("pixels", "show")
        self.assertEqual(result["ports"]["shown_pixels"], [[1, 2, 3, 4], [5, 6, 7, 8]])
        self.assertEqual(self.manager.pin_states("pico")["pins"]["GP21"], {
            "mode": "addressable_led_output", "frequency_hz": 800000, "source": "commanded",
        })
        result = self.manager.execute_action("pixels", "set_brightness", {"brightness": 128})
        self.assertEqual(result["ports"]["shown_pixels"], [[1, 2, 3, 4], [5, 6, 7, 8]])
        result = self.manager.execute_action("pixels", "show")
        self.assertEqual(result["ports"]["shown_pixels"], [[1, 1, 2, 2], [3, 3, 4, 4]])
        result = self.manager.execute_action("pixels", "off")
        self.assertEqual(result["ports"]["shown_pixels"], [[0] * 4, [0] * 4])

    @requires("neopixel")
    def test_addressable_led_direct_gpio_keeps_legacy_actions(self):
        self.addCleanup(KINDS["neopixel"].close)
        self.manager.add_device("pixels", "neopixel", {"pins": [18], "options": {"num_leds": 2}})
        result = self.manager.execute_action("pixels", "fill", {"r": 1, "g": 2, "b": 3})
        self.assertEqual(result["ports"]["shown_pixels"], [[1, 2, 3], [1, 2, 3]])
        result = self.manager.execute_action("pixels", "set_brightness", {"brightness": 128})
        self.assertEqual(result["ports"]["shown_pixels"], [[1, 1, 2], [1, 1, 2]])
        result = self.manager.execute_action("pixels", "off")
        self.assertEqual(result["ports"]["shown_pixels"], [[0] * 3, [0] * 3])

    def test_addressable_led_driver_encodes_wire_order_and_batches_frames(self):
        NeoPixelDevice = driver("neopixel").NeoPixelDevice
        from backend.plugins.sdk import Context

        access = Mock()
        context = Context("pixels", [], [], True, Mock(), Mock(), access=access)
        pixels = NeoPixelDevice({"num_leds": 2, "color_order": "GRBW", "auto_show": False}, context)
        pixels.run("set_frame", {"pixels": [[1, 2, 3, 4], [5, 6, 7, 8]]})
        access.assert_not_called()
        pixels.run("show", {})
        access.assert_called_once_with("addressable_led_write", {
            "DIN": {"frequency": 800000, "data": "0201030406050708"},
        })
        access.side_effect = ValueError("disconnected")
        with self.assertRaisesRegex(ValueError, "disconnected"):
            pixels.run("off", {})
        self.assertEqual(pixels.state()["shown_pixels"], [[1, 2, 3, 4], [5, 6, 7, 8]])

    def test_addressable_led_brightness_resends_original_colors(self):
        NeoPixelDevice = driver("neopixel").NeoPixelDevice
        from backend.plugins.sdk import Context

        access = Mock()
        context = Context("pixels", [], [], True, Mock(), Mock(), access=access)
        pixels = NeoPixelDevice({"num_leds": 2, "color_order": "GRBW"}, context)
        original = [[255, 17, 127, 64], [3, 5, 7, 9]]
        pixels.run("set_frame", {"pixels": original})
        result = pixels.run("set_brightness", {"brightness": 1})
        self.assertEqual(result["shown_pixels"], [[1, 0, 0, 0], [0, 0, 0, 0]])
        access.assert_called_with("addressable_led_write", {
            "DIN": {"frequency": 800000, "data": "0001000000000000"},
        })
        result = pixels.run("set_brightness", {"brightness": 255})
        self.assertEqual(result["shown_pixels"], original)
        access.assert_called_with("addressable_led_write", {
            "DIN": {"frequency": 800000, "data": "11ff7f4005030709"},
        })

    def test_extended_pico_capabilities(self):
        from backend.plugins.hardware_interfaces.pico_interface.plugin import Pico
        from backend.plugins.sdk import Context, HardwareProtocols

        pico = Pico({"board_id": "test"}, Mock(mock=True))
        cases = [
            ("uart_transfer", {"GP4": {"baudrate": 9600, "data": [1, 2], "length": 2}, "GP5": None}, {"GP5": [1, 2]}),
            ("onewire_transfer", {"GP6": {"length": 2}}, {"GP6": [0, 0]}),
            ("tone_write", {"GP7": {"frequency": 440, "duty": 0.5}}, None),
            ("stepper_write", {"GP8": {"steps": 10, "direction": 1, "frequency": 1000}, "GP9": None}, None),
            ("encoder_read", {"GP10": {}, "GP11": None}, {"GP10": 0}),
            ("frequency_read", {"GP12": {}}, {"GP12": 0}),
            ("ir_send", {"GP13": {"durations_us": [9000, 4500, 560]}}, None),
        ]
        capabilities = pico.exchange("hello", {})["capabilities"]
        for capability, values, expected in cases:
            self.assertIn(capability, capabilities)
            self.assertEqual(pico.exchange(capability, values), expected)
            pins = {key: int(key[2:]) for key in values}
            local = HardwareProtocols(Context("local", list(pins.values()), [], True, Mock(), Mock()), pins)
            self.assertEqual(local.exchange(capability, values), expected)
        with self.assertRaises(ValueError):
            pico.exchange("stepper_write", {"GP8": {"steps": 1000, "direction": 1, "frequency": 100}, "GP9": None})

    def test_pico_commands_use_selected_transport(self):
        from backend.plugins.hardware_interfaces.pico_interface.plugin import Pico

        for transport in ("serial", "uart", "mqtt"):
            with self.subTest(transport=transport):
                pico = Pico({"board_id": "test", "transport": transport, "serial_path": "/dev/ttyACM0"}, Mock(mock=False))
                channel = "network" if transport == "mqtt" else "serial"
                reply = {"board": "test", "version": 1, "result": {"output": "ok"}}
                with patch.object(pico, channel, return_value=reply) as send:
                    with self.assertRaisesRegex(ValueError, "Enable remote Python"):
                        pico.run("eval", {"source": "1+1"})
                    with self.assertRaisesRegex(ValueError, "does not match"):
                        pico.run("connect", {"target": "/dev/ttyACM9"})
                    pico.run("disconnect", {})
                    pico.run("check_connection", {})
                    send.assert_not_called()
                    pico.run("connect", {})
                    self.assertEqual(send.call_args.args[0]["capability"], "hello")
                    self.assertEqual(pico.run("info", {}), reply["result"])
                    self.assertEqual(send.call_args.args[0]["values"], {"command": "info"})
                    pico.options["allow_python"] = True
                    with self.assertRaisesRegex(ValueError, "limit"):
                        pico.run("run", {"source": "x" * 9000})

    def test_pico_firmware_commands(self):
        machine = Mock()
        firmware = self.pico_firmware(machine)
        command = firmware["board_command"]
        settings = Mock(ALLOW_PYTHON=False)
        with patch.dict("sys.modules", settings=settings), patch.object(firmware["time"], "sleep_ms", create=True):
            with self.assertRaisesRegex(ValueError, "Enable remote Python"):
                command({"command": "eval", "source": "1+1"})
            settings.ALLOW_PYTHON = True
            command({"command": "repl", "source": "x = 5"})
            self.assertEqual(command({"command": "eval", "source": "x+2"}), "7\n")
            self.assertEqual(command({"command": "run", "source": "x=1; print(x)"}), "1\n")
            self.assertEqual(command({"command": "repl", "source": "x"}), "5\n")
            command({"command": "exec", "source": "x=9", "no_follow": True})
            self.assertEqual(firmware["console"]["x"], 5)
            firmware["after_reply"]()
            self.assertEqual(firmware["console"]["x"], 9)
            for name in ("reset", "soft_reset", "bootloader"):
                command({"command": name})
                getattr(machine, name).assert_not_called()
                firmware["after_reply"]()
                getattr(machine, name).assert_called_once()
            folder = firmware["RemoteFolder"]({"lib/a.py": "x=1"})
            self.assertEqual(folder.open("/lib/a.py").read(), "x=1")
            with self.assertRaises(OSError):
                folder.open("/lib/a.py", "w")

    def test_pico_firmware_extended_protocol_dispatch(self):
        machine = Mock()
        machine.Pin.side_effect = lambda number, *args, **kwargs: Mock(number=number)
        firmware = self.pico_firmware(machine)
        exchange = firmware["exchange"]
        self.assertIn("encoder_read", exchange("hello", {})["capabilities"])
        exchange("tone_write", {"GP2": {"frequency": 440, "duty": 0.5}})
        self.assertEqual(machine.PWM.call_args.kwargs, {"freq": 440, "duty_u16": 32768})
        firmware["timed_counter"] = Mock(return_value=(12, 100000))
        self.assertEqual(exchange("encoder_read", {"GP4": {}, "GP5": None}), {"GP4": 12})
        self.assertEqual(exchange("frequency_read", {"GP6": {}}), {"GP6": 120})
        firmware["step_pulses"] = Mock()
        with patch.object(firmware["time"], "sleep_us", create=True):
            exchange("stepper_write", {"GP8": {"steps": 20, "frequency": 1000, "direction": 1}, "GP9": None})
        firmware["step_pulses"].assert_called_once_with(8, 20, 1000)
        with self.assertRaisesRegex(ValueError, "UART"):
            exchange("uart_transfer", {"GP2": {"baudrate": 9600}, "GP3": None})

    def test_native_onewire_reset_write_read_transaction(self):
        import struct
        from backend.plugins.runtime.hardware_protocols import one_wire

        def reply(opcode, data=b""):
            command = struct.pack("=BBH", opcode, 0, len(data)) + data
            message = struct.pack("=BBHII", 4, 0, len(command), 1, 0) + command
            connector = struct.pack("=IIIIHH", 3, 1, 1, 2, len(message), 0) + message
            return struct.pack("=IHHII", 16 + len(connector), 3, 0, 1, 0) + connector, (0, 0)

        with patch("backend.plugins.runtime.hardware_protocols.socket.socket") as factory:
            channel = factory.return_value.__enter__.return_value
            channel.getsockname.return_value = (42, 0)
            channel.recvfrom.side_effect = [reply(5), reply(1), reply(0, b"\x12\x34"), reply(0)]
            result = one_wire("/sys/bus/w1/devices/w1_bus_master1", {"data": [0xCC], "length": 2})
            self.assertEqual(result, [0x12, 0x34])
            packet, address = channel.sendto.call_args.args
            self.assertEqual(address, (0, 0))
            self.assertEqual(packet[48:], b"\x05\x00\x00\x00\x01\x00\x01\x00\xCC\x00\x00\x02\x00\x00\x00")

    def test_pico_firmware_addressable_led_frame(self):
        machine = Mock()
        machine.Pin.side_effect = lambda number, *args, **kwargs: Mock(number=number)
        firmware = self.pico_firmware(machine)
        with patch.object(firmware["time"], "sleep_us", create=True) as delay:
            firmware["exchange"]("addressable_led_write", {"GP2": {"frequency": 800000, "data": "02010304"}})
        signal, encoding, timing, frame = machine.bitstream.call_args.args
        self.assertEqual(signal.number, 2)
        self.assertEqual((encoding, timing, frame), (0, (400, 850, 800, 450), bytes([2, 1, 3, 4])))
        delay.assert_called_once_with(300)
        self.assertEqual(firmware["pin_modes"][2], "addressable_led_output")
        self.assertEqual(firmware["led_frequencies"][2], 800000)
        with self.assertRaises(ValueError):
            firmware["exchange"]("addressable_led_write", {"GP2": {"frequency": 800000, "data": "123"}})
        machine.bitstream.assert_called_once()
        firmware["output"](2, 0)
        self.assertNotIn(2, firmware["led_frequencies"])

    def test_pico_firmware_spi_uses_mosi_pin_and_returns_miso_bytes(self):
        machine = Mock()
        machine.Pin.side_effect = lambda number, *args, **kwargs: Mock(number=number)
        machine.SoftSPI.return_value.write_readinto.side_effect = (
            lambda sent, received: received.__setitem__(slice(None), sent)
        )
        namespace = self.pico_firmware(machine)
        result = namespace["exchange"]("spi_transfer", {
            "GP2": {"data": [1, 16, 24], "mode": 0, "speed": 500_000},
            "GP3": None, "GP4": "clock", "GP5": "select",
        })
        self.assertEqual(result, {"GP3": [1, 16, 24]})
        self.assertEqual(machine.SoftSPI.call_args.kwargs["mosi"].number, 2)
        self.assertEqual(machine.SoftSPI.call_args.kwargs["miso"].number, 3)
        self.assertEqual(namespace["pin_modes"][3], "spi_miso")
        namespace["output"](3, 0)
        self.assertNotIn(3, namespace["pin_modes"])

    def test_pico_read_state_action_reports_mock_connection(self):
        self.manager.add_device("pico", "pico_interface", {"options": {"board_id": "test"}})
        state = self.manager.execute_action("pico", READ_STATE)["action_result"]
        self.assertEqual(state["board_id"], "test")
        self.assertTrue(state["connected"])
        self.assertTrue(state["simulated"])
        self.assertTrue(state["diagnostics_supported"])
        self.assertIn("digital_write", state["capabilities"])
        self.assertEqual(state["connection"], {"serial_path": "/dev/ttyACM0", "baud_rate": 115200})
        self.assertIn("Simulated", state["diagnostics"]["pin_status_note"])

    @requires("relay")
    def test_pico_pin_monitor_tracks_remote_output_changes(self):
        self.manager.add_device("pico", "pico_interface", {})
        self.manager.add_device("relay", "relay", {"connection": {
            "interface_id": "pico", "terminals": {"SIGNAL": "GP2"},
        }})
        self.addCleanup(KINDS["relay"].close)
        for action in ("on", "off"):
            self.manager.execute_action("relay", action)
            snapshot = self.manager.pin_states("pico")
            self.assertEqual(snapshot["status"], "ready")
            self.assertTrue(snapshot["simulated"])
            self.assertEqual(snapshot["pins"]["GP2"]["level"], action == "on")

    def test_pico_pin_monitor_shows_dht_data_level(self):
        self.manager.add_device("pico", "pico_interface", {})
        pico = self.manager._devices["pico"]["object"]
        self.assertNotIn("GP15", self.manager.pin_states("pico")["pins"])

        self.assertEqual(pico.exchange("dht_read", {"GP15": "DHT11"}), {
            "GP15": {"temperature_c": 22.0, "humidity_percent": 50.0},
        })
        self.assertEqual(self.manager.pin_states("pico")["pins"]["GP15"], {
            "level": True, "source": "measured",
        })

    def test_pico_firmware_inspection_preserves_pin_configuration_and_events(self):
        machine = Mock()
        machine.unique_id.return_value = b"test"
        machine.freq.return_value = 125_000_000
        firmware = self.pico_firmware(machine)
        output = Mock()
        output.value.return_value = 1
        pwm = Mock()
        pwm.duty_u16.return_value = 32768
        source = Mock()
        source.value.return_value = 0
        edges = [True, False]
        firmware["outputs"][2] = output
        firmware["pwm_outputs"][3] = (pwm, 1000)
        firmware["buttons"][4] = [source, False, 0, False, edges]
        firmware["analog"][26] = [Mock(), 0.5, 0]
        dht_line = Mock()
        dht_line.value.side_effect = [1, 0]
        sample = {"temperature_c": 22, "humidity_percent": 50}
        firmware["dht_lines"][15] = dht_line
        firmware["dht_cache"][15] = ("DHT11", 50, sample)
        failed_dht_line = Mock()
        failed_dht_line.value.return_value = 0
        firmware["dht_lines"][16] = failed_dht_line
        with patch.object(firmware["gc"], "mem_free", return_value=1000, create=True), \
                patch.object(firmware["gc"], "mem_alloc", return_value=2000, create=True), \
                patch.object(firmware["time"], "ticks_ms", return_value=100, create=True), \
                patch.object(firmware["time"], "ticks_diff", side_effect=lambda now, then: now - then, create=True):
            self.assertNotIn("diagnostics", firmware["exchange"]("hello", {}))
            result = firmware["exchange"]("hello", {"inspect": True})["diagnostics"]
            firmware["TRANSPORT"] = "uart"
            uart = firmware["diagnostics"]()
        self.assertEqual(len(result["pins"]), 26)
        self.assertTrue(result["pins"]["GP2"]["level"])
        self.assertAlmostEqual(result["pins"]["GP3"]["duty_cycle"], 0.5, places=4)
        self.assertEqual(result["pins"]["GP4"]["pending_edges"], 2)
        self.assertEqual(edges, [True, False])
        self.assertEqual(result["pins"]["GP26"]["cached_normalized_value"], 0.5)
        self.assertIsNone(result["pins"]["GP5"]["level"])
        self.assertEqual(result["pins"]["GP15"], {
            "mode": "dht", "level": True, "source": "measured",
            "model": "DHT11", "cached_reading": sample, "sample_age_ms": 50,
        })
        self.assertFalse(uart["pins"]["GP15"]["level"])
        self.assertEqual(result["pins"]["GP16"], {"mode": "dht", "level": False, "source": "measured"})
        self.assertEqual(result["memory_free_bytes"], 1000)
        self.assertEqual(result["unique_id"], b"test".hex())
        machine.Pin.assert_called_once()  # Only the firmware's startup status LED.
        self.assertEqual(output.value.call_args_list, [call(), call()])
        self.assertEqual(source.value.call_args_list, [call(), call()])
        self.assertEqual(uart["pins"]["GP0"]["mode"], "transport_uart")
        self.assertEqual(uart["pins"]["GP1"]["mode"], "transport_uart")

    def test_pico_mqtt_inspection_does_not_expose_credentials(self):
        from backend.plugins.hardware_interfaces.pico_interface.plugin import Pico

        pico = Pico({"board_id": "test", "transport": "mqtt", "broker": "pi.local", "port": 1883,
                     "password": "private", "wifi_password": "private"}, Mock(mock=False))
        with patch.object(pico, "exchange", return_value={"capabilities": []}):
            state = pico.run(READ_STATE, {})
        self.assertEqual(state["connection"]["request_topic"], "pinpilot/pico/test/request")
        self.assertNotIn("private", str(state))
        self.assertFalse(state["diagnostics_supported"])
        self.assertIn("updated Pico firmware", state["diagnostics_note"])

    def test_pico_child_transaction_reports_disconnection_and_recovery(self):
        from backend.plugins.hardware_interfaces.pico_interface.plugin import Pico

        context = Mock(mock=False)
        pico = Pico({"board_id": "test", "transport": "serial", "serial_path": "/dev/ttyACM0"}, context)
        with patch.object(pico, "serial", side_effect=FileNotFoundError(2, "No such file or directory")):
            with self.assertRaisesRegex(ValueError, "/dev/ttyACM0"):
                pico.exchange("analog_read", {"GP26": None})
        self.assertFalse(context.publish_status.call_args.args[0]["available"])
        with patch.object(pico, "serial", return_value={"version": 1, "board": "test", "result": {"GP26": 0.5}}):
            self.assertEqual(pico.exchange("analog_read", {"GP26": None}), {"GP26": 0.5})
        context.publish_status.assert_called_with({"available": True, "error": None})

    def test_pico_usb_recovers_from_setup_error_and_partial_frames(self):
        import json
        import os
        import pty
        import select
        import termios
        from concurrent.futures import ThreadPoolExecutor

        from backend.plugins.hardware_interfaces.pico_interface.plugin import Pico

        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        context = Mock(mock=False)
        pico = Pico({"board_id": "test", "transport": "serial", "serial_path": os.ttyname(slave)}, context)
        self.addCleanup(pico.close)
        with patch.object(termios, "tcgetattr", side_effect=termios.error(5, "Input/output error")):
            state = pico.run(READ_STATE, {})
        self.assertFalse(state["connected"])
        self.assertIn("Input/output error", state["error"])
        self.assertIsNone(pico.fd)
        self.assertFalse(context.publish_status.call_args.args[0]["available"])

        def board_reply():
            pending = b'{"id":"interrupted'
            while pending.count(b"\n") < 2:
                self.assertTrue(select.select([master], [], [], 2)[0])
                pending += os.read(master, 4096)
            stale, packet, _ = pending.split(b"\n", 2)
            self.assertEqual(stale, b'{"id":"interrupted!')
            request = json.loads(packet)
            self.assertEqual(request["capability"], "hello")
            reply = {**request, "result": {"capabilities": ["digital_write"]}}
            os.write(master, b'{"id":"interrupted\n' + json.dumps(reply).encode() + b"\n")

        with ThreadPoolExecutor(max_workers=1) as pool:
            board = pool.submit(board_reply)
            state = pico.run(READ_STATE, {})
            self.assertTrue(state["connected"])
            self.assertEqual(state["capabilities"], ["digital_write"])
            self.assertFalse(state["diagnostics_supported"])
            board.result()

    def test_pico_firmware_usb_resynchronizes_after_an_interrupted_command(self):
        import json
        from io import BytesIO
        from types import SimpleNamespace

        class EndOfInput(Exception):
            pass

        machine = Mock()
        firmware = self.pico_firmware(machine)
        firmware["time"] = SimpleNamespace(ticks_ms=lambda: 0, ticks_diff=lambda now, then: now - then)
        hello = {"version": 1, "id": "hello", "board": "test", "capability": "hello", "values": {}}
        stale = {**hello, "id": "stale", "capability": "digital_write", "values": {"GP3": True}}
        data = (json.dumps(stale) + "!\n" + json.dumps(hello) + "\n").encode()
        source, sink = BytesIO(data), BytesIO()

        def poll(timeout):
            if source.tell() == len(data):
                raise EndOfInput
            return [(source, 1)]

        firmware["sys"] = SimpleNamespace(stdin=SimpleNamespace(buffer=source), stdout=SimpleNamespace(buffer=sink))
        firmware["select"] = SimpleNamespace(POLLIN=1, poll=lambda: SimpleNamespace(register=Mock(), poll=poll))
        with self.assertRaises(EndOfInput):
            firmware["serial"]()
        self.assertEqual(json.loads(sink.getvalue())["id"], "hello")
        machine.Pin.assert_called_once_with("LED", machine.Pin.OUT, value=0)

    def test_pico_status_led_shows_contact_activity_and_expiry(self):
        import json
        from types import SimpleNamespace

        machine = Mock()
        led = Mock()
        machine.Pin.side_effect = lambda number, *args, **kwargs: led if number == "LED" else Mock()
        firmware = self.pico_firmware(machine)
        clock = Mock(return_value=0)
        firmware["time"] = SimpleNamespace(ticks_ms=clock, ticks_diff=lambda now, then: now - then)
        request = {"version": 1, "id": "test-request", "board": "test", "capability": "hello", "values": {}}
        firmware["tick"]()
        clock.return_value = 120
        firmware["tick"]()
        self.assertIsNone(firmware["response"](json.dumps({**request, "board": "other"})))
        self.assertIn("result", json.loads(firmware["response"](json.dumps(request))))
        firmware["tick"]()
        request.update(capability="digital_write", values={"GP3": True})
        firmware["response"](json.dumps(request))
        firmware["tick"]()
        clock.return_value = 240
        firmware["tick"]()
        clock.return_value = 12120
        firmware["tick"]()
        self.assertEqual(led.value.call_args_list, [call(True), call(False), call(True), call(False), call(True), call(False)])

    def test_pico_installs_firmware_with_saved_interface_settings(self):
        from types import SimpleNamespace

        from backend.plugins.hardware_interfaces.pico_interface import plugin

        options = {
            "board_id": "garden", "transport": "mqtt", "firmware_usb_path": "/dev/ttyACM0",
            "broker": "pi.local", "port": 1883, "username": "pico", "password": "quote'\"\n",
            "wifi_ssid": "Garden Wi-Fi", "wifi_password": "test wireless",
        }
        pico = plugin.Pico(options, Mock(mock=False))
        with patch("serial.tools.list_ports.comports", return_value=[
            SimpleNamespace(device="/dev/ttyACM0", vid=0x2E8A, pid=0x0005),
        ]), patch.object(plugin.subprocess, "run") as upload:
            def inspect(command, **kwargs):
                settings_file = Path(command[command.index("cp") + 1])
                settings = {}
                exec(settings_file.read_text(), settings)
                self.assertEqual({key: value for key, value in settings.items() if key != "__builtins__"}, {
                    "BOARD_ID": "garden", "TRANSPORT": "mqtt", "MQTT_HOST": "pi.local", "MQTT_PORT": 1883,
                    "MQTT_USERNAME": b"pico", "MQTT_PASSWORD": options["password"].encode(),
                    "WIFI_SSID": "Garden Wi-Fi", "WIFI_PASSWORD": options["wifi_password"],
                })
                self.assertEqual(command[3:5], ["connect", "/dev/ttyACM0"])
                self.assertIn(str(KINDS["pico_interface"].root / "downloads" / "main.py"), command)
                self.assertEqual(command[-1], "reset")
                self.assertNotIn(options["password"], command)
                self.assertEqual(kwargs["stdout"], plugin.subprocess.DEVNULL)

            upload.side_effect = inspect
            pico.run("install_firmware", {})
        upload.assert_called_once()
        self.assertEqual(plugin.firmware_settings({"board_id": "usb", "transport": "serial"}),
                         "BOARD_ID = 'usb'\nTRANSPORT = 'usb'\n")

    def test_encoder_keeps_cross_pin_order_and_workflow_events(self):
        from backend.plugins.runtime.interface_drivers import InterfaceEncoder
        from backend.plugins.sdk import Context

        publish, emit, access = Mock(), Mock(), Mock()
        context = Context("encoder", [], [], True, publish, emit, terminals=("A", "B"), access=access)
        encoder = InterfaceEncoder({"bounce_time": 0}, context)
        self.addCleanup(encoder.close)
        access.side_effect = [
            {name: {"session": "pico", "level": True, "edges": []} for name in ("A", "B")},
            {
                "A": {"session": "pico", "level": True, "edges": [[0, 1, 0], [2, 3, 1]]},
                "B": {"session": "pico", "level": True, "edges": [[1, 2, 0], [3, 4, 1]]},
            },
        ]
        encoder.run("_poll_interface", {})
        encoder.run("_poll_interface", {})
        self.assertEqual(emit.call_args_list, [call("clockwise", {"value": 1}), call("rotated", {"value": 1})])

    @requires("servo")
    def test_servo_angle_and_position_share_calibration(self):
        self.addCleanup(KINDS["servo"].close)
        hardware = self.manager
        hardware.add_device("arm", "servo", {"pins": [18], "options": {
            "min_angle": 0, "max_angle": 180, "min_pulse_width": 0.0006, "max_pulse_width": 0.0024,
        }})
        self.assertEqual(hardware.describe("arm")["ports"], {"value": 0, "angle": 90})
        self.assertEqual(hardware.execute_action("arm", "set_angle", {"angle": 135})["ports"],
                         {"value": 0.5, "angle": 135})
        self.assertEqual(hardware.set_servo("arm", -1)["ports"],
                         {"value": -1, "angle": 0})
        with self.assertRaises(ValueError):
            hardware.execute_action("arm", "set_angle", {"angle": 181})

    @requires("pca9685_interface", "servo")
    def test_pca9685_servo_requires_50_hz(self):
        hardware = self.manager
        self.addCleanup(KINDS["servo"].close)
        hardware.add_device("pwm", "pca9685_interface", {})
        config = {"connection": {"interface_id": "pwm", "terminals": {"SIGNAL": "LED0"}}}
        with self.assertRaisesRegex(ValueError, "servo_write"):
            hardware.add_device("servo", "servo", config)
        hardware.add_device("pwm", "pca9685_interface", {"options": {"frequency": 50}})
        hardware.add_device("servo", "servo", config)
        self.assertEqual(hardware.execute_action("servo", "servo_max")["ports"], {"value": 1, "angle": 90})
        self.assertEqual(hardware.execute_action("servo", "set_angle", {"angle": -45})["ports"],
                         {"value": -0.5, "angle": -45})

    def test_pca9685_writes_only_the_addressed_channel(self):
        plugin = driver("pca9685_interface")
        from backend.plugins.sdk import Context

        with self.assertRaisesRegex(ValueError, "broadcast address"):
            plugin.resolve("pca9685_interface", {"address": 0x70})
        with patch.object(plugin, "SMBus") as bus:
            context = Context("pwm", [], [], False, Mock(), Mock())
            controller = plugin.open_device("pca9685_interface", {"address": 64, "frequency": 200}, context)
        self.addCleanup(controller.close)
        writes = bus.return_value.write_i2c_block_data
        writes.assert_any_call(64, 0xFE, [30])
        writes.reset_mock()
        controller.exchange("pwm_write", {"LED3": 0.5, "LED8": 1})
        controller.exchange("digital_write", {"LED3": False})
        self.assertEqual(writes.call_args_list, [
            call(64, 0x12, [0, 0, 0, 8]),
            call(64, 0x26, [0, 16, 0, 0]),
            call(64, 0x12, [0, 0, 0, 16]),
        ])
        writes.side_effect = OSError("I2C write failed")
        with self.assertRaises(OSError):
            controller.exchange("pwm_write", {"LED8": 0.75})
        self.assertEqual(controller.run(READ_STATE, {})["last_written_duty_cycles"]["LED8"], 1.0)
        self.assertEqual(context.emit.call_args_list, [
            call("channel_changed", {"pin": "LED3", "previous": 0.0, "value": 0.5}),
            call("channel_changed", {"pin": "LED8", "previous": 0.0, "value": 1.0}),
            call("channel_changed", {"pin": "LED3", "previous": 0.5, "value": 0.0}),
        ])
