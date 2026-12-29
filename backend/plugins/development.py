"""Build and exercise an unpublished v2 package."""

from collections import deque
from base64 import b64decode, b64encode
from io import BytesIO
import json
import os
from pathlib import Path
import re
import stat
import tempfile
from threading import Thread
from uuid import uuid4
import zipfile

from pydantic import BaseModel, Field

from backend.devices.board import validate_pin_use
from backend.runtime.diagnostics import scrub
from backend.plugins import v2

DRAFT_LIMIT = 1_000_000
FILE_LIMIT = 128
IGNORED_DIRECTORIES = {".venv", "__pycache__"}


class DraftAsset(BaseModel):
    base64: str


class DraftFiles(BaseModel):
    files: dict[str, str | DraftAsset] = Field(min_length=1, max_length=FILE_LIMIT)


class DraftConfiguration(DraftFiles):
    kind: str = Field(max_length=80)
    options: dict = Field(default_factory=dict)


class DraftTest(DraftConfiguration):
    pins: list[int] = Field(default_factory=list, max_length=40)
    operation: str = Field(max_length=80)
    action: str = Field(default="", max_length=80)
    parameters: dict = Field(default_factory=dict)
    previous: dict | None = None
    capability: str = Field(default="", max_length=120)


def check_path(name):
    if len(name) > 160 or any(
        not re.fullmatch(r"[a-zA-Z0-9_.-]+", part) or part in {".", ".."} | IGNORED_DIRECTORIES
        for part in name.split("/")
    ):
        raise ValueError(f"Invalid file path: {name}")


def build(files):
    if not isinstance(files.get("plugin.json"), str):
        raise ValueError("Missing plugin.json")
    bundle = BytesIO()
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            check_path(name)
            if isinstance(content, DraftAsset):
                content = b64decode(content.base64, validate=True)
            if name.endswith(".py"):
                compile(content, name, "exec")
            archive.writestr(name, content)
    return bundle.getvalue()


def draft_files(root):
    files = {}
    size = 0

    def unavailable(error):
        raise error

    for folder, directories, names, descriptor in os.fwalk(root, onerror=unavailable, follow_symlinks=False):
        directories[:] = sorted(set(directories) - IGNORED_DIRECTORIES)
        if any(Path(folder, name).is_symlink() for name in directories):
            raise ValueError("Plugin copies require regular package files and directories")
        for filename in sorted(names):
            name = Path(folder, filename).relative_to(root).as_posix()
            check_path(name)
            if len(files) >= FILE_LIMIT:
                raise ValueError("Plugin draft exceeds 128 files")
            with open(filename, "rb", opener=lambda path, flags: os.open(
                path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=descriptor
            )) as handle:
                if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                    raise ValueError(f"Expected a regular package file: {name}")
                data = handle.read(DRAFT_LIMIT - size + 1)
            size += len(data)
            if size > DRAFT_LIMIT:
                raise ValueError("Plugin draft exceeds 1 MB")
            try:
                files[name] = data.decode("utf-8")
            except UnicodeDecodeError:
                files[name] = {"base64": b64encode(data).decode("ascii")}
            else:
                if "\x00" in files[name]:
                    files[name] = {"base64": b64encode(data).decode("ascii")}

    if "plugin.json" not in files:
        raise ValueError("Plugin package files are unavailable")
    return files


def imported_draft(root):
    draft = {"id": uuid4().hex, "files": draft_files(root)}
    if len(json.dumps(draft, ensure_ascii=False).encode()) > DRAFT_LIMIT:
        raise ValueError("Plugin draft exceeds 1 MB")
    return draft


def import_archive(archive):
    with tempfile.TemporaryDirectory(prefix="pinpilot-draft-") as directory:
        root = Path(directory)
        v2.extract_archive(root, archive)
        return imported_draft(root)


def rename_copied_pico_capabilities(metadata):
    renamed = {}
    prefix = metadata["plugin_id"] + "."
    limit = 120 - len(prefix)
    for extension in metadata.get("pico_extensions", ()):
        for capability in extension["capabilities"]:
            base = capability.rsplit(".", 1)[-1]
            name = prefix + base[:limit]
            index = 2
            while name in renamed.values():
                suffix = f"_{index}"
                name = prefix + base[:limit - len(suffix)] + suffix
                index += 1
            renamed[capability] = name
    if not renamed:
        return
    metadata["pico_extensions"] = [
        {**extension,
         "capabilities": {renamed[name]: pins for name, pins in extension["capabilities"].items()},
         "runtime_capabilities": {
             renamed[name]: extension.get("runtime_capabilities", {}).get(name, name)
             for name in extension["capabilities"]
         }}
        for extension in metadata["pico_extensions"]
    ]
    for device in metadata["devices"]:
        if "terminals" in device:
            device["terminals"] = [
                {**terminal, "capability": renamed.get(terminal["capability"], terminal["capability"]),
                 **({"optional_capabilities": [renamed.get(name, name) for name in terminal["optional_capabilities"]]}
                    if "optional_capabilities" in terminal else {})}
                for terminal in device["terminals"]
            ]
        if "actions" in device:
            device["actions"] = [
                {**action, "interface_capability": renamed[action["interface_capability"]]}
                if action.get("interface_capability") in renamed else action
                for action in device["actions"]
            ]


