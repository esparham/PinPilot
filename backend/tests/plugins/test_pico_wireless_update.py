import os
import runpy
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from backend.plugins.hardware_interfaces.pico_interface import firmware, wireless_update
from backend.plugins.hardware_interfaces.pico_interface.downloads import pinpilot_ota as ota
from backend.plugins.hardware_interfaces.pico_interface.settings import LAUNCHER, OTA, firmware_settings


class PicoWirelessUpdateTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.root = Path(folder)
        self.options = {"transport": "mqtt", "board_id": "bedroom", "broker": "broker", "port": 1883}
        self.context = SimpleNamespace(mock=False, instance_id="test-pico")
        options = firmware.usb_options(self.context.instance_id, self.options)
        self.key = options["update_key"]
        self.app = self.file(ota.APP)
        self.app.write_bytes(b"# previous Pico app\n")
        self.file("/settings.py").write_text(firmware_settings(options))
        self.file("/main.py").write_bytes(LAUNCHER.read_bytes())
        self.file("/pinpilot_ota.py").write_bytes(OTA.read_bytes())
        self.next_app = self.root / "bundled.py"
        self.next_app.write_bytes(b"# new Pico app\n" * 700)
        self.enterContext(patch.object(wireless_update, "MAIN", self.next_app))
        self.enterContext(patch.object(wireless_update, "time", SimpleNamespace(
            monotonic=self.clock, sleep=lambda seconds: None,
        )))
        self.now = 0
        self.device_os = SimpleNamespace(
            rename=lambda a, b: os.rename(self.file(a), self.file(b)),
            remove=lambda path: os.remove(self.file(path)),
            urandom=os.urandom,
        )
        self.enterContext(patch.object(ota, "os", self.device_os))
        self.enterContext(patch.object(ota, "open", lambda path, mode: open(self.file(path), mode), create=True))
        self.board = ota.FirmwareUpdate(self.key, self.reboot, trial=False)
        self.drop_write_reply = False
        self.drop_reboot_replies = False
        self.corrupt_chunk = False
        self.requests = []

    def file(self, path):
        return self.root / path.lstrip("/")

    def clock(self):
        self.now += 0.1
        return self.now

    def reboot(self):
        self.file(ota.TRIAL).unlink(missing_ok=True)
        if self.file(ota.NEXT).exists():
            self.file(ota.NEXT).rename(self.file(ota.TRIAL))
        self.board = ota.FirmwareUpdate(self.key, self.reboot, trial=self.file(ota.TRIAL).exists())

    def transfer(self, capability, values):
        if capability == "hello":
            return {"capabilities": ["firmware_update"]}
        operation = values["operation"]
        self.requests.append(operation)
        if operation == "write" and self.corrupt_chunk:
            data = values["data"]
            values = {**values, "data": ("ff" if data[:2] != "ff" else "00") + data[2:]}
        result = self.board.request(values)
        restarted = self.board.restart
        self.board.after_reply()
        if operation == "write" and self.drop_write_reply:
            self.drop_write_reply = False
            raise ValueError(wireless_update.UNAVAILABLE)
        if restarted and self.drop_reboot_replies:
            raise ValueError(wireless_update.UNAVAILABLE)
        return result

    def test_availability_checks_the_board_without_writing_firmware(self):
        self.assertTrue(wireless_update.available(self))
        self.assertEqual(self.requests, ["status"])
        self.assertFalse(self.file(ota.UPLOAD).exists())
        self.board.config = "0" * 64
        self.assertFalse(wireless_update.available(self))

    def test_confirms_multi_chunk_update_after_lost_replies_and_keeps_settings(self):
        settings = self.file("/settings.py").read_bytes()
        self.drop_write_reply = self.drop_reboot_replies = True
        wireless_update.install(self)
        self.assertEqual(self.app.read_bytes(), self.next_app.read_bytes())
        self.assertEqual(self.file("/settings.py").read_bytes(), settings)
        self.assertFalse(self.file(ota.TRIAL).exists())
        self.assertIn("confirm", self.requests)
        self.requests.clear()
        wireless_update.install(self)
        self.assertEqual(self.requests, ["status"])

    def test_corrupted_transfer_never_boots(self):
        self.corrupt_chunk = True
        with self.assertRaisesRegex(ValueError, "did not match the authorized image"):
            wireless_update.install(self)
        self.assertEqual(self.app.read_bytes(), b"# previous Pico app\n")
        self.assertFalse(self.file(ota.NEXT).exists())

    def test_unsigned_upload_cannot_modify_flash(self):
        state = self.board.status("a" * 32)
        with self.assertRaisesRegex(ValueError, "Invalid firmware update authorization"):
            self.board.request({"operation": "begin", "token": state["challenge"],
                                "image": "0" * 64, "size": 20, "proof": "0" * 64})
        self.assertFalse(self.file(ota.UPLOAD).exists())

    def test_settings_drift_requires_usb(self):
        self.file("/settings.py").write_text("# settings edited on the board\n")
        with self.assertRaisesRegex(ValueError, "Run USB setup"):
            wireless_update.install(self)
        self.assertEqual(self.requests, ["status"])

    def test_missing_update_capability_requires_usb(self):
        with patch.object(self, "transfer", return_value={"capabilities": []}):
            with self.assertRaisesRegex(ValueError, "run MQTT setup once"):
                wireless_update.install(self)

    def test_launcher_discards_unconfirmed_trial_before_loading_current_app(self):
        self.file(ota.TRIAL).write_text("# unconfirmed app\n")
        watchdog = SimpleNamespace(start_trial=lambda: self.fail("unexpected trial"))
        normal_app = SimpleNamespace()
        with patch.dict(sys.modules, {"machine": SimpleNamespace(), "os": self.device_os,
                                      "pinpilot_ota": ota, "pinpilot_app": normal_app}), patch.object(
            ota, "start_trial", watchdog.start_trial,
        ):
            runpy.run_path(str(LAUNCHER), run_name="__main__")
        self.assertFalse(self.file(ota.TRIAL).exists())
        self.assertEqual(self.app.read_bytes(), b"# previous Pico app\n")
