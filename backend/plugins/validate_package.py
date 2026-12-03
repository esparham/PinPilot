"""Validate a PinPilot package archive from the command line."""

import argparse
from pathlib import Path
import sys
import tempfile

from backend.plugins.v2 import prepare, stage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--check-runtime", action="store_true", help="Install dependencies and import the trusted entry point")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="pinpilot-validate-") as directory:
            if args.package.stat().st_size > 10_000_000:
                parser.error("Package exceeds 10 MB")
            package = stage(Path(directory), args.package.read_bytes())
            if args.check_runtime:
                prepare(package)
            print(f"{package.id} {package.metadata['version']}: {', '.join(package.devices)}")
    except Exception as exc:
        print(f"Invalid package: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
