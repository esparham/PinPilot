"""Authenticated, user-owned dashboard layouts and widget bindings."""

from contextlib import closing
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.security.auth import require_user
from backend.sql import statement
from backend.storage.db import connect

router = APIRouter(prefix="/api/dashboards")


class Widget(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    id: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=120)
    kind: Literal["number", "gauge", "chart", "status", "text", "control", "action", "workflow"]
    target_id: str = Field(min_length=1, max_length=100)
    binding: str = Field(default="", max_length=1000)
    width: int = Field(default=1, ge=1, le=4)
    height: int = Field(default=1, ge=1, le=3)
    minimum: float = 0
    maximum: float = 100
    hours: float = Field(default=24, ge=5 / 60, le=168)

    @model_validator(mode="after")
    def validate_widget(self):
        if self.kind != "workflow" and not self.binding:
            raise ValueError("A device widget must have a binding")
        if self.kind == "gauge" and self.minimum >= self.maximum:
            raise ValueError("Gauge maximum must exceed minimum")
        return self


class Dashboard(BaseModel):
    name: str = Field(min_length=1, max_length=120, pattern=r"\S")
    widgets: list[Widget] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def unique_widgets(self):
        if len({widget.id for widget in self.widgets}) != len(self.widgets):
            raise ValueError("Widget IDs must be unique")
        return self


@router.get("")
def list_dashboards(user=Depends(require_user)):
    with closing(connect()) as db:
        return [{"id": row["id"], **Dashboard.model_validate_json(row["layout_json"]).model_dump()}
                for row in db.execute(statement("dashboards.list"), (user["id"],))]


@router.post("", status_code=201)
def create_dashboard(payload: Dashboard, user=Depends(require_user)):
    dashboard_id = str(uuid4())
    with closing(connect()) as db, db:
        db.execute(statement("dashboards.create"), (dashboard_id, user["id"], payload.model_dump_json()))
    return {"id": dashboard_id, **payload.model_dump()}


@router.put("/{dashboard_id}")
def update_dashboard(dashboard_id: str, payload: Dashboard, user=Depends(require_user)):
    with closing(connect()) as db, db:
        if not db.execute(statement("dashboards.update"), (payload.model_dump_json(), dashboard_id, user["id"])).rowcount:
            raise HTTPException(404, "Dashboard not found")
    return {"id": dashboard_id, **payload.model_dump()}


@router.delete("/{dashboard_id}", status_code=204)
def delete_dashboard(dashboard_id: str, user=Depends(require_user)):
    with closing(connect()) as db, db:
        if not db.execute(statement("dashboards.delete"), (dashboard_id, user["id"])).rowcount:
            raise HTTPException(404, "Dashboard not found")
