from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from backend.install_requirements import requirement_files


class RequirementsDiscoveryTests(unittest.TestCase):
    def test_new_bundled_plugin_requirements_are_discovered(self):
        with TemporaryDirectory() as directory:
            backend = Path(directory)
            core = backend / "requirements.txt"
            core.touch()
            plugin = backend / "plugins/data_sources/new_plugin"
            plugin.mkdir(parents=True)
            requirements = plugin / "requirements.txt"
            requirements.write_text("example-dependency>=1\n")
            self.assertEqual(requirement_files(backend), [core])

            (plugin / "plugin.json").write_text("{}")
            self.assertEqual(requirement_files(backend), [core, requirements])
