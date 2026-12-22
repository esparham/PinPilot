"""CLI checks against the real service routes in disposable mock state."""
import io
import json
import os
import tempfile
import unittest
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from backend import cli, main
from backend.storage.db import initialize_database


class ServiceCliTests(unittest.TestCase):
    def test_commands_use_authenticated_routes_and_preserve_project_files(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            'PINPILOT_DB_PATH': str(Path(directory) / 'state.db'),
            'PINPILOT_SECRET_KEY': 'cli-test-only', 'PINPILOT_WEB_SETUP': '1',
        }):
            initialize_database()
            client = TestClient(main.api)
            self.assertEqual(client.post('/api/auth/setup', json={
                'username': 'admin', 'password': 'fixture-password',
            }).status_code, 201)
            client.post('/api/auth/logout')
            project = Path(directory) / 'project.json'

            def invoke(arguments, password='fixture-password'):
                output = io.StringIO()
                with patch.object(cli.httpx, 'Client', return_value=nullcontext(client)), patch.object(cli, 'getpass', return_value=password), redirect_stdout(output), redirect_stderr(io.StringIO()):
                    result = cli.main(arguments)
                self.assertFalse(client.get('/api/auth/session').json()['authenticated'])
                return result, output.getvalue()

            self.assertEqual(invoke(['status'])[0], 0)
            self.assertEqual(invoke(['workflow', 'list'])[0], 1)
            prefix = ['--username', 'admin']
            self.assertEqual(invoke(prefix + ['workflow', 'list'], 'wrong-password')[0], 1)
            result, output = invoke(prefix + ['workflow', 'list'])
            self.assertEqual((result, json.loads(output)), (0, []))
            self.assertEqual(invoke(prefix + ['project', 'export', str(project)])[0], 0)
            original = project.read_bytes()
            self.assertEqual(invoke(prefix + ['project', 'export', str(project)])[0], 1)
            self.assertEqual(project.read_bytes(), original)
            self.assertEqual(project.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(original)['version'], 1)
            self.assertEqual(invoke(prefix + ['project', 'import', str(project), '--dry-run'])[0], 0)
            self.assertEqual(invoke(prefix + ['project', 'import', str(project)])[0], 1)
            self.assertEqual(invoke(prefix + ['project', 'import', str(project), '--yes'])[0], 0)
            self.assertEqual(invoke(prefix + ['workflow', 'run', 'missing'])[0], 1)
            self.assertEqual(invoke(prefix + ['doctor'])[0], 0)
            client.post('/api/auth/login', json={'username': 'admin', 'password': 'fixture-password'})
            workflow = client.post('/api/workflows', json={'name': 'CLI manual', 'steps': [
                {'id': 'start', 'kind': 'trigger', 'capability': 'manual'},
                {'id': 'finish', 'kind': 'fields', 'after': 'start', 'inputs': {'ok': True}},
            ]}).json()
            path = f"/api/workflows/{workflow['id']}"
            published = client.post(path + '/publish', json={'revision': workflow['revision']})
            self.assertEqual(published.status_code, 200, published.text)
            client.post('/api/auth/logout')
            result, output = invoke(prefix + ['workflow', 'run', workflow['id']])
            self.assertEqual((result, json.loads(output)['status']), (0, 'succeeded'))
            with patch.object(main.service.mqtt, 'status', 'unavailable'):
                self.assertEqual(invoke(prefix + ['doctor'])[0], 1)

    def test_transport_failure_and_failed_workflow_exit_nonzero(self):
        def handler(request):
            if request.url.path == '/api/auth/login':
                self.assertEqual(json.loads(request.content)['password'], 'fixture-password')
                return httpx.Response(200, json={'id': 'admin'})
            if request.url.path == '/api/auth/logout':
                return httpx.Response(200, json={'ok': True})
            return httpx.Response(200, json={'status': 'failed'})

        client = httpx.Client(base_url="http://testserver", transport=httpx.MockTransport(handler))
        with patch.object(cli.httpx, 'Client', return_value=client), patch.object(cli.sys, 'stdin', io.StringIO('fixture-password\n')), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(['--username', 'admin', '--password-stdin', 'workflow', 'run', 'fixture']), 1)
        with patch.object(cli.httpx, 'Client', side_effect=httpx.ConnectError('offline')), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(['status']), 1)
