"""Auth API routes."""

from __future__ import annotations

from backend.sql import statement
import os
import time
from typing import Any
from fastapi import Cookie, HTTPException, Request, Response
from backend.security.auth import (
    COOKIE_NAME, SESSION_SECONDS, create_first_admin, create_session, hash_password, revoke_session,
    session_user, verify_password, web_setup_enabled,
)
from backend.storage.db import connect
from fastapi import APIRouter
from backend.api.models import LoginPayload, SetupPayload

login_attempts: dict[str, list[float]] = {}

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
    now = time.time()
    attempts = [item for item in login_attempts.get(host, []) if now - item < 300]
    if len(attempts) >= 12:
        raise HTTPException(status_code=429, detail="Too many login attempts; try again later")
    with connect() as db:
        user = db.execute(statement("api_auth.user_select"), (payload.username,)).fetchone()
    if not user or not verify_password(payload.password, user["password_hash"]):
        attempts.append(now); login_attempts[host] = attempts
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    token = create_session(user["id"], user["password_hash"])
    if token is None:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    login_attempts.pop(host, None)
    set_session_cookie(response, token)
    return {"id": user["id"], "username": user["username"]}


@router.post("/api/auth/logout")
async def logout(response: Response, pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> dict[str, bool]:
    revoke_session(pinpilot_session)
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, samesite="lax", secure=os.getenv("PINPILOT_COOKIE_SECURE", "0") == "1")
    return {"ok": True}
