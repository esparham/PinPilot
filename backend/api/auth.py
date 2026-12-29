"""Auth API routes."""

from __future__ import annotations

from backend.sql import statement
import os
import base64
import io
import json
import secrets
import time
from contextlib import closing
from typing import Any
from fastapi import Cookie, HTTPException, Request, Response
from backend.security.auth import (
    COOKIE_NAME, SESSION_SECONDS, create_first_admin, create_session, hash_password, revoke_session,
    session_user, verify_password, web_setup_enabled, require_user,
)
from backend.storage.db import connect
from fastapi import APIRouter, Depends
from backend.api.models import FactoryResetPayload, LoginPayload, SetupPayload, TwoFactorPayload
from backend.runtime import service
from backend.security import two_factor as factor
import qrcode
import qrcode.image.svg

router = APIRouter()


@router.get("/api/auth/session")
async def auth_session(response: Response, pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> dict[str, Any]:
    response.headers["Cache-Control"] = "no-store, private"
    response.headers["Vary"] = "Cookie"
    with connect() as db:
        row = db.execute(statement("api_auth.auth_session_select")).fetchone()
    user = session_user(pinpilot_session)
    return {"setup_required": row["n"] == 0, "web_setup_enabled": web_setup_enabled(),
            "authenticated": user is not None, "user": user}


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(COOKIE_NAME, token, max_age=SESSION_SECONDS, httponly=True, secure=os.getenv("PINPILOT_COOKIE_SECURE", "0") == "1", samesite="lax", path="/")


@router.post("/api/auth/setup", status_code=201)
async def setup(payload: SetupPayload, response: Response) -> dict[str, Any]:
    if not web_setup_enabled():
        raise HTTPException(status_code=403, detail="Run sudo pinpilot admin init on the server to create the first administrator.")
    password_hash = hash_password(payload.password)
    user_id = create_first_admin(payload.username, password_hash)
    if user_id is None:
        raise HTTPException(status_code=409, detail="Initial setup is already complete")
    if token := create_session(user_id, password_hash):
        set_session_cookie(response, token)
    return {"id": user_id, "username": payload.username}


@router.post("/api/auth/login")
async def login(payload: LoginPayload, request: Request, response: Response) -> dict[str, Any]:
    host = request.client.host if request.client else "unknown"
    keys = factor.subjects(payload.username, host)
    response.headers["Cache-Control"] = "no-store"
    with closing(connect()) as db, db:
        db.execute(statement("auth.create_first_admin_begin"))
        factor.check_attempts(db, keys)
        user = db.execute(statement("api_auth.user_select"), (payload.username,)).fetchone()
        if not user or not verify_password(payload.password, user["password_hash"]):
            factor.failed_auth(db, keys)
        state = db.execute(statement("two_factor.state"), (user["id"],)).fetchone()
        if state and state["secret"]:
            if not payload.code:
                return {"two_factor_required": True}
            if not factor.verify_factor(db, user["id"], payload.code):
                factor.failed_auth(db, keys)
        db.execute(statement("two_factor.clear_failures"), keys)
        token = create_session(user["id"], user["password_hash"], connection=db)
    set_session_cookie(response, token)
    return {"id": user["id"], "username": user["username"]}


@router.post("/api/auth/logout")
async def logout(response: Response, pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> dict[str, bool]:
    revoke_session(pinpilot_session)
    clear_session_cookie(response)
    return {"ok": True}


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, samesite="lax", secure=os.getenv("PINPILOT_COOKIE_SECURE", "0") == "1")


@router.post(service.FACTORY_RESET_PATH)
async def factory_reset(payload: FactoryResetPayload, request: Request, response: Response,
                        pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)):
    with closing(connect()) as db, db:
        db.execute(statement("auth.create_first_admin_begin"))
        user = session_user(pinpilot_session, connection=db)
        if not user:
            raise HTTPException(401, "Authentication required")
        keys = factor.subjects(user["username"], request.client.host if request.client else "unknown")
        factor.check_attempts(db, keys)
        account = db.execute(statement("api_auth.user_select"), (user["username"],)).fetchone()
        if not verify_password(payload.password, account["password_hash"]):
            factor.failed_auth(db, keys)
        state = db.execute(statement("two_factor.state"), (user["id"],)).fetchone()
        if state and state["secret"] and not factor.verify_factor(db, user["id"], payload.code):
            factor.failed_auth(db, keys)

    await service.factory_reset(request.app)
    response.headers["Cache-Control"] = "no-store"
    clear_session_cookie(response)
    return {"ok": True}


