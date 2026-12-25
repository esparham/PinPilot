"""Subprocess entry point for a trusted Python Script source."""

import asyncio
import inspect
import json
import runpy
import sys
from pathlib import Path


def main():
    args = sys.argv[1:]
    script, output_path, error_path, limit = args[-4:]
    if args[0] == "--helpers":
        sys.path.insert(0, str(Path(script).parent))
    try:
        data = json.loads(sys.stdin.buffer.read())
        run = runpy.run_path(script).get("run")
        if not callable(run):
            raise ValueError("Define a Python function named run that takes one input argument.")
        result = run(data)
        if inspect.iscoroutine(result):
            result = asyncio.run(result)
        if not isinstance(result, dict) or any(not isinstance(key, str) for key in result):
            raise ValueError("run(input) must return a JSON object with string keys.")
        encoded = json.dumps(result, ensure_ascii=False, allow_nan=False)
        if len(encoded) > int(limit):
            raise ValueError("Script output exceeds 256,000 characters.")
        Path(output_path).write_text(encoded, encoding="utf-8")
    except Exception as error:
        Path(error_path).write_text(f"{type(error).__name__}: {error}"[:1000], encoding="utf-8", errors="replace")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
