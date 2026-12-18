"""Sources API routes."""

from __future__ import annotations

import asyncio
import json
from typing import Any
from fastapi import Depends, HTTPException
from backend.security.auth import require_user
from backend.plugins import v2
from backend.plugins.core.response_map import MappingError, build_ports, run_js_transform
from backend.plugins.data_sources.ai.plugin import list_models as list_ai_models
from fastapi import APIRouter
from backend.runtime import service
from backend.api.models import AiModelsPayload, HttpPreviewPayload, HttpResolvePayload, HttpTransformPayload

router = APIRouter()


@router.post("/api/sources/ai/models", dependencies=[Depends(require_user)])
def ai_models(payload: AiModelsPayload) -> list[str]:
    try:
        return list_ai_models(payload.provider, payload.credential_id, payload.base_url)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/api/sources/http/preview", dependencies=[Depends(require_user)])
async def preview_http_source(payload: HttpPreviewPayload) -> dict[str, Any]:
    """Run a one-off request so users can inspect its response before saving a source.

    Returns the decoded body, a flat path list for the picker, the ports the
    configured field mappings would publish, and any per-field errors. A broken
    mapping is reported rather than failing the whole preview, because the user
    is usually mid-edit when they hit Test.
    """
    options = payload.options
    package = v2.KINDS["http_json_source"]
    schema = package.public_schema("http_json_source")
    if payload.instance_id:
        row = next((row for row in service.stored_devices() if row["id"] == payload.instance_id and row["kind"] == "http_json_source"), None)
        if not row:
            raise HTTPException(status_code=404, detail="HTTP source not found")
        saved = json.loads(row["config_json"]).get("options", {})
        options = v2.merge_options(schema, saved, options)
    try:
        result = await asyncio.to_thread(package.preview, "http_json_source", options)
    except (ValueError, TypeError, RuntimeError, OSError) as exc:
        raise HTTPException(status_code=422, detail=v2.redact(schema, options, f"Request failed: {exc}")) from exc
    return result["preview"]


@router.post("/api/sources/http/resolve", dependencies=[Depends(require_user)])
async def resolve_http_fields(payload: HttpResolvePayload) -> dict[str, Any]:
    """Resolve field mappings against a response body the client already has.

    The builder re-resolves on every mapping change. Re-running the request each
    time would hammer the endpoint the user is configuring, so the body is passed
    back in and only the mapping is evaluated.
    """
    try:
        ports, field_errors = build_ports(payload.data, payload.options)
    except MappingError as exc:
        ports, field_errors = {}, {"__fields__": str(exc)}
    return {"ports": ports, "field_errors": field_errors}


@router.post("/api/sources/http/transform", dependencies=[Depends(require_user)])
async def evaluate_http_transform(payload: HttpTransformPayload) -> dict[str, Any]:
    """Evaluate a custom JS transform against a sample so the editor can show output live."""
    if not payload.code.strip():
        return {"ok": True, "ports": {}, "error": None}
    try:
        ports = await asyncio.to_thread(run_js_transform, payload.code, payload.data)
    except MappingError as exc:
        return {"ok": False, "ports": {}, "error": str(exc)}
    return {"ok": True, "ports": ports, "error": None}
