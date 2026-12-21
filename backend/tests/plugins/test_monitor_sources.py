import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from types import SimpleNamespace

from backend.plugins.core.package import Package
from backend.plugins.data_sources.bluetooth_le.plugin import BluetoothLE
from backend.plugins.data_sources.network_monitor.plugin import NetworkMonitor
from backend.plugins.data_sources.serial_usb.plugin import SerialUSB
from backend.plugins.data_sources.ssh.plugin import SSH
from backend.plugins.data_sources.system_monitor.plugin import SystemMonitor
from backend.plugins.data_sources.telegram_bot.plugin import resolve


class MonitorSourcesTests(unittest.TestCase):
    def test_source_manifests(self):
        root = Path(__file__).resolve().parents[2] / 'plugins/data_sources'
        for kind in ('system_monitor', 'network_monitor', 'serial_usb', 'bluetooth_le', 'ssh', 'telegram_bot'):
            with self.subTest(kind=kind):
                package = Package(root / kind, builtin=True)
                definition = package.contract(kind).public_dict()
                self.assertEqual(definition['direction'], 'source')
                self.assertEqual(definition['panels']['source'], f'/api/plugin-assets/{package.id}/index.html')
        actions = resolve('telegram_bot', {'poll_enabled': True, 'poll_interval_seconds': 5})['actions']
        self.assertTrue(next(action for action in actions if action['name'] == 'poll_updates')['always_sample'])
        self.assertEqual(resolve('telegram_bot', {'poll_enabled': False}), {})

    def test_system_metrics(self):
        context = MagicMock()
        reading = SystemMonitor({'disk_path': '/'}, context).run('read', {})
        self.assertGreaterEqual(reading['cpu_percent'], 0)
        self.assertLessEqual(reading['memory_percent'], 100)
        self.assertGreater(reading['uptime_seconds'], 0)
        context.publish.assert_called_once_with(reading)

    def test_network_transitions(self):
        context = MagicMock()
        monitor = NetworkMonitor({}, context)
        readings = [{'online': True, 'latency_ms': 1}, {'online': False, 'latency_ms': None},
                    {'online': True, 'latency_ms': 2}]
        with patch('backend.plugins.data_sources.network_monitor.plugin.check', side_effect=readings):
            for _ in readings:
                monitor.run('check', {})
        self.assertEqual([call.args[0] for call in context.emit.call_args_list], ['offline', 'online'])

    def test_serial_binary_exchange(self):
        context = MagicMock()
        serial = SerialUSB({}, context)
        port = MagicMock()
        port.read.return_value = b'\x00\xff'
        with patch.object(serial, 'connect', return_value=port):
            result = serial.run('exchange', {'data': 'ff00', 'encoding': 'hex', 'max_bytes': 2})
        port.write.assert_called_once_with(b'\xff\x00')
        self.assertEqual(result['hex'], '00ff')

    def test_ble_action_returns_reading(self):
        context = MagicMock()
        source = BluetoothLE({'timeout_seconds': 5}, context)
        result = {'hex': 'ff', 'text': '\ufffd', 'bytes_read': 1}
        with patch.object(source, 'perform', new=AsyncMock(return_value=result)):
            self.assertEqual(source.run('read', {'characteristic': '1234'}), result)
        context.publish.assert_called_once_with(result)

    def test_ssh_uses_host_verification_and_no_local_shell(self):
        source = SSH({'host': 'example.invalid', 'username': 'pi', 'port': 22, 'identity_file': '',
                      'known_hosts_file': '', 'timeout_seconds': 5}, MagicMock())
        with patch('backend.plugins.data_sources.ssh.plugin.subprocess.run',
                   return_value=SimpleNamespace(returncode=0, stdout='ok', stderr='')) as run:
            self.assertTrue(source.run('execute', {'command': 'echo ok'})['ok'])
        args = run.call_args.args[0]
        self.assertIn('StrictHostKeyChecking=yes', args)
        self.assertEqual(args[-2:], ['example.invalid', 'echo ok'])
        self.assertFalse(run.call_args.kwargs.get('shell', False))
