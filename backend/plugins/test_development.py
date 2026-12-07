import json
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from backend.board import board_info
from backend.plugins import development, v2


class DevelopmentTests(unittest.TestCase):
    def files(self):
        manifest = {
            "protocol": 2, "plugin_id": "draft-example", "name": "Draft", "version": "1.0.0",
            "entry": "plugin.py", "author": "PinPilot author", "author_url": "https://github.com/pinpilot",
            "repository_url": "https://github.com/pinpilot/example",
            "devices": [{
                "kind": "draft_example", "name": "Draft", "category": "source",
                "outputs": [{"name": "value", "type": "text"}],
                "actions": [{
                    "name": "read", "label": "Read",
                    "parameters": [{"name": "key", "type": "secret"}],
                    "result": [{"name": "value", "type": "text"}],
                }],
            }],
        }
        return {
            "plugin.json": json.dumps(manifest),
            "plugin.py": (
                "from helper import message\n"
                "def open_device(kind, options, context):\n"
                "    return Source(context)\n"
                "class Source:\n"
                "    def __init__(self, context):\n"
                "        self.context = context\n"
                "    def invoke(self, name, parameters):\n"
                "        print('Reading ' + parameters['key'])\n"
                "        value = {'value': message()}\n"
                "        self.context.publish(value)\n"
                "        return value\n"
            ),
            "helper.py": "def message():\n    return 'From helper'\n",
        }

    def test_validate_and_export_without_importing(self):
        files = self.files()
        files["plugin.py"] += "\nraise RuntimeError('Import must not run')\n"
        with ZipFile(BytesIO(development.validate(files, export=True))) as bundle:
            self.assertEqual(set(bundle.namelist()), set(files))
            metadata = json.loads(bundle.read("plugin.json"))
            self.assertEqual(metadata["author_url"], "https://github.com/pinpilot")
        files["bad.py"] = "def broken("
        with self.assertRaises(SyntaxError) as error:
            development.validate(files)
        self.assertEqual(development.issue(error.exception)["file"], "bad.py")

    def test_mock_action_captures_output_and_redacts_logs(self):
        files = self.files()
        draft = development.DraftTest(files=files, kind="draft_example", operation="action",
                                      action="read", parameters={"key": "fixture-value"})
        result = development.run_test(draft, board_info())
        self.assertIsNone(result["error"])
        self.assertEqual(result["result"], {"value": "From helper"})
        self.assertEqual(result["state"], result["result"])
        self.assertIn("Reading [redacted]", result["logs"])
        self.assertNotIn("fixture-value", str(result))
        draft.files["helper.py"] = "def message():\n    raise ValueError('Example failure')\n"
        failed = development.run_test(draft, board_info())
        self.assertEqual(failed["error"], "Example failure")
        self.assertIn('File "helper.py", line 2', failed["logs"])

    def test_copy_keeps_runtime_kind_and_preserves_binary_assets(self):
        files = self.files()
        files["plugin.py"] = files["plugin.py"].replace(
            "    return Source(context)", '    assert kind == "draft_example"\n    return Source(context)'
        ) + '\n\ndef resolve(kind, options):\n    assert kind == "draft_example"\n    return {}\n'
        with TemporaryDirectory() as directory:
            root = Path(directory)
            package = v2.stage(root, development.validate(files, export=True))
            (root / ".venv").mkdir()
            (root / "__pycache__").mkdir()
            (root / "logo.png").write_bytes(b"\x89PNG\x00")
            copy = development.copy_package(package)
            copied = development.DraftFiles.model_validate(copy).files
            metadata = json.loads(copied["plugin.json"])
            self.assertNotEqual(metadata["plugin_id"], package.id)
            new_kind = metadata["devices"][0]["kind"]
            self.assertNotEqual(new_kind, "draft_example")
            self.assertEqual(copy["originalPluginId"], package.id)
            self.assertEqual(package.metadata, json.loads(files["plugin.json"]))
            self.assertEqual(set(copied), {*files, "logo.png"})
            with ZipFile(BytesIO(development.validate(copied, export=True))) as bundle:
                self.assertEqual(bundle.read("logo.png"), b"\x89PNG\x00")

        draft = development.DraftTest(files=copied, kind=new_kind, operation="action",
                                      action="read", parameters={"key": "fixture-value"})
        result = development.run_test(draft, board_info())
        self.assertIsNone(result["error"])
        self.assertEqual(result["result"], {"value": "From helper"})

    def test_copy_rejects_symlinked_source_files(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            package = v2.stage(root, development.validate(self.files(), export=True))
            (root / "linked.py").symlink_to(root / "helper.py")
            with self.assertRaises(OSError):
                development.copy_package(package)
