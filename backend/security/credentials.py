"""Write-only credential management and server-side lookup."""

from backend.sql import statement

import base64
import hmac
import sqlite3
from contextlib import closing
from uuid import uuid4

from cryptography.fernet import Fernet, InvalidToken
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend.security.auth import require_user, secret_key
from backend.storage.db import connect

router = APIRouter(prefix="/api/credentials", dependencies=[Depends(require_user)])


class CredentialInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    secret: str | None = Field(default=None, min_length=1, max_length=16_384)


def cipher():
    key = hmac.digest(secret_key(), b"pinpilot:credentials:v1", "sha256")
    return Fernet(base64.urlsafe_b64encode(key))


def resolve_credential(ident):
    with closing(connect()) as db:
        row = db.execute(statement("credentials.resolve_credential_select"), (ident,)).fetchone()
    if row is None:
        raise ValueError("Saved credential is missing. Select a credential in Settings.")
    try:
        return cipher().decrypt(row["value"]).decode()
    except InvalidToken:
        raise ValueError("Saved credential could not be decrypted. Replace it in Settings.") from None


@router.get("")
def list_credentials(response: Response):
    response.headers["Cache-Control"] = "no-store"
    with closing(connect()) as db:
        return [dict(row) for row in db.execute(statement("credentials.list_credentials_select"))]


async def parse_credential(request, *, creating):
    try:
        data = CredentialInput.model_validate(await request.json())
        data.name = data.name.strip()
        if not data.name or (creating and data.secret is None):
            raise ValueError
    except ValueError:
        raise HTTPException(422, "Enter a credential name and, for new credentials, a secret value.") from None
    return data


def save_credential(ident, data, *, creating):
    encrypted = cipher().encrypt(data.secret.encode()) if data.secret is not None else None
    try:
        with closing(connect()) as db, db:
            if creating:
                db.execute(statement("credentials.save_credential_insert"), (ident, data.name, encrypted))
            elif not db.execute(statement("credentials.save_credential_update"),
                                (data.name, encrypted, ident)).rowcount:
                raise HTTPException(404, "Credential not found")
    except sqlite3.IntegrityError:
        raise HTTPException(409, "A credential already uses this name") from None
    return {"id": ident, "name": data.name}


@router.post("", status_code=201)
async def create_credential(request: Request):
    return await run_in_threadpool(save_credential, str(uuid4()), await parse_credential(request, creating=True),
                                   creating=True)


@router.put("/{ident}")
async def update_credential(ident: str, request: Request):
    return await run_in_threadpool(save_credential, ident, await parse_credential(request, creating=False),
                                   creating=False)


@router.delete("/{ident}", status_code=204)
def delete_credential(ident: str):
    with closing(connect()) as db, db:
        if not db.execute(statement("credentials.delete_credential_delete"), (ident,)).rowcount:
            raise HTTPException(404, "Credential not found")
    return Response(status_code=204)
