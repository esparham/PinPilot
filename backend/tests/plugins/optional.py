"""Load installed official plugin code for driver-level mock tests."""
import importlib.util
import sys
import unittest
from unittest.mock import patch

from backend.plugins.v2 import KINDS


def requires(*kinds):
    missing = set(kinds) - KINDS.keys()
    return unittest.skipIf(bool(missing), f"Requires official plugins: {sorted(missing)}")


def driver(kind):
    if kind not in KINDS:
        raise unittest.SkipTest(f"Requires official {kind} plugin")
    package = KINDS[kind]
    spec = importlib.util.spec_from_file_location(kind, package.root / package.metadata["entry"])
    module = importlib.util.module_from_spec(spec)
    with patch.object(sys, "path", [str(package.root), *sys.path]):
        spec.loader.exec_module(module)
    return module
