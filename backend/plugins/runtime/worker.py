"""Protocol v2 worker. Standard output belongs to the wire protocol."""

import importlib.util
import json
import os
import queue
from pathlib import Path
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from backend.runtime.errors import error_message
from backend.plugins.sdk import Context, draft_action, script_output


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
        descriptor = json.loads((root / "plugin.json").read_text())
        runtime_kinds = {device["kind"]: device["runtime_kind"] for device in descriptor["devices"]
                         if "runtime_kind" in device}
        spec = importlib.util.spec_from_file_location(
            "pinpilot_plugin", root / descriptor["entry"], submodule_search_locations=[str(root)],
        )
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


    pending = {}
    pending_lock = threading.Lock()

    def access(instance, capability, values):
        ident = uuid4().hex
        response = queue.Queue(maxsize=1)
        with pending_lock:
            pending[ident] = response
        try:
            send(instance=instance, interface_request=ident, request_id=getattr(local, "request_id", None),
                 capability=capability, values=values)
            try:
                reply = response.get(timeout=10)
            except queue.Empty:
                raise RuntimeError("Hardware interface request timed out") from None
            if "error" in reply:
                raise ValueError(reply["error"])
            return reply["result"]
        finally:
            with pending_lock:
                pending.pop(ident, None)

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
                              lambda values: notify(instance=ident, reading=values),
                              tuple(args.get("terminals", ())),
                              (lambda capability, values: access(ident, capability, values)) if args.get("terminals") else None,
                              args.get("terminal_capabilities", {}))
            instance = module.open_device(args["kind"], args["options"], context)
            error = None
            if callable(getattr(instance, "invoke", None)) and not callable(getattr(instance, "run", None)):
                error = "Rename the plugin's invoke hook to run(operation, inputs)"
            elif args.get("pin_state") and not callable(getattr(instance, "read_pin_states", None)):
                error = "hardware_interface.pin_state requires read_pin_states()"
            if error:
                close = getattr(instance, "close", None)
                if close:
                    close()
                raise ValueError(error)
            instances[ident] = instance
        elif method == "pin_states":
            from backend.plugins.runtime.gpiozero_factory import pin_states
            return pin_states(args["pins"])
        elif method == "interface_pin_states":
            read = getattr(instances[ident], "read_pin_states", None)
            return read() if callable(read) else None
        elif method == "exchange":
            local.notifications = []
            try:
                options = {"extension_revision": args["extension_revision"]} if "extension_revision" in args else {}
                value = instances[ident].exchange(args["capability"], args["values"], **options)
                return {"value": value, "notifications": local.notifications}
            except Exception as exc:
                return {"error": error_message(exc)[:4096],
                        "notifications": [item for item in local.notifications if "status" in item]}
            finally:
                del local.notifications
        elif method == "close":
            close = getattr(instances.pop(ident, None), "close", None)
            if close:
                close()
        elif method == "run":
            local.notifications = []
            try:
                value = instances[ident].run(args["name"], args["parameters"])
                return {"value": value, "notifications": local.notifications}
            except Exception as exc:
                # A completed reading can precede an action error (for example an HTTP error response).
                readings = [item for item in local.notifications if "reading" in item]
                if not readings:
                    raise
                if draft:
                    traceback.print_exc()
                return {"error": error_message(exc)[:4096], "notifications": readings}
            finally:
                del local.notifications
        else:
            raise ValueError(f"Unknown worker method {method}")

    def respond(request):
        local.request_id = request["id"]
        diagnostics = []
        token = script_output.set(diagnostics if request.get("method") == "run" else None)
        draft_token = draft_action.set(draft or request.get("args", {}).get("draft", False))
        try:
            if request["protocol"] != 2:
                raise ValueError("Unsupported worker protocol")
            result = invoke(request["method"], request["args"])
            send(id=request["id"], result=result, diagnostics=diagnostics)
        except Exception as exc:
            if draft:
                traceback.print_exc()
            send(id=request["id"], error=error_message(exc)[:4096], diagnostics=diagnostics)
        finally:
            draft_action.reset(draft_token)
            script_output.reset(token)

    # The host serializes calls per instance. Separate instances can do I/O concurrently.
    with ThreadPoolExecutor(max_workers=8) as executor:
        for line in sys.stdin:
            request = json.loads(line)
            if "interface_reply" in request:
                with pending_lock:
                    response = pending.get(request["interface_reply"])
                    if response:
                        response.put_nowait(request)
            else:
                executor.submit(respond, request)


if __name__ == "__main__":
    main()
