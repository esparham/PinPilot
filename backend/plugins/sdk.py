"""Public SDK for PinPilot protocol v2 plugins."""

from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any, Callable, Literal, TypedDict

from backend.plugins.base import ActionSpec, EventSpec, FieldSpec

script_output = ContextVar("script_output", default=None)
PUBLISHED_READING = "__published_reading"


class _BusPins(TypedDict, total=False):
    lines: list[int]
    exclusive: list[int]


class I2CClaim(_BusPins):
    type: Literal["i2c"]
    bus: int
    address: int


class SPIClaim(_BusPins):
    type: Literal["spi"]
    bus: int
    chip_select: int


class GPIOClaim(TypedDict):
    type: Literal["gpio"]
    pin: int


class _OSPins(TypedDict, total=False):
    pins: list[int]


class OSClaim(_OSPins):
    type: Literal["os"]
    path: str


ResourceClaim = I2CClaim | SPIClaim | GPIOClaim | OSClaim


class ResolveOverrides(TypedDict, total=False):
    outputs: list[FieldSpec]
    actions: list[ActionSpec]
    events: list[EventSpec]
    resources: list[ResourceClaim]
    poll_interval_ms: int


@dataclass(frozen=True)
class Context:
    instance_id: str
    pins: list[int]
    resources: list[ResourceClaim]
    mock: bool
    publish: Callable[[dict[str, Any]], None]
    emit: Callable[[str, dict[str, Any]], None]
    publish_status: Callable[[dict[str, Any]], None] = lambda values: None
    publish_reading: Callable[[dict[str, Any]], None] = lambda values: None