def copy_package(package):
    files = draft_files(package.root)
    suffix = uuid4().hex[:12]
    metadata = {
        **package.metadata,
        "plugin_id": f"{package.id[:62]}-copy-{suffix}",
        "name": f"{package.metadata['name']} (copy)",
        "devices": [
            {**device, "kind": f"{device['kind'][:59]}_{suffix}_{index}",
             "name": f"{device['name']} (copy)", "runtime_kind": device.get("runtime_kind", device["kind"])}
            for index, device in enumerate(package.devices.values(), start=1)
        ],
    }
    rename_copied_pico_capabilities(metadata)
    files["plugin.json"] = json.dumps(metadata, indent=2, ensure_ascii=False) + "\n"
    draft = {"id": uuid4().hex, "files": files, "originalPluginId": package.id}
    if len(json.dumps(draft, ensure_ascii=False).encode()) > DRAFT_LIMIT:
        raise ValueError("Plugin draft exceeds 1 MB")
    return draft


def stage(root, files):
    archive = build(files)
    package = v2.stage(root, archive)
    for key in ("name", "version"):
        if not isinstance(package.metadata[key], str) or not package.metadata[key].strip():
            raise ValueError(f"{key} must be a non-empty string")
    v2.attribution(package.metadata, strict=True)
    return package, archive


def validate(files, *, export=False):
    with tempfile.TemporaryDirectory(prefix="pinpilot-draft-") as directory:
        _, archive = stage(Path(directory), files)
        return archive if export else {"ok": True}


def issue(error):
    if isinstance(error, SyntaxError):
        return {"message": error.msg, "file": error.filename, "line": error.lineno}
    if isinstance(error, json.JSONDecodeError):
        return {"message": error.msg, "file": "plugin.json", "line": error.lineno}
    return {"message": scrub(str(error))[:4096], "file": "plugin.json"}


def resolve_draft(draft):
    with tempfile.TemporaryDirectory(prefix="pinpilot-draft-") as directory:
        package, _ = stage(Path(directory), draft.files)
        package.require_compatible()
        if draft.kind not in package.devices:
            raise ValueError(f"Unknown device kind: {draft.kind}")
        package.worker = v2.Worker(package.root, draft=True)
        try:
            _, definition, _ = package.resolve(draft.kind, draft.options)
            return definition.public_dict()
        finally:
            package.close()


def run_test(draft, board):
    from backend.automation.workflows import lookup, map_values, resolve_action_input, redact

    with tempfile.TemporaryDirectory(prefix="pinpilot-draft-") as directory:
        package, _ = stage(Path(directory), draft.files)
        package.require_compatible()
        if draft.kind not in package.devices:
            raise ValueError(f"Unknown device kind: {draft.kind}")
        if draft.operation not in {"open", "action", "exchange"}:
            raise ValueError("Unknown test operation")

        schema = package.public_schema(draft.kind)
        options = draft.options
        parameter_schema = next((item.get("parameters", []) for item in package.devices[draft.kind].get("actions", [])
                                 if item["name"] == draft.action), [])
        chunks = deque(maxlen=32)
        events = deque(maxlen=50)
        result = state = error = None
        inputs = draft.parameters
        worker = v2.Worker(package.root, draft=True)
        package.worker = package.interface_worker = worker

        def capture():
            with worker.process.stderr as stream:
                while chunk := stream.read1(1024):
                    chunks.append(chunk)

        def callback(name):
            def receive(payload=None, **_):
                if name != "__worker_stopped":
                    events.append({"name": name, "payload": payload})
            return receive

        reader = Thread(target=capture, daemon=True)
        reader.start()
        try:
            options, definition, resources = package.resolve(draft.kind, options, worker)
            if len(set(draft.pins)) != definition.pins or len(draft.pins) != definition.pins:
                raise ValueError(f"Provide exactly {definition.pins} distinct BCM pin(s)")
            for pin, role in zip(draft.pins, definition.pin_roles):
                validate_pin_use(board, pin, role)
            parameter_schema = next((item.get("parameters", []) for item in definition.actions
                                     if item["name"] == draft.action), [])
            instance = v2.Instance(package, definition, "draft", options, draft.pins, resources, True, callback)
            try:
                if draft.operation == "exchange":
                    interface = definition.hardware_interface
                    endpoints = {endpoint["id"]: endpoint for endpoint in interface["endpoints"]} if interface else {}
                    if not inputs or any(draft.capability not in endpoints.get(key, {}).get("capabilities", [])
                                         for key in inputs):
                        raise ValueError("Select an advertised capability and supply compatible endpoint IDs")
                    result = instance.exchange(draft.capability, inputs)
                elif draft.operation == "action":
                    def resolve(source, path):
                        if source != "previous" or draft.previous is None:
                            raise ValueError("Supply the predecessor sample to resolve this binding")
                        return lookup(draft.previous, path)

                    inputs = map_values(draft.parameters, resolve)
                    for field in parameter_schema:
                        name = field["name"]
                        if name in inputs:
                            inputs[name] = resolve_action_input(field, draft.parameters[name], inputs[name])
                    inputs = v2.action_inputs({"parameters": parameter_schema}, inputs)
                    result = instance.pinpilot_action(draft.action, inputs)
            finally:
                state = instance.state
                instance.close()
        except (KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
            error = str(exc)
        finally:
            package.close()
            reader.join(timeout=1)

        logs = b"".join(chunks.copy()).decode(errors="replace").replace(f"{directory}/", "")
        data = {"inputs": redact(inputs), "result": result, "state": state, "events": list(events), "logs": logs, "error": error}
        data = v2.redact(parameter_schema, inputs, v2.redact(schema, options, data))
        data["logs"] = scrub(data["logs"])
        if data["error"]:
            data["error"] = scrub(data["error"])
        return data


def preview_draft(draft):
    with tempfile.TemporaryDirectory(prefix="pinpilot-preview-") as directory:
        package, _ = stage(Path(directory), draft.files)
        package.require_compatible()
        package.worker = v2.Worker(package.root, draft=True)
        try:
            return package.preview(draft.kind, draft.options)
        finally:
            package.close()
