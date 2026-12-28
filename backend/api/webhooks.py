"""Webhooks API routes."""

from __future__ import annotations

from backend.sql import statement
import json
import hmac
import time
from uuid import uuid4
from fastapi import Depends, Header, HTTPException, Request, Response
from backend.security.auth import require_user, secret_key
from backend.storage.db import connect
from backend.automation.workflows import MAX_BYTES, WEBHOOK_TRIGGER, recorded
from fastapi import APIRouter
from backend.runtime import service

router = APIRouter()


def webhook_token(workflow_id: str) -> str:
    return hmac.digest(secret_key(), f"pinpilot:webhook:{workflow_id}".encode(), "sha256").hex()


@router.get("/api/workflows/{workflow_id}/webhook", dependencies=[Depends(require_user)])
def webhook_credentials(workflow_id: str, response: Response) -> dict[str, str]:
    with connect() as db:
        row = db.execute(statement("api_webhooks.webhook_credentials_select"), (workflow_id,)).fetchone()
    if row is None or row["trigger_event"] != WEBHOOK_TRIGGER:
        raise HTTPException(status_code=404, detail="Publish a Webhook received trigger first")
    response.headers["Cache-Control"] = "no-store"
    return {"path": f"/api/webhooks/{workflow_id}", "token": webhook_token(workflow_id)}


@router.post("/api/webhooks/{workflow_id}", status_code=204)
async def receive_webhook(workflow_id: str, request: Request,
                          x_pinpilot_token: str | None = Header(default=None)) -> Response:
    if not x_pinpilot_token or not hmac.compare_digest(x_pinpilot_token.encode(), webhook_token(workflow_id).encode()):
        raise HTTPException(status_code=401, detail="Valid webhook token required")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BYTES:
            raise HTTPException(status_code=413, detail="Webhook body is too large")
        body.extend(chunk)
    try:
        payload = json.loads(body or b"{}")
        if not isinstance(payload, dict):
            raise ValueError("Expected a JSON object")
        json.dumps(payload, allow_nan=False, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError) as exc:
        raise HTTPException(status_code=422, detail="Webhook body must be a JSON object") from exc

    with connect() as db:
        row = db.execute(statement("api_webhooks.receive_webhook_select"),
                         (workflow_id, WEBHOOK_TRIGGER)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Webhook workflow is unavailable")

    overlapping = workflow_id in service.workflows.event_runs
    await service.sio.emit("workflow_webhook_received", {
        "workflow_id": workflow_id, "received_at": time.time(), "payload": recorded(payload),
    })
    if overlapping:
        return Response(status_code=204)
    try:
        run = await service.workflows.execute_published(row, payload, uuid4().hex, ())
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Workflow is temporarily unavailable") from exc
    if run["status"] not in {"succeeded", "running", "skipped"}:
        raise HTTPException(status_code=500, detail="Workflow failed. See Automations run history.")
    return Response(status_code=204)
