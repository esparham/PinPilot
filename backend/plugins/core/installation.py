"""Package extraction, dependency setup, and atomic activation."""

from __future__ import annotations

import io
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import zipfile
from backend.plugins.core.state import KINDS, PACKAGES
from backend.plugins.core.contracts import _path
from backend.plugins.core.package import Package


def register(package):
    previous = PACKAGES.get(package.id)
    if previous:
        for kind in previous.devices:
            KINDS.pop(kind, None)
        previous.close()
    PACKAGES[package.id] = package
    KINDS.update(dict.fromkeys(package.devices, package))


def extract_archive(root, archive):
    if len(archive) > 10_000_000:
        raise ValueError("Package exceeds 10 MB")
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        entries = bundle.infolist()
        if len(entries) > 512 or sum(entry.file_size for entry in entries) > 25_000_000:
            raise ValueError("Expanded package exceeds its limits")
        for entry in entries:
            target = _path(root, entry.filename)
            if ".venv" in PurePosixPath(entry.filename).parts:
                raise ValueError("Packages cannot include a virtual environment")
            if not entry.is_dir():
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as file:
                    file.write(bundle.read(entry))


def stage(root, archive, *, builtin=False):
    extract_archive(root, archive)
    return Package(root, builtin=builtin)


def prepare(package):
    package.require_compatible()
    subprocess.run([sys.executable, "-m", "venv", str(package.root / ".venv")], check=True, timeout=120)
    requirements = package.root / "requirements.txt"
    if requirements.exists():
        result = subprocess.run([str(package.root / ".venv/bin/python"), "-m", "pip", "install", "-r", str(requirements)],
                                cwd=package.root, capture_output=True, text=True, timeout=300)
        if result.returncode:
            raise ValueError(result.stderr[-3000:] or "Dependency installation failed")
    try:
        package.call("ping")
    finally:
        package.close()


def install(root, archive, check, activate=None, *, builtin=False):
    root.mkdir(parents=True, exist_ok=True)
    location = Path(tempfile.mkdtemp(prefix="package-", dir=root))
    try:
        package = stage(location, archive, builtin=builtin)
        check(package)
        prepare(package)
        pointer = root / f"{package.id}.active"
        temporary = location / ".activation"
        temporary.write_text(location.name)
        if activate:
            activate(package, lambda: temporary.replace(pointer))
        else:
            temporary.replace(pointer)
        return package
    except Exception:
        if "package" in locals():
            package.close()
        shutil.rmtree(location)
        raise