@router.get("/api/auth/2fa")
def two_factor_status(response: Response, user=Depends(require_user)):
    response.headers["Cache-Control"] = "no-store, private"
    with closing(connect()) as db:
        state = db.execute(statement("two_factor.state"), (user["id"],)).fetchone()
    return {"enabled": bool(state and state["secret"]),
            "recovery_codes_remaining": len(json.loads(state["recovery_hashes"])) if state else 0}


@router.post("/api/auth/2fa/{operation}")
async def manage_two_factor(operation: str, payload: TwoFactorPayload, request: Request, response: Response,
                            pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)):
    if operation not in {"setup", "enable", "disable", "recovery-codes", "cancel"}:
        raise HTTPException(404, "Unknown two-factor operation")
    response.headers["Cache-Control"] = "no-store, private"
    token = None
    with closing(connect()) as db, db:
        db.execute(statement("auth.create_first_admin_begin"))
        user = session_user(pinpilot_session, connection=db)
        if not user:
            raise HTTPException(401, "Authentication required")
        keys = factor.subjects(user["username"], request.client.host if request.client else "unknown")
        factor.check_attempts(db, keys)
        account = db.execute(statement("api_auth.user_select"), (user["username"],)).fetchone()
        if not verify_password(payload.password, account["password_hash"]):
            factor.failed_auth(db, keys)
        state = db.execute(statement("two_factor.state"), (user["id"],)).fetchone()
        enabled = bool(state and state["secret"])
        if operation in {"setup", "enable", "cancel"} and enabled:
            raise HTTPException(409, "Two-factor authentication is already enabled")
        if operation == "setup":
            secret = secrets.token_bytes(20)
            db.execute(statement("two_factor.pending"),
                       (user["id"], factor.factor_cipher().encrypt(secret), int(time.time()) + 600))
            uri = factor.totp(secret).get_provisioning_uri(user["username"], "PinPilot")
            image = qrcode.make(uri, image_factory=qrcode.image.svg.SvgPathImage)
            output = io.BytesIO()
            image.save(output)
            result = {"secret": base64.b32encode(secret).decode().rstrip("="), "uri": uri,
                      "qr_code": "data:image/svg+xml;base64," + base64.b64encode(output.getvalue()).decode()}
        elif operation == "cancel":
            db.execute(statement("two_factor.cancel_pending"), (user["id"],))
            result = {"enabled": False}
        elif operation == "enable":
            if not state or not state["pending_secret"] or state["pending_expires"] <= time.time():
                raise HTTPException(409, "Setup has expired. Start authenticator setup again.")
            secret = factor.factor_cipher().decrypt(state["pending_secret"])
            counter = factor.matching_counter(secret, payload.code.replace(" ", ""))
            if counter is None:
                factor.failed_auth(db, keys)
            codes, hashes = factor.new_recovery_codes()
            db.execute(statement("two_factor.enable"), (counter, hashes, user["id"]))
            result = {"enabled": True, "recovery_codes": codes}
        else:
            if not enabled:
                raise HTTPException(409, "Two-factor authentication is not enabled")
            if not factor.verify_factor(db, user["id"], payload.code):
                factor.failed_auth(db, keys)
            if operation == "disable":
                db.execute(statement("two_factor.disable"), (user["id"],))
                result = {"enabled": False}
            else:
                codes, hashes = factor.new_recovery_codes()
                db.execute(statement("two_factor.recovery"), (hashes, user["id"]))
                result = {"enabled": True, "recovery_codes": codes}
        db.execute(statement("two_factor.clear_failures"), keys)
        if operation in {"enable", "disable", "recovery-codes"}:
            db.execute(statement("two_factor.revoke_sessions"), (user["id"],))
            token = create_session(user["id"], account["password_hash"], connection=db)
    if token:
        set_session_cookie(response, token)
        await service.disconnect_revoked_sessions()
    return result
