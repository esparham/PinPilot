"""Host-opted trusted Node.js runs with isolated process I/O."""

import os
import shutil
from pathlib import Path

from backend.plugins.data_sources.script_source.process_runner import run_process

RUNNER = Path(__file__).with_name("run.mjs").resolve()


def node_executable():
    if os.getenv("PINPILOT_ENABLE_NODE_SCRIPTS") != "1":
        raise ValueError("Node.js scripts are disabled. Set PINPILOT_ENABLE_NODE_SCRIPTS=1 on the PinPilot host.")
    executable = shutil.which("node")
    if executable is None:
        raise ValueError("Node.js was not found on the PinPilot host's PATH.")
    return executable


def run_node(source: str, payload: str, files: dict[str, str]) -> str:
    return run_process(
        [node_executable(), "--max-old-space-size=64", str(RUNNER)],
        source + "\nexport { run as __pinpilotRun };\n", "mjs", payload, files,
        label="Node.js", configured_dir=os.getenv("PINPILOT_NODE_SCRIPT_DIR"), default_dir="script-node",
    )
