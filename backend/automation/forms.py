"""Form definitions, published snapshots, answer validation, and wait checkpoints."""

import json
import math
import os
import re
from datetime import date, time
from urllib.parse import urlsplit
from contextlib import closing
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.security.credentials import cipher
from backend.sql import statement
from backend.storage.db import connect

FORM_TRIGGER = "__form_submission"
MAX_SUBMISSION_BYTES = 64_000
Choice = Annotated[str, Field(min_length=1, max_length=120)]


class FormField(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str = Field(pattern=r"^[a-zA-Z][a-zA-Z0-9_]{0,63}$")
    kind: Literal["text", "textarea", "number", "checkbox", "select", "radio", "multiple",
                  "email", "date", "time", "heading", "paragraph", "divider"]
    label: str = Field(max_length=100)
    help: str = Field(default="", max_length=1000)
    required: bool = False
    options: list[Choice] = Field(default_factory=list, max_length=30)

    @property
    def layout(self):
        return self.kind in {"heading", "paragraph", "divider"}


class FormDesign(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=1500)
    access: Literal["link", "admin"] = "link"
    fields: list[FormField] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def unique_keys(self):
        if len({field.key for field in self.fields}) != len(self.fields):
            raise ValueError("Field keys must be unique")
        return self

    def validate_publication(self):
        if not self.title.strip() or not any(not field.layout for field in self.fields):
            raise ValueError("Enter a title and add at least one answer field.")
        for field in self.fields:
            if field.kind != "divider" and not field.label.strip():
                raise ValueError("Enter a label for every field.")
            if field.kind in {"select", "radio", "multiple"} and (
                not field.options or any(not option.strip() for option in field.options)
                or len(set(field.options)) != len(field.options)
            ):
                raise ValueError(f"Enter unique choices for '{field.label}'.")

    def answers(self, values):
        fields = {field.key: field for field in self.fields if not field.layout}
        if not isinstance(values, dict) or values.keys() - fields.keys():
            raise ValueError("The answers do not match this form.")
        result = {}
        for key, field in fields.items():
            value = values.get(key)
            empty = value is None or value == "" or value == []
            if empty and not field.required:
                result[key] = False if field.kind == "checkbox" else [] if field.kind == "multiple" else None
                continue
            valid = not empty
            if field.kind == "checkbox":
                valid = type(value) is bool and (value or not field.required)
            elif field.kind == "number":
                valid = type(value) in (float, int) and abs(value) <= 1e15 and math.isfinite(value)
            elif field.kind == "multiple":
                valid = (isinstance(value, list) and 0 < len(value) <= len(field.options)
                         and all(isinstance(item, str) and item in field.options for item in value)
                         and len(set(value)) == len(value))
            elif isinstance(value, str) and value.strip() and len(value) <= (4000 if field.kind == "textarea" else 500):
                if field.kind in {"radio", "select"}:
                    valid = value in field.options
                elif field.kind == "email":
                    valid = bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value))
                elif field.kind in {"date", "time"}:
                    try:
                        parsed = (date if field.kind == "date" else time).fromisoformat(value)
                        valid = parsed.isoformat() == value or (field.kind == "time" and parsed.isoformat() == value + ":00")
                    except ValueError:
                        valid = False
            else:
                valid = False
            if not valid:
                raise ValueError(f"Enter a valid answer for '{field.label}'.")
            result[key] = value
        return result


def public_form_origin():
    origin = os.getenv("PINPILOT_FORM_ORIGIN", "").rstrip("/")
    try:
        parts = urlsplit(origin)
        if (parts.scheme in {"http", "https"} and parts.hostname and not parts.username
                and parts.password is None and not (parts.path or parts.query or parts.fragment)):
            return origin
    except ValueError:
        pass
    return ""


def published_form(form_id):
    if not isinstance(form_id, str):
        raise ValueError("Select a published form.")
    with closing(connect()) as db:
        row = db.execute(statement("forms.get"), (form_id,)).fetchone()
    if not row or not row["published_json"]:
        raise ValueError("Select a published form.")
    return FormDesign.model_validate_json(row["published_json"]), row["public_key"]


def save_checkpoint(workflow_id, checkpoint):
    encoded = json.dumps(checkpoint, ensure_ascii=True, allow_nan=False).encode()
    if len(encoded) > 8_000_000:
        raise ValueError("Form wait checkpoint exceeds the size limit.")
    encrypted = cipher().encrypt(encoded)
    with closing(connect()) as db, db:
        db.execute(statement("forms.checkpoint_save"), (workflow_id, encrypted))


def delete_checkpoint(workflow_id):
    with closing(connect()) as db, db:
        db.execute(statement("forms.checkpoint_delete"), (workflow_id,))
