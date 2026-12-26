"""Copy bundled packages and their compiled panel assets into the release."""

import json
from pathlib import Path
import shutil
import sys


def build_recovery(plugins, public):
    recovery = plugins / "bundled-recovery"
    if recovery.exists():
        shutil.rmtree(recovery)
    for group in ("data_sources", "hardware", "hardware_interfaces"):
        for manifest in (plugins / group).glob("*/plugin.json"):
            metadata = json.loads(manifest.read_text())
            ident = metadata["plugin_id"]
            target = recovery / group / manifest.parent.name
            shutil.copytree(manifest.parent, target, ignore=shutil.ignore_patterns("__pycache__", ".venv"))
            assets = public / "plugin-ui" / "v1" / "panels" / ident
            if assets.is_dir():
                shutil.copytree(assets, target / "web", dirs_exist_ok=True)
            prefix = f"/plugin-ui/v1/panels/{ident}/"
            for device in metadata["devices"]:
                for asset in device.get("panels", {}).values():
                    page = target / "web" / asset
                    html = page.read_text()
                    page.write_text(html.replace(prefix, f"/api/plugin-assets/{ident}/"))


if __name__ == "__main__":
    build_recovery(*(Path(arg) for arg in sys.argv[1:]))
