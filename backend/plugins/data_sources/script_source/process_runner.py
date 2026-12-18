"""Process I/O and time limits for trusted script runtimes."""

import os
import select
import signal
import subprocess
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.runtime.javascript import JS_MAX_RESULT_CHARS
from backend.plugins.sdk import script_output

TIMEOUT = 5
MAX_DIAGNOSTIC_BYTES = 4096


def drain_output(stream, stopped, buffer):
    fd = stream.fileno()
    deadline = None
    while deadline is None or time.monotonic() < deadline:
        if stopped.is_set() and deadline is None:
            deadline = time.monotonic() + 0.1
        if not select.select([fd], [], [], 0.1)[0]:
            if deadline is not None:
                break
            continue
        chunk = os.read(fd, 4096)
        if not chunk:
            break
        buffer.extend(chunk[:max(0, MAX_DIAGNOSTIC_BYTES + 1 - len(buffer))])


def run_process(command, source, extension, payload, files, *, label, configured_dir, default_dir):
    if configured_dir:
        root = Path(configured_dir).expanduser().resolve()
    else:
        from backend.storage.db import get_db_path

        root = get_db_path().resolve().parent / default_dir
    root.mkdir(mode=0o700, parents=True, exist_ok=True)

    with TemporaryDirectory(prefix=".run-", dir=root) as directory:
        work = Path(directory)
        script = work / f"script.{extension}"
        script.write_text(source, encoding="utf-8")
        for name, code in files.items():
            (work / name).write_text(code, encoding="utf-8")
        result = work / "result.json"
        error = work / "error.txt"
        diagnostics = script_output.get()
        with subprocess.Popen(
            [*command, str(script), str(result), str(error), str(JS_MAX_RESULT_CHARS)],
            cwd=root, env={"PATH": os.getenv("PATH", os.defpath), "HOME": str(root)},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE if diagnostics is not None else subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        ) as process:
            reader = None
            if process.stdout:
                stream, process.stdout = process.stdout, None
                stopped = threading.Event()
                buffer = bytearray()
                reader = threading.Thread(target=drain_output, args=(stream, stopped, buffer))
                reader.start()
            try:
                process.communicate(input=payload.encode("utf-8"), timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                raise ValueError(f"{label} script did not finish within {TIMEOUT} seconds.") from None
            finally:
                if reader:
                    stopped.set()
                    reader.join()
                    stream.close()
                    if buffer:
                        text = buffer[:MAX_DIAGNOSTIC_BYTES].decode("utf-8", errors="replace")
                        diagnostics.append(text + ("\n…" if len(buffer) > MAX_DIAGNOSTIC_BYTES else ""))
            if process.returncode:
                detail = ""
                if error.is_file():
                    with error.open(encoding="utf-8") as file:
                        detail = file.read(1000)
                raise ValueError(detail or f"{label} script exited with status {process.returncode}.")
        if not result.is_file():
            raise ValueError("run(input) did not return a JSON object.")
        with result.open(encoding="utf-8") as file:
            return file.read(JS_MAX_RESULT_CHARS + 1)
