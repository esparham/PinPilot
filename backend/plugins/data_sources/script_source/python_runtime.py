"""Host-opted Python execution using the service's Python environment."""

import os
import sys
from pathlib import Path

from backend.plugins.data_sources.script_source.process_runner import run_process

RUNNER = Path(__file__).with_name("run_python.py").resolve()


def check_python_enabled():
    if os.getenv("PINPILOT_ENABLE_PYTHON_SCRIPTS") != "1":
        raise ValueError("Python scripts are disabled. Set PINPILOT_ENABLE_PYTHON_SCRIPTS=1 on the PinPilot host.")


def run_python(source: str, payload: str, files: dict[str, str]) -> str:
    check_python_enabled()
    command = [sys.executable, "-I", "-u", str(RUNNER)]
    if files:
        command.append("--helpers")
    return run_process(
        command, source, "py", payload, files,
        label="Python", configured_dir=os.getenv("PINPILOT_PYTHON_SCRIPT_DIR"), default_dir="script-python",
    )
