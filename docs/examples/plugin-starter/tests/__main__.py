"""Run behavior tests from the plugin source repository."""
from pathlib import Path
import unittest


def run(directory):
    if not directory.is_dir():
        raise SystemExit(f"No test suite in {directory}. Add a test_*.py file there.")
    suite = unittest.defaultTestLoader.discover(str(directory), top_level_dir=str(Path.cwd()))
    if not suite.countTestCases():
        raise SystemExit(f"No tests found in {directory}. Add a unittest test case in test_*.py.")
    return not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    raise SystemExit(run(Path("tests")))
