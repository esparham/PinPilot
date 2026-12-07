"""Protocol v2 worker. Standard output belongs to the wire protocol."""

import importlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

from backend.plugins.sdk import Context, script_output


def main():
    root = Path(sys.argv[1])
    draft = os.environ.get("PINPILOT_PLUGIN_DRAFT") == "1"
    wire = os.fdopen(os.dup(sys.stdout.fileno()), "w", encoding="utf-8")
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
    write_lock = threading.Lock()

    def send(**message):
        frame = json.dumps({"protocol": 2, **message}, allow_nan=False)
        if len(frame.encode()) > 2_000_000:
            raise ValueError("Plugin message exceeds 2 MB")
        with write_lock:
            wire.write(frame + "\n")
            wire.flush()

    sys.path.insert(0, str(root))
    startup_error = None
    runtime_kinds = {}
    try:
        if len(sys.argv) > 2:
            from backend.plugins.bundled import BundledEntrypoint

            module = BundledEntrypoint(importlib.import_module(sys.argv[2]))
        else:
            descriptor = json.loads((root / "plugin.json").read_text())
            runtime_kinds = {device["kind"]: device["runtime_kind"] for device in descriptor["devices"]
                             if "runtime_kind" in device}
            spec = importlib.util.spec_from_file_location("pinpilot_plugin", root / descriptor["entry"])
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
        if not callable(getattr(module, "open_device", None)):
            raise ValueError("Plugin must export open_device")
    except Exception as exc:
        if draft:
            traceback.print_exc()
        startup_error = f"{type(exc).__name__}: {exc}"
    instances = {}
    local = threading.local()

    def notify(**message):
        buffered = getattr(local, "notifications", None)
        if buffered is None:
            send(**message)
        else:
            buffered.append(message)


    def invoke(method, args):
        if startup_error:
            raise ValueError(startup_error)
        if method == "ping":
            return True
        if args.get("kind") in runtime_kinds:
            args = {**args, "kind": runtime_kinds[args["kind"]]}
        if method in {"resolve", "preview"}:
            fn = getattr(module, method, None)
            if fn is None and method == "preview":
                raise ValueError("This plugin does not provide a preview")
            return fn(**args) if fn else {}
        ident = args["id"]
        if method == "open":
            if args["mock"]:
                try:
                    from gpiozero import Device
                    from gpiozero.pins.mock import MockFactory, MockPWMPin
                    if not isinstance(Device.pin_factory, MockFactory):
                        Device.pin_factory = MockFactory(pin_class=MockPWMPin)
                except ImportError:
                    pass
            context = Context(ident, args["pins"], args["resources"], args["mock"],
                              lambda values: notify(instance=ident, state=values),
                              lambda name, payload: notify(instance=ident, event=name, payload=payload),
                              lambda status: notify(instance=ident, status=status),
                              lambda values: notify(instance=ident, reading=values))
            instances[ident] = module.open_device(args["kind"], args["options"], context)
        elif method == "close":
            close = getattr(instances.pop(ident, None), "close", None)
            if close:
                close()
        elif method == "action":
            local.notifications = []
            try:
                value = instances[ident].invoke(args["name"], args["parameters"])
                return {"value": value, "notifications": local.notifications}
            except Exception as exc:
                # A completed reading can precede an action error (for example an HTTP error response).
                readings = [item for item in local.notifications if "reading" in item]
                if not readings:
                    raise
                if draft:
                    traceback.print_exc()
                return {"error": str(exc)[:4096], "notifications": readings}
            finally:
                del local.notifications
        elif method == "poll":
            poll = getattr(instances[ident], "poll", None)
            return poll() if poll else None
        else:
            raise ValueError(f"Unknown worker method {method}")

    def respond(request):
        diagnostics = []
        token = script_output.set(diagnostics if request.get("method") == "action" else None)
        try:
            if request["protocol"] != 2:
                raise ValueError("Unsupported worker protocol")
            result = invoke(request["method"], request["args"])
            send(id=request["id"], result=result, diagnostics=diagnostics)
        except Exception as exc:
            if draft:
                traceback.print_exc()
            send(id=request["id"], error=str(exc)[:4096], diagnostics=diagnostics)
        finally:
            script_output.reset(token)

    # The host serializes calls per instance. Separate instances can do I/O concurrently.
    with ThreadPoolExecutor(max_workers=8) as executor:
        for line in sys.stdin:
            executor.submit(respond, json.loads(line))


if __name__ == "__main__":
    main()
