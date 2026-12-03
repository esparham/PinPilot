"""Run inline scripts on demand with JSON inputs and named outputs."""

import json
import re

from backend.javascript import JS_MAX_RESULT_CHARS, JS_MAX_SOURCE_CHARS, run_js_function
from backend.plugins.base import FieldType
from backend.plugins.data_sources.script_source.node import node_executable, run_node
from backend.plugins.data_sources.script_source.python_runtime import check_python_enabled, run_python
from backend.plugins.sdk import ResolveOverrides

HELPER_NAMES = {
    "quickjs": r"[A-Za-z0-9_-]+\.js",
    "node": r"[A-Za-z0-9_-]+\.(?:mjs|cjs|js)",
    "python": r"[A-Za-z_][A-Za-z0-9_]*\.py",
}


def script_files(options):
    files = {}
    for runtime, helpers in options.get("helper_files", {}).items():
        if runtime not in HELPER_NAMES or not isinstance(helpers, list) or len(helpers) > 10:
            raise ValueError("Provide up to 10 helper files per runtime.")
        files[runtime] = {}
        names = set()
        for helper in helpers:
            name, code = (helper.get("name"), helper.get("code")) if isinstance(helper, dict) else (None, None)
            if not isinstance(name, str) or len(name) > 100 or not re.fullmatch(HELPER_NAMES[runtime], name):
                raise ValueError(f"Invalid {runtime} helper filename: {str(name)[:100]}")
            if name.lower() in names or name.lower() in {"script.mjs", "script.py", "__init__.py"}:
                raise ValueError(f"Duplicate or reserved helper filename: {name}")
            if not isinstance(code, str) or len(code) > JS_MAX_SOURCE_CHARS:
                raise ValueError(f"{name} must contain text up to {JS_MAX_SOURCE_CHARS:,} characters.")
            names.add(name.lower())
            files[runtime][name] = code
    return files.get(options["runtime"], {})


def script_source(options, files):
    source = options["code"]
    if options["runtime"] == "quickjs":
        source = "\n;\n".join([*files.values(), source])
    if not options["code"].strip() or len(source) > JS_MAX_SOURCE_CHARS:
        raise ValueError(f"Enter script code up to {JS_MAX_SOURCE_CHARS:,} characters. QuickJS counts helper code toward this limit.")
    return source


def resolve(kind, options) -> ResolveOverrides:
    script_source(options, script_files(options))
    if options["runtime"] == "node":
        node_executable()
    elif options["runtime"] == "python":
        check_python_enabled()
    return {"actions": [{
        "name": "run", "label": "Run script", "edit_source": True,
        "publish_result": True, "dynamic_result": True, "result": [],
        "parameters": [{
            "name": "input", "label": "Script input", "type": FieldType.JSON, "required": False,
            "nullable": True, "bind_entries": True, "entry_label": "input field",
            "help": "Leave empty to pass null.",
        }],
    }]}


def run(options, data):
    payload = json.dumps(data, ensure_ascii=False)
    if len(payload) > JS_MAX_RESULT_CHARS:
        raise ValueError("Script input exceeds 256,000 characters.")
    files = script_files(options)
    source = script_source(options, files)
    if options["runtime"] == "node":
        raw = run_node(source, payload, files)
    elif options["runtime"] == "python":
        raw = run_python(source, payload, files)
    else:
        raw = run_js_function(source, data, "run")
    if not isinstance(raw, str):
        raise ValueError("run(input) must return a JSON object.")
    if len(raw) > JS_MAX_RESULT_CHARS:
        raise ValueError("Script output exceeds 256,000 characters.")
    result = json.loads(raw)
    if not isinstance(result, dict):
        raise ValueError("run(input) must return a JSON object.")
    return result


def preview(kind, options, input=None):
    return run(options, input)


class ScriptSource:
    def __init__(self, options):
        self.options = options

    def invoke(self, name, parameters):
        return run(self.options, parameters.get("input"))


def open_device(kind, options, context):
    return ScriptSource(options)
