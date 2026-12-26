"""Offline release verification and marketplace selection tests."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from backend.plugins import bundled, marketplace as market


class MarketplaceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.enterContext(patch.object(market, "PUBLIC_KEY", self.key.public_key()))
        self.enterContext(patch.object(market, "PACKAGES", {}))
        self.enterContext(patch.object(market, "_cache", None))
        self.enterContext(patch.object(market, "_expires", 0))
        self.download = self.enterContext(patch.object(market, "download", new_callable=AsyncMock))
        self.plugin = dict(plugin_id="sample", version="2.10.0", protocol=2, sdk=1,
                           name={"en": "Example"}, description={"en": "Test"}, category="hardware",
                           sha256=hashlib.sha256(b"zip").hexdigest())

    def signed(self, *plugins):
        payload = json.dumps(dict(schema=1, tag="catalog-12-1", plugins=plugins))
        return json.dumps(dict(payload=payload, signature=self.key.sign(payload.encode()).hex())).encode()

    async def test_pinned_release_and_cache(self):
        self.download.side_effect = [self.signed(self.plugin), b"zip", self.signed()]
        await market.catalog()
        entry, body = await market.package("sample", self.plugin["sha256"])
        self.assertEqual(body, b"zip")
        self.download.assert_awaited_with("download/catalog-12-1/sample.pinpilot.zip", 10_000_000)
        self.assertEqual(entry.status(), "available")
        self.assertEqual((await market.catalog(refresh=True)).plugins, [])

    async def test_host_version_requirement_blocks_incompatible_downloads(self):
        self.download.return_value = self.signed(dict(self.plugin, requires_pinpilot=">=2.10"))
        with patch("backend.plugins.core.compatibility.APP_VERSION", "2.9"):
            index = await market.catalog()
            self.assertEqual(index.plugins[0].status(), "incompatible")
            with self.assertRaisesRegex(ValueError, "Plugin requires PinPilot >=2.10"):
                await market.package("sample", self.plugin["sha256"])
            self.download.assert_awaited_once()
        with patch("backend.plugins.core.compatibility.APP_VERSION", "2.10"):
            self.assertEqual(index.plugins[0].status(), "available")

    async def test_tampering_and_duplicate_ids(self):
        signed = self.signed(self.plugin)
        for data in (signed.replace(b"sample", b"edited"), self.signed(self.plugin, self.plugin), b"{}"):
            with self.assertRaises(ValueError):
                market.verify(data)
        self.download.side_effect = [signed, b"changed"]
        with self.assertRaisesRegex(ValueError, "selection"):
            await market.package("sample", "stale")
        with self.assertRaisesRegex(ValueError, "checksum"):
            await market.package("sample", self.plugin["sha256"])

    def test_upgrades_rechecked_before_dependency_install(self):
        entry = market.Entry(**self.plugin)
        old = SimpleNamespace(builtin=False, metadata={"version": "2.9.9"})
        market.PACKAGES["sample"] = old
        self.assertEqual(entry.status(), "update")
        candidate = SimpleNamespace(id="other", metadata=self.plugin)
        with self.assertRaisesRegex(ValueError, "match"):
            entry.check(candidate)
        candidate.id = "sample"
        entry.check(candidate)
        old.metadata["version"] = "3.0.0"
        with self.assertRaisesRegex(ValueError, "installed"):
            entry.check(candidate)
        old.builtin = True
        self.assertEqual(entry.status(), "incompatible")
        market.PACKAGES.clear()
        entry.sdk = 2
        self.assertEqual(entry.status(), "incompatible")

    def test_bundled_update_requires_explicit_opt_in_and_matching_release(self):
        baseline = {"version": "2.9.9"}
        inventory = {"sample": (None, "/recovery/sample", baseline)}
        entry = market.Entry(**self.plugin)
        self.assertEqual(entry.status(inventory), "incompatible")
        entry.bundled_update = True
        self.assertEqual(entry.status(inventory), "incompatible")
        entry.requires_pinpilot = ">=2.0"
        with patch("backend.plugins.core.compatibility.APP_VERSION", "2.9"):
            self.assertEqual(entry.status({}), "incompatible")
            self.assertEqual(entry.status({"sample": (None, None, baseline)}), "incompatible")
            self.assertEqual(entry.status(inventory), "update")
            baseline["version"] = "2.10.0"
            self.assertEqual(entry.status(inventory), "installed")

    def test_recovery_replaces_the_active_bundled_update(self):
        with TemporaryDirectory() as root, patch.object(bundled, "state_directory", return_value=Path(root)):
            pointer = bundled.activation("sample")
            pointer.write_text("package-new")
            bundled.activate_recovery("sample")
            self.assertEqual(bundled.active_location("sample"), bundled.RECOVERY_ACTIVATION)
            self.assertIsNone(bundled.installed_update("sample", {"version": "2.9.9"}))
            self.assertEqual(list(Path(root).iterdir()), [pointer])
