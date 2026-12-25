"""Bounded execution of user-written JavaScript over JSON data."""

import json
import re
from typing import Literal

JS_MEMORY_LIMIT_BYTES = 8 * 1024 * 1024
JS_TIME_LIMIT_SECONDS = 1
JS_STACK_LIMIT_BYTES = 256 * 1024
JS_MAX_SOURCE_CHARS = 20_000
JS_MAX_RESULT_CHARS = 256_000


class JavaScriptError(ValueError):
    pass


def run_js_function(source, data, function: Literal["transform", "condition", "run"], timeout_seconds=JS_TIME_LIMIT_SECONDS, *, allow_null=False):
    title = function.capitalize()
    signature = {"condition": "condition(data)", "transform": "transform(response)", "run": "run(input)"}[function]
    if function == "transform" and allow_null:
        signature = "transform(data)"
    code = (source or "").strip()
    if not code:
        raise JavaScriptError(f"No {function} code was provided")
    if len(code) > JS_MAX_SOURCE_CHARS:
        raise JavaScriptError(f"{title} code is longer than {JS_MAX_SOURCE_CHARS} characters")

    try:
        import quickjs
    except ImportError as exc:  # pragma: no cover - dependency is declared
        raise JavaScriptError(f"Custom JavaScript {function}s need the 'quickjs' package") from exc

    context = quickjs.Context()
    context.set_memory_limit(JS_MEMORY_LIMIT_BYTES)
    context.set_max_stack_size(JS_STACK_LIMIT_BYTES)
    context.set_time_limit(timeout_seconds)
    context.set("__payload", json.dumps(data, ensure_ascii=False, default=str))
    if function == "condition":
        return_value = (
            "if (typeof __result !== 'boolean') throw new Error('condition(data) must return true or false');"
            "return __result;"
        )
    else:
        empty = "__result === undefined" if allow_null else "__result === undefined || __result === null"
        return_value = (
            f"if ({empty}) throw new Error('{signature} returned nothing');"
            "return JSON.stringify(__result);"
        )
    wrapper = (
        "(function(){"
        "  var __input = JSON.parse(__payload);"
        f"  {code}\n"
        f"  if (typeof {function} !== 'function') throw new Error('Define a function named {signature}');"
        f"  var __result = {function}(__input);"
        f"  {return_value}"
        "})()"
    )
    try:
        return context.eval(wrapper)
    except Exception as exc:  # quickjs uses JSException for script errors and interrupts
        message = str(exc).strip().splitlines()[0] if str(exc).strip() else ""
        if "interrupted" in message.lower():
            raise JavaScriptError(f"{title} did not finish within {timeout_seconds:g}s and was stopped") from exc
        message = re.sub(r"^[A-Za-z]*Error:\s*", "", message)
        raise JavaScriptError(message or f"{title} failed") from exc
