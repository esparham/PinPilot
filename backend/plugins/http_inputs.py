"""Optional inputs shared by both HTTP request actions."""

import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from backend.plugins.base import FieldSpec, FieldType


REQUEST_ACTION = "request"
REQUEST_PARAMETERS: tuple[FieldSpec, ...] = (
    {"name": "url", "label": "Request URL", "type": FieldType.TEXT, "required": False,
     "help": "Leave empty to use the saved URL."},
    {"name": "bearer_token", "label": "Bearer token", "type": FieldType.SECRET, "required": False,
     "help": "Bind a token from an earlier step to use it for this request."},
    {"name": "body", "label": "Body", "type": FieldType.JSON, "required": False, "nullable": True, "raw_text": True,
     "bind_entries": True, "entry_label": "body field",
     "help": "Use text, JSON, or named fields. Leave empty to use the saved body."},
    {"name": "query", "label": "Query parameters", "type": FieldType.OBJECT, "required": False,
     "bind_entries": True, "entry_label": "query parameter",
     "help": "Add or replace query parameters for this request."},
    {"name": "headers", "label": "Headers", "type": FieldType.OBJECT, "required": False,
     "bind_entries": True, "entry_label": "header",
     "help": "Add or replace headers for this request."},
)
HEADER_NAME = re.compile(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+")


def request_with_inputs(url, headers, query, inputs):
    """Apply the per-call URL and map overrides without mutating saved options."""
    if not inputs and url:
        return url, headers, query, False
    target = inputs.get("url", url)
    parsed = urlsplit(target)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Request URL must use HTTP or HTTPS and include a host")
    if "url" in inputs and (parsed.username is not None or parsed.password is not None):
        raise ValueError("Request URL overrides cannot contain credentials")

    def origin(parts):
        return parts.scheme, parts.hostname, parts.port or (443 if parts.scheme == "https" else 80)

    changed_origin = origin(parsed) != origin(urlsplit(url))
    merged_headers = {} if changed_origin else dict(headers)
    for name, value in inputs.get("headers", {}).items():
        if not HEADER_NAME.fullmatch(name):
            raise ValueError("Invalid HTTP header name")
        if not isinstance(value, (str, int, float, bool)) or "\r" in str(value) or "\n" in str(value):
            raise ValueError(f"Header '{name}' requires a single text or scalar value")
        for key in list(merged_headers):
            if key.lower() == name.lower():
                del merged_headers[key]
        merged_headers[name] = str(value)

    query_inputs = inputs.get("query", {})
    for name, value in query_inputs.items():
        values = value if isinstance(value, list) else [value]
        if not name or any(item is not None and not isinstance(item, (str, int, float, bool)) for item in values):
            raise ValueError("Query parameters require names and scalar values or lists of scalars")
    normalized_query = {name: (["" if item is None else item for item in value] if isinstance(value, list)
                               else "" if value is None else value) for name, value in query_inputs.items()}
    merged_query = {**({} if changed_origin else query), **normalized_query}
    if query_inputs:
        query_pairs = [(key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True) if key not in query_inputs]
        target = urlunsplit(parsed._replace(query=urlencode(query_pairs)))
    return target, merged_headers, merged_query, changed_origin


def encode_body(body, headers):
    if not any(key.lower() == "content-type" for key in headers):
        headers["Content-Type"] = "text/plain; charset=utf-8" if isinstance(body, str) else "application/json"
    content = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False, allow_nan=False)
    return content.encode("utf-8")
