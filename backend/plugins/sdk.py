"""Public SDK for PinPilot protocol v2 plugins."""

from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any, Callable, Literal, TypedDict

from backend.plugins.base import ActionSpec, EventSpec, FieldSpec
from backend.plugins.runtime.hardware_protocols import HardwareProtocols

script_output = ContextVar("script_output", default=None)
draft_action = ContextVar("draft_action", default=False)
PUBLISHED_READING = "__published_reading"


PinStateSource = Literal["commanded", "measured", "cached"]


class PinState(TypedDict, total=False):
    mode: Literal["addressable_led_output"]
    frequency_hz: int
    level: bool
    duty_cycle: float
    normalized_value: float
    voltage: float
    active: bool
    high_impedance: bool
    source: PinStateSource


class _PinStateSnapshotOptions(TypedDict, total=False):
    source: PinStateSource
    status: Literal["ready", "unavailable", "unsupported"]


class PinStateSnapshot(_PinStateSnapshotOptions):
    pins: dict[str, PinState]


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


class MQTTClaim(TypedDict):
    type: Literal["mqtt"]
    broker: str
    port: int
    topic: str


ResourceClaim = I2CClaim | SPIClaim | GPIOClaim | OSClaim | MQTTClaim


class ResolveOverrides(TypedDict, total=False):
    outputs: list[FieldSpec]
    actions: list[ActionSpec]
    events: list[EventSpec]
    resources: list[ResourceClaim]
    disabled_endpoints: list[str]
    disabled_capabilities: list[str]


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

    # Keys are declared terminal IDs. Read operations use None as the value.
    terminals: tuple[str, ...] = ()
    access: Callable[[str, dict[str, Any]], Any] | None = None
    terminal_capabilities: dict[str, list[str]] = field(default_factory=dict)


def gpio_hooks(entry):
    """Use PinPilot's stock GPIO and remote interface drivers for a supported kind."""
    from backend.plugins.runtime.driver_runtime import gpio_hooks as hooks

    return hooks(entry)
