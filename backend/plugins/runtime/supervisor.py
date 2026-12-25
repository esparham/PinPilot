"""Supervised plugin subprocess and wire protocol client."""

from __future__ import annotations

from contextvars import copy_context
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from uuid import uuid4
from backend.runtime.errors import error_message
from backend.plugins.sdk import script_output
from backend.plugins.core.state import LIMIT, PROJECT


class Worker:
    def __init__(self, root, *, gpio=False, draft=False):
        interpreter = root / ".venv" / "bin" / "python"
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "PINPILOT_PLUGIN_WORKER": "1"}
        if draft:
            env.update(
                PINPILOT_PLUGIN_DRAFT="1", PINPILOT_GPIO_MODE="mock",
                GPIOZERO_PIN_FACTORY="mock", GPIOZERO_MOCK_PIN_CLASS="mockpwmpin",
            )
        self.gpio_dir = None
        if gpio and sys.platform == "linux":
            # lgpio creates a named pipe on import. Each process needs its own writable location.
            self.gpio_dir = tempfile.TemporaryDirectory(prefix="pinpilot-gpio-")
            env["LG_WD"] = self.gpio_dir.name
        self.process = subprocess.Popen(
            [str(interpreter) if interpreter.exists() else sys.executable, "-m", "backend.plugins.runtime.worker", str(root)],
            cwd=PROJECT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE if draft else None, env=env,
        )
        self.writer = ThreadPoolExecutor(max_workers=1, thread_name_prefix="plugin-write")
        self.pending = {}
        self.request_contexts = {}
        self.interface_calls = {}
        self.interface_executor = ThreadPoolExecutor(max_workers=8, thread_name_prefix="interface-call")
        self.listeners = {}
        self.lock = threading.Lock()
        self.closed = False
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        try:
            while line := self.process.stdout.readline(LIMIT + 1):
                if len(line) > LIMIT:
                    break
                message = json.loads(line)
                if message["protocol"] != 2:
                    break
                with self.lock:
                    response = self.pending.get(message.get("id"))
                    listener = self.listeners.get(message.get("instance"))
                    context = self.request_contexts.get(message.get("request_id"))
                if "interface_request" in message:
                    context = context.copy() if context is not None else copy_context()
                    self.interface_executor.submit(context.run, self.respond_interface, message)
                elif response:
                    response.put_nowait(message)
                elif listener:
                    listener(message)
        except (ValueError, OSError, KeyError, queue.Full):
            pass
        finally:
            self.close()

    def respond_interface(self, message):
        with self.lock:
            call = self.interface_calls.get(message["instance"])
        reply = {"interface_reply": message["interface_request"]}
        try:
            if call is None:
                raise ValueError("This device has no hardware interface connection")
            reply["result"] = call(message["capability"], message["values"])
            frame = json.dumps(reply, allow_nan=False).encode()
            if len(frame) >= LIMIT:
                raise ValueError("Hardware interface response exceeds 2 MB")
        except Exception as exc:
            reply.pop("result", None)
            reply["error"] = error_message(exc)[:4096]
            frame = json.dumps(reply).encode()
        with self.lock:
            if not self.closed:
                self.writer.submit(self.write, frame)

    def write(self, frame):
        self.process.stdin.write(frame + b"\n")
        self.process.stdin.flush()

    def call(self, method, *, response_timeout=15, **args):
        ident = uuid4().hex
        response = queue.Queue(maxsize=1)
        frame = json.dumps({"protocol": 2, "id": ident, "method": method, "args": args}, allow_nan=False).encode()
        if len(frame) >= LIMIT:
            raise ValueError("Plugin request exceeds 2 MB")
        try:
            with self.lock:
                if self.closed:
                    raise RuntimeError("Plugin worker stopped")
                self.pending[ident] = response
                self.request_contexts[ident] = copy_context()
                write = self.writer.submit(self.write, frame)
            write.result(timeout=15)
            message = response.get(timeout=response_timeout)
            if (diagnostics := script_output.get()) is not None:
                diagnostics.extend(str(item)[:5000] for item in message.get("diagnostics", [])[:1])
            if "error" in message:
                raise ValueError(message["error"])
            return message.get("result")
        except (queue.Empty, OSError, FutureTimeout) as exc:
            self.close()
            raise RuntimeError(f"Plugin worker interrupted {method}") from exc
        finally:
            with self.lock:
                self.pending.pop(ident, None)
                self.request_contexts.pop(ident, None)

    def close(self):
        with self.lock:
            if self.closed:
                return
            self.closed = True
            if self.process.poll() is None:
                self.process.kill()
            if self.gpio_dir:
                self.process.wait()
                self.gpio_dir.cleanup()
            self.writer.shutdown(wait=False, cancel_futures=True)
            self.interface_executor.shutdown(wait=False, cancel_futures=True)
            self.interface_calls.clear()
            listeners = list(self.listeners.values())
            self.listeners.clear()
            for response in self.pending.values():
                if response.empty():
                    response.put_nowait({"error": "Plugin worker stopped"})
        for listener in listeners:
            listener({"worker_stopped": True})
        self.process.wait()
        self.process.stdin.close()
        if threading.current_thread() is not self.reader:
            self.reader.join(timeout=1)
        self.process.stdout.close()
