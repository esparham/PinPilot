"""Version shared by the API and plugin compatibility checks."""

import re
import subprocess
from pathlib import Path


def _git_output(checkout: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args],
        cwd=checkout,
        stderr=subprocess.DEVNULL,
        encoding="utf-8",
        errors="replace",
        timeout=2,
    )


def _release_version(checkout: Path, *args: str) -> str | None:
    tags = _git_output(checkout, "tag", "--sort=-version:refname", *args)
    for tag in tags.splitlines():
        if re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
            return tag[1:]
    return None


def _app_version() -> str:
    version_file = Path(__file__).with_name("VERSION")
    if version_file.is_file():
        return version_file.read_text(encoding="utf-8").strip()

    fallback = "0.2.0"
    checkout = version_file.resolve().parents[1]
    if (checkout / ".git").exists():
        try:
            release = _release_version(checkout, "--points-at", "HEAD")
            if release:
                return release

            base = _release_version(checkout) or fallback
            commit = _git_output(checkout, "rev-parse", "--short=7", "HEAD").strip()
            return f"{base}+git.{commit}"
        except (OSError, subprocess.SubprocessError):
            return fallback

    return fallback


APP_VERSION = _app_version()
