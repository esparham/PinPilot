"""Administrator form publishing and respondent submission routes."""

from collections import OrderedDict, deque
from contextlib import closing
from hashlib import sha256
import json
import secrets
import time
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from backend.automation.forms import FORM_TRIGGER, MAX_SUBMISSION_BYTES, FormDesign, public_form_origin
from backend.automation.models import Draft
from backend.runtime import service
from backend.security.auth import COOKIE_NAME, require_user, session_user
from backend.sql import statement
from backend.storage.db import connect


router = APIRouter()
admin = [Depends(require_user)]
attempts: OrderedDict[str, deque[float]] = OrderedDict()


class EditForm(BaseModel):
    revision: int = Field(ge=1)
    draft: FormDesign


class Revision(BaseModel):
    revision: int = Field(ge=1)


def serialize(row):
    published = json.loads(row["published_json"]) if row["published_json"] else None
    return {"id": row["id"], "revision": row["revision"], "draft": json.loads(row["draft_json"]),
            "published": published, "key": row["public_key"],
            "origin": public_form_origin() if published and published["access"] == "link" else ""}


@router.get("/api/forms", dependencies=admin)
def list_forms(response: Response):
    response.headers["Cache-Control"] = "no-store"
    with closing(connect()) as db:
        return [serialize(row) for row in db.execute(statement("forms.list"))]


@router.post("/api/forms", dependencies=admin, status_code=201)
def create_form(draft: FormDesign):
    ident = uuid4().hex
    with closing(connect()) as db, db:
        db.execute(statement("forms.create"), (ident, draft.model_dump_json()))
        return serialize(db.execute(statement("forms.get"), (ident,)).fetchone())


def update_form(ident, revision, operation, *values):
    with closing(connect()) as db, db:
        db.execute(statement("workflows.save_begin"))
        row = db.execute(statement("forms.get"), (ident,)).fetchone()
        if row is None:
            raise HTTPException(404, "Form not found.")
        if row["revision"] != revision:
            raise HTTPException(409, "This form changed elsewhere. Reload it before editing.")
        if operation == "publish":
            try:
                FormDesign.model_validate_json(row["draft_json"]).validate_publication()
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
        db.execute(statement(f"forms.{operation}"), (*values, ident, revision))
        return serialize(db.execute(statement("forms.get"), (ident,)).fetchone())


@router.put("/api/forms/{ident}", dependencies=admin)
def save_form(ident: str, edit: EditForm):
    return update_form(ident, edit.revision, "save", edit.draft.model_dump_json())


@router.post("/api/forms/{ident}/publish", dependencies=admin)
def publish_form(ident: str, edit: Revision):
    return update_form(ident, edit.revision, "publish", secrets.token_urlsafe(24))


@router.post("/api/forms/{ident}/unpublish", dependencies=admin)
def unpublish_form(ident: str, edit: Revision):
    return update_form(ident, edit.revision, "unpublish")


def rate_limit(request):
    address = request.client.host if request.client else ""
    now = time.monotonic()
    recent = attempts.setdefault(address, deque())
    attempts.move_to_end(address)
    if len(attempts) > 1024:
        attempts.popitem(last=False)
    while recent and recent[0] <= now - 60:
        recent.popleft()
    if len(recent) >= 60:
        raise HTTPException(429, "Too many form requests. Try again in a minute.", {"Retry-After": "60"})
    recent.append(now)


def trigger_form(workflow_id, key):
    with closing(connect()) as db:
        row = db.execute(statement("workflows.row_select"), (workflow_id,)).fetchone()
        if not row or not row["enabled"] or row["trigger_event"] != FORM_TRIGGER:
            raise ValueError("This form link is unavailable.")
        draft = Draft.model_validate_json(row["published_json"])
        trigger = next(step for step in draft.steps if step.kind == "trigger")
        form = db.execute(statement("forms.get"), (trigger.inputs["form_id"],)).fetchone()
    if not form or not form["public_key"] or not secrets.compare_digest(key, form["public_key"]):
        raise ValueError("This form link is unavailable.")
    return FormDesign.model_validate_json(form["published_json"]), row


@router.post("/api/forms/respond")
async def respond(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    origin = request.headers.get("origin")
    try:
        cross_origin = origin and urlsplit(origin).netloc != request.url.netloc
    except ValueError:
        cross_origin = True
    if cross_origin or request.headers.get("sec-fetch-site") not in {None, "same-origin", "none"}:
        raise HTTPException(403, "Open the form directly to respond.")
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        raise HTTPException(415, "Expected JSON.")
    rate_limit(request)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_SUBMISSION_BYTES:
            raise HTTPException(413, "The form response is too large.")
        body.extend(chunk)
    try:
        data = json.loads(body)
        if not isinstance(data, dict):
            raise ValueError
        invite, workflow_id, key = (data.get(name) for name in ("invite", "workflow", "key"))
        if invite is not None:
            if not isinstance(invite, str) or len(invite) != 32:
                raise ValueError
        elif (not isinstance(workflow_id, str) or len(workflow_id) != 32 or
              not isinstance(key, str) or len(key) != 32 or not key.isascii()):
            raise ValueError
    except (ValueError, RecursionError):
        raise HTTPException(404, "This form link is unavailable.", {"Cache-Control": "no-store"}) from None
    try:
        if invite is not None:
            design, active, future = service.workflows.form_invite(invite)
        else:
            design, row = trigger_form(workflow_id, key)
    except ValueError:
        raise HTTPException(404, "This form link is unavailable.", {"Cache-Control": "no-store"}) from None

    if design.access == "admin" and not session_user(request.cookies.get(COOKIE_NAME)):
        raise HTTPException(401, "Sign in to PinPilot to respond.")

    version = sha256(design.model_dump_json().encode()).hexdigest()
    if "answers" not in data:
        return {"form": design.model_dump(exclude={"access"}), "version": version}
    if data.get("version") != version:
        raise HTTPException(409, "This form changed. Reload it and review your answers.")
    try:
        payload = design.answers(data["answers"])
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    if invite is not None:
        service.workflows.submit_form_invite(active, future, payload)
    else:
        if service.workflows.stopping:
            raise HTTPException(503, "PinPilot is stopping. Try again shortly.")
        try:
            run = await service.workflows.execute_published(row, payload, uuid4().hex, ())
        except ValueError as exc:
            raise HTTPException(503, "The workflow is busy. Try again shortly.") from exc
        if run["status"] == "skipped":
            raise HTTPException(503, "The workflow is busy. Try again shortly.")
    return {"received": True}
