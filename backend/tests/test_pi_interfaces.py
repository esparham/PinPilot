import subprocess
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import main
from backend.api import system
from backend.runtime import pi_interfaces
from backend.security.auth import require_user


class PiInterfaceTests(unittest.TestCase):
    def setUp(self):
        resources = ExitStack()
        self.addCleanup(resources.close)
        state = resources.enter_context(tempfile.TemporaryDirectory())
        self.state = Path(state)
        model = self.state / "model"
        model.write_bytes(b"Raspberry Pi 5 Model B\x00")
        command = self.state / "raspi-config"
        command.touch()
        resources.enter_context(patch.multiple(
            pi_interfaces, BOARD_MODEL=model, RUNTIME_DIR=self.state, RASPI_CONFIG=command,
        ))

    def test_only_allowlisted_boolean_changes_reach_raspi_config(self):
        with (
            patch.object(pi_interfaces, "_raspi_config") as run,
            patch.object(pi_interfaces, "_schedule_reboot") as reboot,
        ):
            for change in (
                {"interface": "ssh", "enabled": True},
                {"interface": "i2c", "enabled": 0},
                {"interface": "spi", "enabled": True, "extra": "do_ssh"},
                {"reboot": 1},
                {"reboot": True, "extra": "run something else"},
                {"system": True, "hostname": "-invalid"},
                {"system": True, "hostname": "pi/invalid\n"},
                {"system": True, "hostname": "a" * 64},
                {"system": True, "ssh_enabled": 0},
                {"system": True, "ssh_enabled": False, "hostname": "test-pi"},
            ):
                with self.subTest(change=change):
                    self.assertEqual(pi_interfaces.handle_request(change), {"status": "invalid_request"})
            run.assert_not_called()
            reboot.assert_not_called()

    def test_change_is_verified_and_reboot_marker_survives_requests(self):
        states = dict.fromkeys(pi_interfaces.INTERFACES, False)

        def fake_raspi_config(operation, *args):
            verb, interface = operation.split("_", 1)
            if verb == "do":
                states[interface] = args == ("0",)
            return "0" if states[interface] else "1"

        with patch.object(pi_interfaces, "_raspi_config", side_effect=fake_raspi_config) as run:
            self.assertFalse(pi_interfaces.handle_request({})["reboot_pending"])
            result = pi_interfaces.handle_request({"interface": "i2c", "enabled": True})
            run.assert_any_call("do_i2c", "0")
            self.assertTrue(result["interfaces"]["i2c"])
            self.assertFalse(result["change_failed"])
            self.assertTrue(pi_interfaces.handle_request({})["reboot_pending"])
            run.reset_mock()
            pi_interfaces.handle_request({"interface": "i2c", "enabled": True})
            self.assertTrue(all(call.args[0].startswith("get_") for call in run.call_args_list))

    def test_failed_write_reports_config_read_back_after_the_attempt(self):
        def fake_raspi_config(operation, *args):
            return None if operation.startswith("do_") else "1"

        with patch.object(pi_interfaces, "_raspi_config", side_effect=fake_raspi_config):
            result = pi_interfaces.handle_request({"interface": "serial_cons", "enabled": True})
        self.assertFalse(result["interfaces"]["serial_cons"])
        self.assertTrue(result["change_failed"])
        self.assertTrue(result["reboot_pending"])

    def test_api_requires_auth_and_never_uses_helper_in_mock_mode(self):
        client = TestClient(main.api)
        endpoint = "/api/settings/pi-interfaces"
        change = {"interface": "spi", "enabled": True}
        self.assertEqual(client.get(endpoint).status_code, 401)
        self.assertEqual(client.put(endpoint, json=change).status_code, 401)
        with (
            patch.dict(main.api.dependency_overrides, {require_user: lambda: {}}),
            patch.object(system.service.manager, "mock", True),
            patch.object(system, "request_interfaces") as helper,
        ):
            self.assertEqual(client.get(endpoint).json(), {"status": "mock"})
            self.assertEqual(client.put(endpoint, json=change).status_code, 409)
            helper.assert_not_called()

    def test_client_can_use_the_standalone_socket_when_the_packaged_socket_is_missing(self):
        response = {"status": "ready"}
        with patch.object(pi_interfaces, "_request_socket", side_effect=[FileNotFoundError, response]) as request:
            self.assertEqual(pi_interfaces.request_interfaces(), response)
        self.assertEqual(
            [call.args[0] for call in request.call_args_list],
            [pi_interfaces.SOCKET_PATH, pi_interfaces.DEVELOPMENT_SOCKET_PATH],
        )

    def test_helper_schedules_a_fixed_delayed_reboot(self):
        with patch.object(pi_interfaces.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
            self.assertEqual(pi_interfaces.handle_request({"reboot": True}), {"status": "scheduled"})
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0], [
            "/usr/bin/systemd-run", "--quiet", "--on-active=5s", "--unit=pinpilot-requested-reboot",
            "/usr/bin/systemctl", "--no-block", "reboot",
        ])

    def test_reboot_endpoint_requires_an_authenticated_explicit_confirmation(self):
        client = TestClient(main.api)
        endpoint = "/api/settings/pi-interfaces/reboot"
        with patch.object(system, "request_interfaces", return_value={"status": "scheduled"}) as helper:
            self.assertEqual(client.post(endpoint, json={"confirm": True}).status_code, 401)
            helper.assert_not_called()
            with patch.dict(main.api.dependency_overrides, {require_user: lambda: {}}):
                with patch.object(system.service.manager, "mock", True):
                    self.assertEqual(client.post(endpoint, json={"confirm": True}).status_code, 409)
                with patch.object(system.service.manager, "mock", False):
                    self._assert_confirmed_reboot(client, endpoint, helper)

    def _assert_confirmed_reboot(self, client, endpoint, helper):
        self.assertEqual(client.post(endpoint, json={"confirm": False}).status_code, 409)
        self.assertEqual(client.post(endpoint, data={"confirm": "true"}).status_code, 422)
        helper.assert_not_called()
        self.assertEqual(client.post(endpoint, json={"confirm": True}).status_code, 202)
        helper.assert_called_once_with({"reboot": True})

    def test_hostname_change_reads_back_configured_and_running_names(self):
        with (
            patch.object(pi_interfaces, "_raspi_config", side_effect=["old-pi", "", "new-pi"]) as run,
            patch.object(pi_interfaces, "_ssh_status", return_value=None),
            patch.object(pi_interfaces, "_ip_addresses", return_value=[]),
            patch.object(pi_interfaces, "_command_output", return_value="Etc/UTC"),
            patch.object(pi_interfaces.socket, "gethostname", return_value="old-pi"),
        ):
            result = pi_interfaces.handle_request({"system": True, "hostname": "new-pi"})
        run.assert_any_call("do_hostname", "new-pi")
        self.assertEqual(result["hostname"], "new-pi")
        self.assertEqual(result["active_hostname"], "old-pi")
        self.assertFalse(result["change_failed"])

    def test_socket_activated_ssh_is_reported_without_changing_the_service(self):
        units = (
            "Id=ssh.service\nLoadState=loaded\nUnitFileState=disabled\nActiveState=inactive\n\n"
            "Id=ssh.socket\nLoadState=loaded\nUnitFileState=enabled\nActiveState=active"
        )
        with (
            patch.object(pi_interfaces, "_command_output", side_effect=[units, "Etc/UTC"]),
            patch.object(pi_interfaces, "_raspi_config", return_value="test-pi") as run,
            patch.object(pi_interfaces, "_ip_addresses", return_value=[]),
        ):
            result = pi_interfaces.handle_request({"system": True, "ssh_enabled": False})
        self.assertEqual(result["ssh"], {"enabled": True, "active": True, "editable": False})
        self.assertTrue(result["change_failed"])
        run.assert_called_once_with("get_hostname")

    def test_ssh_toggle_checks_the_active_and_boot_states(self):
        initial = {"enabled": True, "active": True, "editable": True}
        stopped_at_boot_only = {"enabled": False, "active": True, "editable": True}
        with (
            patch.object(pi_interfaces, "_ssh_status", side_effect=[initial, stopped_at_boot_only]),
            patch.object(pi_interfaces, "_raspi_config", return_value="test-pi") as run,
            patch.object(pi_interfaces, "_ip_addresses", return_value=[]),
            patch.object(pi_interfaces, "_command_output", return_value="Etc/UTC"),
        ):
            result = pi_interfaces.handle_request({"system": True, "ssh_enabled": False})
        run.assert_any_call("do_ssh", "1", timeout=12)
        self.assertEqual(result["ssh"], stopped_at_boot_only)
        self.assertTrue(result["change_failed"])

    def test_system_api_requires_auth_and_rejects_invalid_or_mixed_changes(self):
        client = TestClient(main.api)
        endpoint = "/api/settings/pi-system"
        with patch.object(system, "request_interfaces", return_value={"status": "ready"}) as helper:
            self.assertEqual(client.get(endpoint).status_code, 401)
            self.assertEqual(client.put(endpoint, json={"ssh_enabled": False}).status_code, 401)
            with patch.dict(main.api.dependency_overrides, {require_user: lambda: {}}):
                with patch.object(system.service.manager, "mock", True):
                    self.assertEqual(client.get(endpoint).json(), {"status": "mock"})
                    self.assertEqual(client.put(endpoint, json={"ssh_enabled": False}).json(), {"status": "mock"})
                with patch.object(system.service.manager, "mock", False):
                    self.assertEqual(client.put(endpoint, json={"hostname": "bad host"}).status_code, 422)
                    self.assertEqual(client.put(endpoint, json={"hostname": "new-pi", "ssh_enabled": False}).status_code, 422)
                    helper.assert_not_called()
                    self.assertEqual(client.put(endpoint, json={"hostname": "new-pi"}).json(), {"status": "ready"})
                    helper.assert_called_once_with({"system": True, "hostname": "new-pi"})

    def test_localisation_changes_are_limited_to_host_choices_and_read_back(self):
        options = {
            "timezone": {"Europe/Berlin": "Europe/Berlin", "Etc/UTC": "Etc/UTC"},
            "locale": {"en_GB.UTF-8": "en_GB.UTF-8"},
            "keyboard": {"us": "English (US)"},
            "wlan_country": {"DE": "Germany"},
        }
        with (
            patch.object(pi_interfaces, "_localisation_choices", return_value=options),
            patch.object(pi_interfaces, "_read_timezone", side_effect=["Etc/UTC", "Etc/UTC", "Europe/Berlin"]),
            patch.object(pi_interfaces, "_read_locale", return_value="en_GB.UTF-8"),
            patch.object(pi_interfaces, "_read_keyboard", return_value="us"),
            patch.object(pi_interfaces, "_read_wlan_country", return_value="DE"),
            patch.object(pi_interfaces, "_apply_localisation", return_value=True) as apply,
        ):
            change = {"localisation": True, "setting": "timezone", "value": "Europe/../Berlin"}
            self.assertTrue(pi_interfaces.handle_request(change)["change_failed"])
            apply.assert_not_called()
            change["value"] = "Europe/Berlin"
            result = pi_interfaces.handle_request(change)
        apply.assert_called_once_with("timezone", "Europe/Berlin")
        self.assertEqual(result["settings"]["timezone"], "Europe/Berlin")
        self.assertFalse(result["change_failed"])

    def test_localisation_api_requires_auth_and_mock_mode_skips_host_access(self):
        client = TestClient(main.api)
        endpoint = "/api/settings/pi-localisation"
        change = {"setting": "wlan_country", "value": "DE"}
        with patch.object(system, "request_interfaces", return_value={"status": "ready"}) as helper:
            self.assertEqual(client.get(endpoint).status_code, 401)
            self.assertEqual(client.put(endpoint, json=change).status_code, 401)
            with patch.dict(main.api.dependency_overrides, {require_user: lambda: {}}):
                with patch.object(system.service.manager, "mock", True):
                    self.assertEqual(client.put(endpoint, json=change).json(), {"status": "mock"})
                    helper.assert_not_called()
                with patch.object(system.service.manager, "mock", False):
                    self.assertEqual(client.put(endpoint, json=change).json(), {"status": "ready"})
                    helper.assert_called_once_with({"localisation": True, **change})

    def test_new_locale_is_generated_without_removing_existing_locales(self):
        locale_gen = self.state / "locale.gen"
        original = "# Existing configuration\nen_GB.UTF-8 UTF-8\n"
        locale_gen.write_text(original)
        with (
            patch.object(pi_interfaces, "LOCALE_GEN", locale_gen),
            patch.object(pi_interfaces, "_installed_locales", side_effect=[{"en_GB.UTF-8"}, {"en_GB.UTF-8", "de_DE.UTF-8"}]),
            patch.object(pi_interfaces, "_command_output", return_value="") as run,
        ):
            self.assertTrue(pi_interfaces._enable_locale("de_DE.UTF-8"))
        run.assert_called_once_with("/usr/bin/localedef", "-i", "de_DE", "-f", "UTF-8", "de_DE.UTF-8", timeout=16)
        self.assertEqual(locale_gen.read_text(), original + "de_DE.UTF-8 UTF-8\n")
