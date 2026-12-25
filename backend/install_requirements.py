"""Install the backend and discover dependencies of bundled plugins."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys


def requirement_files(backend: Path) -> list[Path]:
    files = [backend / "requirements.txt"]
    for manifest in sorted((backend / "plugins").glob("*/*/plugin.json")):
        requirements = manifest.with_name("requirements.txt")
        if requirements.is_file():
            files.append(requirements)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--python", help="Target Python interpreter for pip")
    parser.add_argument("--fingerprint", action="store_true", help="Print a hash of the discovered requirements")
    args, pip_args = parser.parse_known_args()
    backend = Path(__file__).resolve().parent
    files = requirement_files(backend)

    if args.fingerprint:
        digest = hashlib.sha256()
        for path in files:
            digest.update(str(path.relative_to(backend)).encode() + b"\0")
            digest.update(path.read_bytes() + b"\0")
        print(digest.hexdigest())
        return 0

    command = [sys.executable, "-m", "pip"]
    if args.python:
        command.extend(["--python", args.python])
    command.extend(["install", *pip_args])
    for path in files:
        command.extend(["-r", str(path)])
    return subprocess.call(command)


if __name__ == "__main__":
    raise SystemExit(main())
