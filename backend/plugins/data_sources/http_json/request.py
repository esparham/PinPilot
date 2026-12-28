"""Shared HTTP request and JSON transformation helpers for the HTTP source."""
from __future__ import annotations

import base64
import json
from typing import Any
from urllib.parse import quote, quote_plus, urlencode, urlparse, urlsplit, urlunsplit

import httpx

from backend.security.credentials import resolve_credential
from backend.plugins.core.http_inputs import HEADER_NAME, encode_body, request_with_inputs


def _json_option(options: dict[str, Any], name: str, default: Any) -> Any:
    value = options.get(name, default)
    if isinstance(value, str):
        try:
            return json.loads(value) if value.strip() else default
        except json.JSONDecodeError as exc:
            raise ValueError(f"{name} must contain valid JSON") from exc
    return value


def request_options(options: dict[str, Any], *, method=None) -> dict[str, Any]:
    url = str(options.get("url", "")).strip()
    parsed = urlparse(url)
    if url and (
        parsed.scheme not in {"http", "https"} or not parsed.hostname
    ):
        raise ValueError("URL must use http:// or https:// and include a host")
    method = str(method if method is not None else options.get("method", "GET")).upper()
    if method not in {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"}:
        raise ValueError("Method must be GET, HEAD, POST, PUT, PATCH, or DELETE")
    headers = _json_option(options, "headers_json", {})
    params = _json_option(options, "query_json", {})
    text_body = options.get("body_format") == "text"
    body = options.get("body_json", "") if text_body else _json_option(options, "body_json", None)
    if not isinstance(headers, dict) or any(not isinstance(k, str) or not isinstance(v, (str, int, float)) for k, v in headers.items()):
        raise ValueError("Headers must be a JSON object with text values")
    if not isinstance(params, dict):
        raise ValueError("Query parameters must be a JSON object")
    if body is not None and not isinstance(body, (dict, list, str, int, float, bool)):
        raise ValueError("Request body must be a JSON value")
    headers = {str(key): str(value) for key, value in headers.items()}
    auth_type = str(options.get("auth_type", "none"))
    credential_id = options.get("credential_id")
    auth = None
    if auth_type == "bearer":
        token = str(options.get("token", ""))
        if not token and not credential_id:
            raise ValueError("Bearer token is required")
        if not credential_id:
            headers["Authorization"] = f"Bearer {token}"
    elif auth_type == "basic":
        auth = (str(options.get("username", "")), str(options.get("password", "")))
        if not auth[0]: raise ValueError("Basic authentication username is required")
    elif auth_type == "api_key":
        key = str(options.get("api_key_value", ""))
        if not key and not credential_id:
            raise ValueError("API key is required")
        header = options.get("api_key_name") or "X-API-Key"
        if not HEADER_NAME.fullmatch(header):
            raise ValueError("Invalid API key header name")
        if not credential_id:
            headers[header] = key
    elif auth_type != "none":
        raise ValueError("Authentication must be none, bearer, basic, or api_key")
    timeout = float(options.get("timeout_seconds", 5))
    if not 1 <= timeout <= 60:
        raise ValueError("Timeout must be between 1 and 60 seconds")
    return {"url": url, "method": method, "headers": headers, "params": params,
            "body": body if text_body or method in {"POST", "PUT", "PATCH", "DELETE"} else None,
            "text_body": text_body,
            "auth": auth, "timeout": timeout}


def request_sample(options: dict[str, Any], inputs: dict[str, Any] | None = None) -> dict[str, Any]:
    inputs = inputs or {}
    request = request_options(options, method=inputs.get("method"))
    sensitive = set()
    if token := inputs.get("bearer_token"):
        sensitive.update({token, quote(token, safe=""), quote_plus(token)})
        inputs = {**inputs, "headers": {
            **{name: value for name, value in inputs.get("headers", {}).items() if name.lower() != "authorization"},
            "Authorization": f"Bearer {token}",
        }}
    url, headers, query, changed_origin = request_with_inputs(request["url"], request["headers"], request["params"], inputs)
    auth = request["auth"]
    if changed_origin or any(key.lower() == "authorization" for key in inputs.get("headers", {})):
        auth = None
    credential_id = options.get("credential_id")
    auth_type = options.get("auth_type")
    if (credential_id and not changed_origin and auth_type in {"bearer", "basic", "api_key"}
            and not (token and auth_type == "bearer")):
        secret = resolve_credential(credential_id)
        sensitive.update({secret, quote(secret, safe=""), quote_plus(secret),
                          json.dumps(secret)[1:-1], json.dumps(secret, ensure_ascii=False)[1:-1]})
        if auth_type == "basic":
            if auth:
                auth = (auth[0], secret)
                userpass = f"{auth[0]}:{secret}".encode()
                sensitive.add(base64.b64encode(userpass).decode())
        else:
            name = "Authorization" if auth_type == "bearer" else options.get("api_key_name") or "X-API-Key"
            headers = {key: value for key, value in headers.items() if key.lower() != name.lower()}
            headers[name] = f"Bearer {secret}" if auth_type == "bearer" else secret
    if options.get("_reference_response"):
        parts = urlsplit(url)
        search = "&".join(part for part in (parts.query, urlencode(query, doseq=True)) if part)
        url = urlunsplit(parts._replace(query=search))
        query = None
    elif changed_origin or inputs.get("query"):
        # Passing params separately replaces the search string in HTTPX.
        url = httpx.URL(url).copy_merge_params(query)
        query = None
    body = None if changed_origin else request["body"]
    if "body" in inputs:
        content = {"content": encode_body(inputs["body"], headers)}
    elif request["text_body"]:
        if body and not any(key.lower() == "content-type" for key in headers):
            headers["Content-Type"] = ("application/x-www-form-urlencoded" if options.get("_reference_response")
                                       else "text/plain; charset=utf-8")
        content = {"content": body.encode("utf-8") if body else None}
    else:
        content = {"json": body}
    try:
        with httpx.Client(timeout=request["timeout"], follow_redirects=False) as client:
            with client.stream(request["method"], url, headers=headers, params=query or None, auth=auth, **content) as response:
                chunks = []
                size = 0
                for chunk in response.iter_bytes():
                    size += len(chunk)
                    if size > 1_000_000:
                        raise ValueError("Response is larger than the 1 MB limit")
                    chunks.append(chunk)
                status_code, ok = response.status_code, response.is_success
                content_type, encoding = response.headers.get("content-type", ""), response.encoding
    except (httpx.HTTPError, UnicodeError) as exc:
        if sensitive:
            raise ValueError(f"HTTP request failed ({type(exc).__name__})") from None
        raise
    content = b"".join(chunks)
    try:
        data = json.loads(content)
    except (ValueError, UnicodeDecodeError):
        data = content.decode(encoding or "utf-8", errors="replace")
    if sensitive:
        redactions = sorted(sensitive, key=len, reverse=True)
        data = redact_response(data, redactions)
        content_type = redact_response(content_type, redactions)
    return {"status_code": status_code, "ok": ok, "content_type": content_type, "data": data}


def redact_response(value, secrets):
    if isinstance(value, str):
        for secret in secrets:
            value = value.replace(secret, "[redacted]")
        return value
    if isinstance(value, list):
        return [redact_response(item, secrets) for item in value]
    if isinstance(value, dict):
        return {redact_response(name, secrets): redact_response(item, secrets) for name, item in value.items()}
    return value


def select_json_path(data: Any, expression: str) -> Any:
    """Evaluate a safe JSON path subset: foo.bar, items[0].id, and items[*].id."""
    if expression.startswith("/"):
        for token in expression.split("/")[1:]:
            key = token.replace("~1", "/").replace("~0", "~")
            try:
                data = data[int(key)] if isinstance(data, list) else data[key]
            except (ValueError, IndexError, KeyError, TypeError) as exc:
                raise ValueError(f"JSON pointer segment '{key}' was not found") from exc
        return data
    expression = expression.strip()
    if not expression or expression == "$": return data
    if expression.startswith("$."): expression = expression[2:]
    elif expression.startswith("$"): expression = expression[1:]
    parts: list[str] = []
    token = ""
    index = 0
    while index < len(expression):
        char = expression[index]
        if char == ".":
            if token: parts.append(token); token = ""
            index += 1; continue
        if char == "[":
            if token: parts.append(token); token = ""
            end = expression.find("]", index + 1)
            if end < 0: raise ValueError("JSON path has an unclosed bracket")
            part = expression[index + 1:end].strip().strip("\"'")
            if not part: raise ValueError("JSON path has an empty bracket")
            parts.append(part); index = end + 1; continue
        token += char; index += 1
    if token: parts.append(token)
    value = data
    for part in parts:
        if part == "*":
            if isinstance(value, dict): value = list(value.values())
            elif isinstance(value, list): pass
            else: raise ValueError("Wildcard path can only be used with an array or object")
            continue
        if isinstance(value, list) and part.isdigit(): value = value[int(part)]
        elif isinstance(value, dict) and part in value: value = value[part]
        elif isinstance(value, list): value = [item[part] for item in value if isinstance(item, dict) and part in item]
        else: raise ValueError(f"JSON path segment '{part}' was not found")
    return value


def transform_value(value: Any, transform: str) -> Any:
    transform = (transform or "raw").strip().lower()
    if transform in {"", "raw"}: return value
    if transform == "text": return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    if transform == "number":
        if isinstance(value, bool): raise ValueError("Selected value cannot be converted to a number")
        return float(value)
    if transform == "integer":
        number = float(value)
        if not number.is_integer(): raise ValueError("Selected value is not a whole number")
        return int(number)
    if transform == "boolean":
        if isinstance(value, bool): return value
        if isinstance(value, (int, float)): return value != 0
        if isinstance(value, str) and value.lower() in {"true", "1", "yes", "on"}: return True
        if isinstance(value, str) and value.lower() in {"false", "0", "no", "off"}: return False
        raise ValueError("Selected value cannot be converted to a boolean")
    if transform == "count": return len(value) if isinstance(value, (dict, list, str)) else (0 if value is None else 1)
    if transform in {"first", "last"}:
        if not isinstance(value, (list, str)): raise ValueError(f"{transform} requires an array or text")
        if not value: return None
        return value[0] if transform == "first" else value[-1]
    if transform == "join":
        if not isinstance(value, list): raise ValueError("join requires an array")
        return ", ".join(str(item) for item in value)
    if transform in {"sum", "average", "min", "max"}:
        if not isinstance(value, list) or not value: raise ValueError(f"{transform} requires a non-empty array")
        numbers = [float(item) for item in value]
        if transform == "sum": return sum(numbers)
        if transform == "average": return sum(numbers) / len(numbers)
        if transform == "min": return min(numbers)
        return max(numbers)
    raise ValueError(f"Unsupported transform '{transform}'")


def extract_paths(value: Any, prefix: str = "$", depth: int = 0) -> list[str]:
    paths = [prefix]
    if depth >= 5: return paths
    if isinstance(value, dict):
        for key, child in list(value.items())[:100]:
            part = str(key)
            path = f"{prefix}.{part}" if part.replace("_", "a").isalnum() and not part[:1].isdigit() else f"{prefix}[{json.dumps(part)}]"
            paths.extend(extract_paths(child, path, depth + 1))
    elif isinstance(value, list):
        for index, child in enumerate(value[:20]): paths.extend(extract_paths(child, f"{prefix}[{index}]", depth + 1))
        if value:
            wildcard = f"{prefix}[*]"
            paths.extend(extract_paths(value[0], wildcard, depth + 1))
    return paths[:500]
