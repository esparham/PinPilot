"""Authenticator interoperability and complete browser/API/CLI lifecycle checks."""
import base64
import io
import json
import os
import tempfile
import time
import unittest
from contextlib import closing, nullcontext, redirect_stdout, redirect_stderr
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend import cli, main
from backend.security import two_factor as factor
from backend.security.auth import COOKIE_NAME, socket_is_authenticated
from backend.storage.db import connect, initialize_database
from backend.sql import statement


class TotpCompatibilityTests(unittest.TestCase):
    def test_rfc_6238_sha1_vectors_with_six_digits_and_uri(self):
        secret = b'12345678901234567890'
        for timestamp, expected in [(59, '287082'), (1111111109, '081804'), (1111111111, '050471'),
                                    (1234567890, '005924'), (2000000000, '279037'), (20000000000, '353130')]:
            with self.subTest(timestamp=timestamp), patch.object(factor.time, 'time', return_value=timestamp):
                self.assertEqual(factor.totp(secret).generate(timestamp).decode(), expected)
                self.assertEqual(factor.matching_counter(secret, expected), timestamp // 30)
                self.assertIsNone(factor.matching_counter(secret, expected, timestamp // 30))
        uri = urlsplit(factor.totp(secret).get_provisioning_uri('admin@example.test', 'PinPilot'))
        query = parse_qs(uri.query)
        self.assertEqual((uri.scheme, uri.netloc), ('otpauth', 'totp'))
        self.assertEqual(query['secret'], [base64.b32encode(secret).decode()])
        self.assertEqual((query['issuer'], query['algorithm'], query['digits'], query['period']),
                         (['PinPilot'], ['SHA1'], ['6'], ['30']))


class TwoFactorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        environment = patch.dict(os.environ, {
            'PINPILOT_DB_PATH': str(Path(self.directory.name) / 'state.db'),
            'PINPILOT_SECRET_KEY': 'two-factor-tests-only', 'PINPILOT_WEB_SETUP': '1',
        })
        environment.start()
        self.addCleanup(environment.stop)
        initialize_database()
        self.client = TestClient(main.api)
        self.addCleanup(self.client.close)
        self.password = 'fixture-password'
        self.credentials = {'username': 'admin', 'password': self.password}
        self.user = self.client.post('/api/auth/setup', json=self.credentials).json()

    def manage(self, action, code='', password=None):
        return self.client.post('/api/auth/2fa/' + action, json={
            'password': self.password if password is None else password, 'code': code,
        })

    def enroll(self):
        old_token = self.client.cookies.get(COOKIE_NAME)
        setup = self.manage('setup')
        self.assertEqual(setup.status_code, 200, setup.text)
        self.assertIn('no-store', setup.headers['cache-control'])
        data = setup.json()
        self.assertTrue(base64.b64decode(data['qr_code'].split(',')[1]).startswith(b"<?xml"))
        secret = base64.b32decode(data['secret'])
        with closing(connect()) as db:
            state = db.execute(statement('two_factor.state'), (self.user['id'],)).fetchone()
            self.assertNotEqual(state['pending_secret'], secret)
            self.assertIsNone(state['secret'])
        code = factor.totp(secret).generate(time.time()).decode()
        response = self.manage('enable', code)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(self.client.get('/api/auth/session').json()['authenticated'])
        self.assertFalse(socket_is_authenticated({'HTTP_COOKIE': f'{COOKIE_NAME}={old_token}'}))
        codes = response.json()['recovery_codes']
        self.assertEqual(len(set(codes)), 10)
        with closing(connect()) as db:
            state = db.execute(statement('two_factor.state'), (self.user['id'],)).fetchone()
            self.assertIsNone(state['pending_secret'])
            self.assertNotIn(codes[0].replace('-', ''), state['recovery_hashes'])
        return secret, code, codes

    def test_login_requires_both_factors_and_codes_are_single_use(self):
        secret, used, codes = self.enroll()
        self.client.post('/api/auth/logout')
        first = self.client.post('/api/auth/login', json=self.credentials)
        self.assertEqual(first.json(), {'two_factor_required': True})
        self.assertIsNone(self.client.cookies.get(COOKIE_NAME))
        self.assertEqual(self.client.get('/api/devices').status_code, 401)
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': used}).status_code, 401)
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': codes[0]}).status_code, 200)
        self.assertEqual(self.client.get('/api/auth/2fa').json()['recovery_codes_remaining'], 9)
        self.client.post('/api/auth/logout')
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': codes[0]}).status_code, 401)
        future = factor.totp(secret).generate((int(time.time()) // 30 + 1) * 30).decode()
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': future}).status_code, 200)
        self.client.post('/api/auth/logout')
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': future}).status_code, 401)

    def test_replace_codes_disable_and_password_reset_preserves_factor(self):
        _, _, codes = self.enroll()
        self.assertEqual(self.manage('disable', codes[0], 'wrong-password').status_code, 401)
        replacement = self.manage('recovery-codes', codes[0])
        self.assertEqual(replacement.status_code, 200, replacement.text)
        new_codes = replacement.json()['recovery_codes']
        with patch.object(cli, 'getpass', side_effect=['new-fixture-password'] * 2), redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(['admin', 'reset-password']), 0)
        self.assertEqual(self.client.get('/api/auth/2fa').status_code, 401)
        self.credentials['password'] = self.password = 'new-fixture-password'
        self.assertEqual(self.client.post('/api/auth/login', json=self.credentials).json(), {'two_factor_required': True})
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': codes[1]}).status_code, 401)
        self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': new_codes[0]}).status_code, 200)
        self.assertEqual(self.manage('disable', new_codes[1]).status_code, 200)
        self.client.post('/api/auth/logout')
        self.assertNotIn('two_factor_required', self.client.post('/api/auth/login', json=self.credentials).json())

    def test_pending_expiration_and_persistent_account_rate_limit(self):
        setup = self.manage('setup').json()
        secret = base64.b32decode(setup['secret'])
        code = factor.totp(secret).generate(time.time()).decode()
        with closing(connect()) as db, db:
            db.execute('UPDATE user_2fa SET pending_expires=0')
        self.assertEqual(self.manage('enable', code).status_code, 409)
        self.assertFalse(self.client.get('/api/auth/2fa').json()['enabled'])
        self.assertEqual(self.manage('cancel').status_code, 200)
        self.enroll()
        self.client.post('/api/auth/logout')
        for _ in range(12):
            self.assertEqual(self.client.post('/api/auth/login', json={**self.credentials, 'code': 'invalid'}).status_code, 401)
        # A fresh HTTP client and different source IP must still share the account limit.
        other = TestClient(main.api, client=('192.0.2.2', 12345))
        try:
            response = other.post('/api/auth/login', json={**self.credentials, 'code': 'invalid'})
            self.assertEqual(response.status_code, 429)
        finally:
            other.close()

    def test_cli_sign_in_and_local_lost_authenticator_recovery(self):
        _, _, codes = self.enroll()
        self.client.post('/api/auth/logout')
        with patch.object(cli.httpx, 'Client', return_value=nullcontext(self.client)), patch.object(cli.sys, 'stdin', io.StringIO(self.password + '\n' + codes[0] + '\n')), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(['--username', 'admin', '--password-stdin', '--code-stdin', 'workflow', 'list']), 0)
        self.assertFalse(self.client.get('/api/auth/session').json()['authenticated'])
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(['admin', 'reset-2fa']), 1)
            self.assertEqual(cli.main(['admin', 'reset-2fa', '--yes']), 0)
        self.assertNotIn('two_factor_required', self.client.post('/api/auth/login', json=self.credentials).json())

    def test_concurrent_recovery_code_is_consumed_once(self):
        _, _, codes = self.enroll()
        def login():
            client = TestClient(main.api)
            try:
                return client.post('/api/auth/login', json={**self.credentials, 'code': codes[0]}).status_code
            finally:
                client.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(lambda _: login(), range(2))), [200, 401])
