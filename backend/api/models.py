"""REST request payloads."""

from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field
from backend.security.auth import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, USERNAME_PATTERN
from backend.devices.board_data import BOARD_MODELS
from backend.plugins.core.interfaces import InterfaceBinding

class SetupPayload(BaseModel):
    username: str = Field(pattern=USERNAME_PATTERN)
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)


class LoginPayload(BaseModel):
    username: str = Field(max_length=64)
    password: str = Field(max_length=MAX_PASSWORD_LENGTH)
    code: str = Field(default="", max_length=64)


class TwoFactorPayload(BaseModel):
    password: str = Field(max_length=MAX_PASSWORD_LENGTH)
    code: str = Field(default="", max_length=64)


class FactoryResetPayload(TwoFactorPayload):
    confirmation: Literal["RESET"]


class DeviceConfig(BaseModel):
    connection: InterfaceBinding | None = None
    workflow_only: bool = False
    name: str = Field(min_length=1, max_length=100)
    kind: str
    pin: int | None = Field(default=None, ge=0, le=53)
    pins: list[int] | None = None
    options: dict[str, Any] = Field(default_factory=dict)


class DeviceCreate(DeviceConfig):
    copy_source_id: str | None = None


class HttpPreviewPayload(BaseModel):
    options: dict[str, Any]
    instance_id: str | None = None


class PackagePreviewPayload(HttpPreviewPayload):
    input: Any = None
    parameters: dict[str, Any] | None = None


class HttpResolvePayload(BaseModel):
    """Re-evaluate field mappings against a body the client already fetched."""

    options: dict[str, Any]
    data: Any = None


class HttpTransformPayload(BaseModel):
    """Evaluate a custom JS transform against a response the user already fetched."""

    code: str = Field(default="", max_length=20_000)
    data: Any = None


class DeviceCommand(BaseModel):
    value: Any


class GpioClaim(BaseModel):
    pin: int = Field(ge=0, le=27)
    direction: str = Field(pattern="^(input|output)$")
    value: bool = False


class GpioWrite(BaseModel):
    value: bool
    pulse_ms: int = Field(default=0, ge=0, le=5000)


class DeviceAction(BaseModel):
    action: str = Field(min_length=1, max_length=80)
    parameters: dict[str, Any] = Field(default_factory=dict)


class BoardSelection(BaseModel):
    model: str = Field(pattern="^(" + "|".join(BOARD_MODELS) + ")$")


class BusTransaction(BaseModel):
    operation: str = Field(pattern="^(read|write|transfer)$")
    register_address: int = Field(alias="register", ge=0, le=255)
    value: int | None = Field(default=None, ge=0, le=255)
    length: int = Field(default=1, ge=1, le=32)


class AiModelsPayload(BaseModel):
    provider: str
    credential_id: str = Field(default="", max_length=200)
    base_url: str = Field(default="", max_length=2048)
