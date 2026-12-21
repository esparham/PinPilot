"""Package-owned UI translations use the same locale maps as setup help."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from backend.plugins.core.contracts import _control_specs, _pin_ui, _status_spec
from backend.plugins.core.package import Package


class PluginTextTests(unittest.TestCase):
    def test_locale_files_resolve_ui_keys_without_changing_identifiers(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = {"protocol": 2, "plugin_id": "translated", "entry": "plugin.py",
                        "name": "Translated", "version": "1.0.0", "devices": [{
                            "kind": "translated", "name": "Translated", "category": "hardware",
                            "pin_roles": ["digital"], "terminals": [{"id": "OUT", "label": "on", "capability": "digital_read"}],
                            "outputs": [{"name": "on", "type": "boolean", "label": "on"}],
                            "options": [{"name": "on", "type": "json", "label": "on", "help": "on",
                                         "default": {"label": "on", "en": "user data"}}],
                            "actions": [{"name": "on", "label": "on", "parameters": [{
                                "name": "on", "type": "text", "label": "on", "default": "on",
                                "options": [{"value": "on", "label": "on"}],
                            }], "result": [{"name": "on", "label": "on", "type": "boolean"}]}],
                            "status": {"outputs": ["on"], "message": "on"},
                            "controls": [{"action": "on", "label": "on", "off_label": "on"}],
                            "pin_ui": {"labels": ["on"], "hint": "on", "warnings": {"2": "on"}},
                        }]}
            (root / "plugin.py").write_text("")
            (root / "plugin.json").write_text(json.dumps(manifest))
            (root / "locales").mkdir()
            (root / "locales/en.json").write_text('{"on": "On {0}"}')
            (root / "locales/de.json").write_text('{"on": "An {0}"}')
            package = Package(root)
            definition = package.contract("translated").public_dict()
            text = {"en": "On {0}", "de": "An {0}"}
            self.assertEqual(definition["status"], {"outputs": ["on"], "message": text})
            self.assertEqual(definition["controls"], [{"action": "on", "label": text, "off_label": text}])
            self.assertEqual(definition["pin_ui"], {"labels": [text], "hint": text, "warnings": {"2": text}})
            self.assertEqual(definition["terminals"][0]["label"], text)
            self.assertEqual(definition["outputs"][0]["label"], text)
            self.assertEqual(definition["actions"][0]["label"], text)
            parameter = definition["actions"][0]["parameters"][0]
            self.assertEqual(parameter["options"], [{"value": "on", "label": text}])
            self.assertEqual(parameter["default"], "on")
            self.assertEqual(definition["options_schema"][0]["default"], {"label": "on", "en": "user data"})
            self.assertEqual(definition["translations"], {"en": {"on": "On {0}"}, "de": {"on": "An {0}"}})
            self.assertEqual(next(event for event in definition["events"] if event["name"] == "completed_on")["label"], "On {0} completed")
            self.assertEqual(package.metadata, manifest)
            self.assertEqual(package.devices["translated"], manifest["devices"][0])
            for invalid in ({}, {"on": ""}, {"on": 1}, []):
                (root / "locales/en.json").write_text(json.dumps(invalid))
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    Package(root)

    def test_bundled_hardware_packages_have_matching_locales(self):
        root = Path(__file__).resolve().parents[2] / "plugins"
        for group in ("hardware", "hardware_interfaces"):
            for manifest in sorted((root / group).glob("*/plugin.json")):
                with self.subTest(package=manifest.parent.name):
                    package = Package(manifest.parent, builtin=True)
                    self.assertEqual(package.translations["en"].keys(), package.translations["de"].keys())
                    for kind in package.devices:
                        self.assertEqual(set(package.contract(kind).name), {"en", "de"})

    def test_ui_text_accepts_locale_maps_and_rejects_missing_english(self):
        outputs = [{"name": "value", "type": "boolean"}]
        actions = [{"name": "read"}]
        for text in ("Literal text", {"en": "Ready", "de": "Bereit"},
                     {}, {"de": "Bereit"}, {"en": ""}, {"en": "Ready", "de": 1}):
            valid = isinstance(text, str) or text == {"en": "Ready", "de": "Bereit"}
            checks = (
                lambda: _status_spec({"output": "value", "message": text, "waiting": text,
                                      "error": text, "labels": {"true": text}}, outputs, "status"),
                lambda: _control_specs([{"action": "read", "label": text, "off_label": text}],
                                       actions, outputs, "controls"),
                lambda: _pin_ui({"labels": [text], "hint": text, "warnings": {"2": text}}, 1, "pins"),
            )
            for check in checks:
                with self.subTest(text=text, check=check):
                    if valid:
                        check()
                    else:
                        with self.assertRaises(ValueError):
                            check()
