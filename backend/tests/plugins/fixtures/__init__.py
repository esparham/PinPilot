"""Register fixture packages for mock host tests."""
from contextlib import contextmanager
from pathlib import Path

from backend.plugins import refresh_plugins, v2

READINGS = Path(__file__).parent / "readings"


@contextmanager
def registered_package(root):
    package = v2.Package(root)
    if package.id in v2.PACKAGES:
        yield
        return
    v2.register(package)
    try:
        refresh_plugins()
        yield
    finally:
        package.close()
        v2.PACKAGES.pop(package.id)
        for kind in package.devices:
            v2.KINDS.pop(kind, None)
        refresh_plugins()
