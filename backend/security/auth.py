"""Small first-run administrator auth with signed, HttpOnly cookie sessions."""

from __future__ import annotations

from backend.sql import statement

import base64
import hashlib
import hmac
import os
import secrets
import time
from pathlib import Path
from contextlib import closing, nullcontext
from typing import Any
from uuid import uuid4

from fastapi import Cookie, HTTPException, Request, status

from backend.storage.db import connect

COOKIE_NAME = "pinpilot_session"
SESSION_SECONDS = 60 * 60 * 24 * 14
USERNAME_PATTERN = r"^[a-zA-Z0-9_.-]{3,64}$"
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 256


def web_setup_enabled() -> bool:
    return os.getenv("PINPILOT_WEB_SETUP", "1") == "1"


def secret_key() -> bytes:
    configured = os.getenv("PINPILOT_SECRET_KEY")
    if configured:
        return configured.encode()
    path = Path(os.getenv("PINPILOT_SECRET_FILE", str(Path(__file__).resolve().parents[1] / "data" / "secret.key")))
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        return path.read_bytes()
    except FileNotFoundError:
        value = secrets.token_bytes(32)
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(value)
            return value
        except FileExistsError:
            return path.read_bytes()


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"pbkdf2_sha256${base64.urlsafe_b64encode(salt).decode()}${base64.urlsafe_b64encode(digest).decode()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, salt, expected = encoded.split("$", 2)
        return algorithm == "pbkdf2_sha256" and hmac.compare_digest(hash_password(password, base64.urlsafe_b64decode(salt)).split("$")[-1], expected)
    except (ValueError, TypeError):
        return False


def create_first_admin(username: str, password_hash: str) -> str | None:
    with connect() as db:
        db.execute(statement("auth.create_first_admin_begin"))
        if db.execute(statement("auth.create_first_admin_select")).fetchone():
            return None
        user_id = str(uuid4())
        db.execute(statement("auth.create_first_admin_insert"), (user_id, username, password_hash))
    return user_id


def create_session(user_id: str, password_hash: str, *, connection=None) -> str | None:
    expiry = str(int(time.time()) + SESSION_SECONDS)
    nonce = secrets.token_urlsafe(24)
    payload = f"{user_id}.{expiry}.{nonce}"
    signature = hmac.new(secret_key(), payload.encode(), hashlib.sha256).hexdigest()
    token = f"{payload}.{signature}"
    token_hash = hashlib.sha256(nonce.encode()).hexdigest()
    with nullcontext(connection) if connection is not None else closing(connect()) as db:
        inserted = db.execute(
            statement("auth.create_session_insert"),
            (token_hash, int(expiry), user_id, password_hash),
        )
        if connection is None:
            db.commit()
    return token if inserted.rowcount else None


def session_user(token: str | None, *, connection=None) -> dict[str, Any] | None:
    if not token:
        return None
    try:
        user_id, expiry, nonce, signature = token.split(".", 3)
        payload = f"{user_id}.{expiry}.{nonce}"
        expected = hmac.new(secret_key(), payload.encode(), hashlib.sha256).hexdigest()
        if int(expiry) < time.time() or not hmac.compare_digest(signature, expected):
            return None
        token_hash = hashlib.sha256(nonce.encode()).hexdigest()
        with nullcontext(connection) if connection is not None else closing(connect()) as db:
            row = db.execute(statement("auth.session_user_select"), (user_id, token_hash, int(time.time()))).fetchone()
        return dict(row) if row else None
    except (ValueError, OSError):
        return None


def revoke_session(token: str | None) -> None:
    if not token:
        return
    try:
        nonce = token.split(".", 3)[2]
        token_hash = hashlib.sha256(nonce.encode()).hexdigest()
        with connect() as db:
            db.execute(statement("auth.revoke_session_delete"), (token_hash,))
    except (IndexError, OSError):
        pass


def require_user(pinpilot_session: str | None = Cookie(default=None, alias=COOKIE_NAME)) -> dict[str, Any]:
    user = session_user(pinpilot_session)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return user


def socket_is_authenticated(environ: dict[str, Any]) -> bool:
    from http.cookies import SimpleCookie
    cookie = SimpleCookie()
    cookie.load(environ.get("HTTP_COOKIE", ""))
    morsel = cookie.get(COOKIE_NAME)
    return bool(morsel and session_user(morsel.value))
