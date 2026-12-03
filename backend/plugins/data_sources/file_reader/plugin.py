import json
from pathlib import Path

from backend.plugins.sdk import ResolveOverrides


def read(options):
    with Path(options["path"]).open(encoding="utf-8") as file:
        contents = file.read(250_001)
    if len(contents) > 250_000:
        raise ValueError("File exceeds 250,000 characters")
    if options["decode"] == "json":
        contents = json.loads(contents)
    enabled = contents.get("enabled") if isinstance(contents, dict) else contents
    if isinstance(enabled, str):
        enabled = enabled.strip().lower() in {"1", "true", "on", "yes"}
    return {"contents": contents, "enabled": bool(enabled)}


def resolve(kind, options) -> ResolveOverrides:
    return {"poll_interval_ms": options["poll_interval_ms"]}


def preview(kind, options):
    return read(options)


class Reader:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def invoke(self, name, parameters):
        result = read(self.options)
        self.context.publish(result)
        return result

    def poll(self):
        return read(self.options)


def open_device(kind, options, context):
    return Reader(options, context)
