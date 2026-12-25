"""Version shared by the API and plugin compatibility checks."""

from pathlib import Path

version_file = Path(__file__).with_name("VERSION")
APP_VERSION = version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else "0.2.0"
