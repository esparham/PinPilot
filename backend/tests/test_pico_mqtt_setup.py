import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from backend.api import devices
from backend.plugins.hardware_interfaces.pico_interface import plugin, setup


class PicoMqttDiscoveryTests(unittest.TestCase):
    def test_helper_command_is_available_only_when_the_checkout_script_is_needed(self):
        with (
            TemporaryDirectory(prefix="pinpilot checkout ") as folder,
            patch.object(setup, "ports", return_value=[]),
            patch.object(setup, "lan", return_value=""),
            patch.object(setup, "bootsel", return_value=False),
            patch.object(setup.broker, "detect", return_value={"os": "Linux", "helper": False, "canInstall": False}) as detect,
        ):
            checkout = Path(folder)
            script = checkout / "deploy/install-pico-broker.sh"
            with patch.object(setup, "ROOT", checkout):
                self.assertNotIn("helperInstallCommand", setup.scan())
                script.parent.mkdir()
                script.touch()
                self.assertEqual(
                    setup.scan()["helperInstallCommand"],
                    f'cd \'{checkout}\' &&\nsudo sh deploy/install-pico-broker.sh "$(id -gn)"',
                )
                detect.return_value["canInstall"] = True
                self.assertNotIn("helperInstallCommand", setup.scan())
                detect.return_value.update(canInstall=False, helper=True)
                self.assertNotIn("helperInstallCommand", setup.scan())


class PicoMqttSetupTests(unittest.IsolatedAsyncioTestCase):
    async def stream(self, usb_result, runtime_results, *, diagnostics=False, manage=False, login_failure=None,
                     env=False):
        def usb_setup(options, report, **flags):
            report("preflight")
            report(usb_result)

        def verify_environment(options, report, *, update):
            if update:
                report("environment")
                report("restart")

        options = {"transport": "mqtt", "board_id": "bedroom", "broker": "192.168.10.10", "port": 1883,
                   "username": "pico", "password": "test-password", "wifi_ssid": "test-network"}
        with (
            patch.object(devices.service.manager, "mock", False),
            patch.object(devices, "pico_options", return_value=options),
            patch.object(devices.firmware, "fingerprint", return_value="verified-files"),
            patch.object(devices.service, "set_setting") as set_setting,
            patch.object(devices.service, "run_device_action", side_effect=runtime_results) as read_state,
            patch.object(devices.asyncio, "sleep"),
            patch.object(devices, "test_connection", return_value=login_failure) as test_login,
            patch.object(setup, "setup_pico_mqtt", side_effect=usb_setup) as usb_setup_call,
            patch.object(setup, "report_environment", side_effect=verify_environment) as environment_call,
        ):
            response = await devices.provision_pico("test-pico", diagnostics=diagnostics, manage=manage, env=env)
            events = [chunk.strip() async for chunk in response.body_iterator]
        if diagnostics or manage:
            test_login.assert_not_called()
        else:
            self.assertEqual(test_login.call_args.args[0].username, "pico")
            self.assertEqual(test_login.call_args.kwargs, {"mqtt_v5": False})
        if login_failure:
            usb_setup_call.assert_not_called()
        else:
            usb_setup_call.assert_called_once_with(
                devices.firmware.usb_options("test-pico", options), unittest.mock.ANY,
                diagnostics=diagnostics, manage=manage, probe_network=diagnostics,
            )
        if not diagnostics and events[-1] == "done":
            environment_call.assert_called_once_with(options, unittest.mock.ANY, update=env)
        else:
            environment_call.assert_not_called()
        return events, read_state, set_setting

    async def test_setup_waits_for_matching_reply_after_reboot(self):
        events, read_state, _ = await self.stream("done", [
            ({}, {"connected": True, "board_id": "different-board"}, {}),
            ({}, {"connected": True, "board_id": "bedroom"}, {}),
        ])
        self.assertEqual(events, ["brokerLogin", "preflight", "reconnect", "done"])
        self.assertEqual(read_state.await_count, 2)

    async def test_diagnostics_reports_board_that_fails_to_reconnect(self):
        events, read_state, set_setting = await self.stream(
            "done", [({}, {"connected": False}, {})] * 12, diagnostics=True,
        )
        self.assertEqual(events, ["preflight", "reconnect", "error:link"])
        self.assertEqual(read_state.await_count, 12)
        set_setting.assert_called_once_with(devices.firmware.key("test-pico"), "verified-files")

    async def test_usb_error_skips_the_connection_check(self):
        events, read_state, _ = await self.stream("error:drift", [], diagnostics=True)
        self.assertEqual(events, ["preflight", "error:drift"])
        read_state.assert_not_awaited()

    async def test_live_reply_wins_over_a_temporary_wifi_failure(self):
        events, _, set_setting = await self.stream(
            "error:wifi", [({}, {"connected": True, "board_id": "bedroom"}, {})], diagnostics=True,
        )
        self.assertEqual(events, ["preflight", "reconnect", "done"])
        set_setting.assert_called_once_with(devices.firmware.key("test-pico"), "verified-files")

    async def test_wifi_failure_is_reported_when_the_pico_still_cannot_reply(self):
        events, _, set_setting = await self.stream(
            "error:wifi", [({}, {"connected": False}, {})] * 12, diagnostics=True,
        )
        self.assertEqual(events, ["preflight", "reconnect", "error:wifi"])
        set_setting.assert_not_called()

    async def test_environment_update_follows_the_live_reply(self):
        events, _, _ = await self.stream("done", [({}, {"connected": True, "board_id": "bedroom"}, {})], env=True)
        self.assertEqual(events, ["brokerLogin", "preflight", "reconnect", "environment", "restart", "done"])

    async def test_rejected_existing_account_leaves_the_pico_untouched(self):
        events, read_state, set_setting = await self.stream(None, [], login_failure="Not authorized")
        self.assertEqual(events, ["brokerLogin", "error:mqttAuth"])
        read_state.assert_not_awaited()
        set_setting.assert_not_called()

    async def test_managed_setup_does_not_require_the_new_account_to_exist(self):
        events, _, _ = await self.stream("done", [({}, {"connected": True, "board_id": "bedroom"}, {})], manage=True)
        self.assertEqual(events, ["preflight", "reconnect", "done"])

    def test_driver_reports_broker_authentication_rejection(self):
        context = SimpleNamespace(mock=False, publish_status=lambda status: None)
        pico = plugin.Pico({"transport": "mqtt", "board_id": "bedroom", "broker": "broker", "port": 1883}, context)

        class AuthenticationRejected:
            is_failure = True

            def __str__(self):
                return "Not authorized"

        with patch.object(plugin.mqtt, "Client") as factory:
            client = factory.return_value
            client.loop_start.side_effect = lambda: client.on_connect(client, None, {}, AuthenticationRejected(), None)
            with self.assertRaisesRegex(ValueError, "MQTT broker rejected the connection: Not authorized"):
                pico.transfer("hello", {})
            client.disconnect.assert_called_once()
