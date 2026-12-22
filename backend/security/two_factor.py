"""Standard authenticator TOTP enrollment and one-use recovery codes.

Call verification and state mutations inside a BEGIN IMMEDIATE transaction so a
code cannot be accepted by concurrent logins or raced against a factor change.
"""
import base64
import hashlib
import hmac
import json
import re
import secrets
import time

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.hashes import SHA1
from cryptography.hazmat.primitives.twofactor.totp import TOTP
from fastapi import HTTPException

from backend.security.auth import secret_key
from backend.sql import statement


def factor_cipher():
    return Fernet(base64.urlsafe_b64encode(hmac.digest(secret_key(), b"pinpilot:2fa:v1", "sha256")))


def totp(secret):
    return TOTP(secret, 6, SHA1(), 30)


def matching_counter(secret, code, last_counter=-1):
    if not re.fullmatch(r"[0-9]{6}", code):
        return None
    current = int(time.time()) // 30
    generator = totp(secret)
    for counter in (current, current - 1, current + 1):
        if counter > last_counter and counter >= 0 and hmac.compare_digest(generator.generate(counter * 30), code.encode()):
            return counter
    return None


def recovery_hash(code):
    normalized = code.lower().replace("-", "").replace(" ", "")
    return hashlib.sha256(normalized.encode()).hexdigest()


def new_recovery_codes():
    codes = ["-".join(re.findall(r".{8}", secrets.token_hex(16))) for _ in range(10)]
    return codes, json.dumps([recovery_hash(code) for code in codes])


def subjects(username, host):
    return (hashlib.sha256(f"account:{username}".encode()).hexdigest(),
            hashlib.sha256(f"host:{host}".encode()).hexdigest())


def check_attempts(db, keys):
    if db.execute(statement("two_factor.limited"), (*keys, int(time.time()) - 300)).fetchone():
        raise HTTPException(429, "Too many authentication attempts; try again in five minutes.")


def failed_auth(db, keys):
    now = int(time.time())
    db.execute(statement("two_factor.expire_failures"), (now - 300,))
    for key in keys:
        db.execute(statement("two_factor.fail"), (key, now))
    # Persist failed attempts before raising; the caller's transaction then rolls back.
    db.commit()
    raise HTTPException(401, "Incorrect password or verification code.")


def verify_factor(db, user_id, code):
    state = db.execute(statement("two_factor.state"), (user_id,)).fetchone()
    if not state or not state["secret"]:
        return False
    hashes = json.loads(state["recovery_hashes"])
    digest = recovery_hash(code)
    match = next((value for value in hashes if hmac.compare_digest(value, digest)), None)
    if match is not None:
        hashes.remove(match)
        db.execute(statement("two_factor.recovery"), (json.dumps(hashes), user_id))
        return True
    try:
        secret = factor_cipher().decrypt(state["secret"])
    except InvalidToken:
        raise HTTPException(503, "The authenticator key is unavailable. Use a recovery code or local administrator recovery.") from None
    counter = matching_counter(secret, code.replace(" ", ""), state["last_counter"])
    if counter is None:
        return False
    db.execute(statement("two_factor.counter"), (counter, user_id))
    return True
