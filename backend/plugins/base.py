"""Contracts for PinPilot device plugins."""
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any, Literal, Sequence, TypedDict

if TYPE_CHECKING:
    from typing_extensions import Unpack

VALUE_CHANGED = "value_changed"
SAMPLED_READING = "__sampled_reading"


class DeviceDirection(str, Enum):
    """Roles that control device grouping and behavior."""

    INPUT = "input"
    OUTPUT = "output"
    SENSOR = "sensor"
    BUS = "bus"
    SOURCE = "source"
    BIDIRECTIONAL = "bidirectional"

    __str__ = str.__str__


class DeviceInterface(str, Enum):
    """Standard interface identifiers in the device catalog."""

    GPIO = "gpio"
    PWM_GPIO = "pwm_gpio"
    I2C = "i2c"
    SPI = "spi"
    VIRTUAL = "virtual"

    __str__ = str.__str__


class PinRole(str, Enum):
    """Standard pin roles understood by the board's GPIO routing checks."""

    DIGITAL = "digital"
    SOFTWARE_PWM = "software_pwm"
    I2C_SDA = "i2c_sda"
    I2C_SCL = "i2c_scl"
    SPI_MOSI = "spi_mosi"
    SPI_MISO = "spi_miso"
    SPI_SCLK = "spi_sclk"
    SPI_CE0 = "spi_ce0"
    UART_TX = "uart_tx"
    UART_RX = "uart_rx"

    __str__ = str.__str__


class FieldType(str, Enum):
    """Field type names used by plugin declarations."""

    BOOLEAN = "boolean"
    INTEGER = "integer"
    NUMBER = "number"
    TEXT = "text"
    STRING = "string"
    ARRAY = "array"
    OBJECT = "object"
    JSON = "json"
    SECRET = "secret"
    SELECT = "select"
    RADIO = "radio"
    MULTISELECT = "multiselect"
    TEXT_LIST = "text_list"
    NUMBER_LIST = "number_list"
    CODE = "code"

    __str__ = str.__str__


PluginText = str | dict[str, str]


class FieldChoice(TypedDict):
    value: Any
    label: PluginText


class FieldCondition(TypedDict):
    field: str
    equals: Any


class FieldOptions(TypedDict, total=False):
    help: PluginText
    placeholder: str
    language: str
    pattern: str
    min: int | float
    max: int | float
    step: int | float
    unit: str
    required: bool
    nullable: bool
    options: list[FieldChoice]
    show_if: FieldCondition
    fields: Sequence["FieldSpec"]
    items: "FieldValueSpec"
    raw_text: bool
    bind_entries: bool
    entry_label: PluginText
    workflow_only: bool
    multiline: bool
    saved_credential: bool
    history_mode: Literal["sampled", "published"]


class _FieldMetadata(FieldOptions, total=False):
    default: Any
    label: PluginText


class FieldValueSpec(_FieldMetadata):
    type: FieldType | str


class FieldSpec(FieldValueSpec):
    name: str


class _Capability(TypedDict):
    name: str
    label: PluginText


class ActionSpec(_Capability, total=False):
    parameters: Sequence[FieldSpec]
    result: Sequence[FieldSpec]
    dynamic_result: bool
    publish_result: bool
    inspection_only: bool
    hidden: bool
    local_only: bool
    interface_only: bool
    interface_capability: str
    sample_interval_ms: int
    always_sample: bool
    timeout_seconds: int


class EventSpec(_Capability, total=False):
    payload: Sequence[FieldSpec]
    sample_from_outputs: bool


@dataclass(frozen=True)
class DeviceDefinition:
    kind: str
    name: PluginText
    direction: DeviceDirection | Literal["input", "output", "sensor", "bus", "source", "bidirectional"]
    interface: DeviceInterface | str
    pins: int
    description: PluginText
    pin_roles: tuple[PinRole | str, ...] = ()
    options_schema: tuple[FieldSpec, ...] = ()
    pin_constraints: dict[str, Any] = field(default_factory=dict)
    events: tuple[EventSpec, ...] = ()
    actions: tuple[ActionSpec, ...] = ()
    outputs: tuple[FieldSpec, ...] = ()
    dynamic_outputs: bool = False
    #: A short glyph the UI shows for this device. Optional: the frontend falls
    #: back to a generic mark, so a plugin never needs a frontend edit to appear.
    icon: str = ""
    protocol: int = 1
    bundled: bool = False
    preview: bool = False
    setup_editor: str = ""
    panels: dict[str, str] = field(default_factory=dict)
    status: dict[str, Any] | None = None
    controls: tuple[dict[str, Any], ...] = ()
    pin_ui: dict[str, Any] = field(default_factory=dict)

    hardware_interface: dict[str, Any] | None = None
    terminals: tuple[dict[str, Any], ...] = ()
    pico_extensions: tuple[dict[str, Any], ...] = ()
    setup_help: dict[str, Any] | None = None
    translations: dict[str, dict[str, str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Treat a bare string as one pin role, rather than a tuple of characters.
        if isinstance(self.pin_roles, str):
            object.__setattr__(self, "pin_roles", (self.pin_roles,))
        # A single schema field is a common shorthand in hand-written plugins.
        if isinstance(self.options_schema, dict):
            object.__setattr__(self, "options_schema", (self.options_schema,))
        if (self.outputs and not any(action.get("publish_result") for action in self.actions)
                and not any(item.get("name") == VALUE_CHANGED for item in self.events)):
            object.__setattr__(self, "events", (*self.events, event(VALUE_CHANGED, "Value changed")))

    def public_dict(self) -> dict[str, Any]:
        direction = self.direction.value if isinstance(self.direction, DeviceDirection) else self.direction
        interface = self.interface.value if isinstance(self.interface, DeviceInterface) else self.interface
        return {"kind": self.kind, "name": self.name, "direction": direction,
                "interface": interface, "pins": self.pins, "description": self.description,
                "pin_roles": list(self.pin_roles), "options_schema": list(self.options_schema),
                "pin_constraints": self.pin_constraints,
                "events": list(self.events), "actions": list(self.actions),
                "outputs": list(self.outputs),
                "icon": self.icon, "virtual": self.pins == 0,
                "protocol": self.protocol, "bundled": self.bundled, "preview": self.preview, "panels": self.panels, "setup_editor": self.setup_editor,
                **({"status": self.status} if self.status is not None else {}),
                **({"controls": list(self.controls)} if self.controls else {}),
                **({"pin_ui": self.pin_ui} if self.pin_ui else {}),
                **({"hardware_interface": self.hardware_interface} if self.hardware_interface else {}),
                **({"terminals": list(self.terminals)} if self.terminals else {}),
                **({"pico_extensions": list(self.pico_extensions)} if self.pico_extensions else {}),
                **({"setup_help": self.setup_help} if self.setup_help else {}),
                **({"translations": self.translations} if self.translations else {})}


@dataclass(frozen=True)
class DevicePlugin:
    plugin_id: str
    name: str
    version: str
    devices: tuple[DeviceDefinition, ...]

    def __post_init__(self) -> None:
        # Allow concise one-device plugin declarations without a trailing comma.
        if isinstance(self.devices, DeviceDefinition):
            object.__setattr__(self, "devices", (self.devices,))


def option(name: str, label: str, kind: FieldType | str, default: Any, **extra: "Unpack[FieldOptions]") -> FieldSpec:
    return {"name": name, "label": label, "type": FieldType(kind).value, "default": default, **extra}


def event(name: str, label: str) -> EventSpec:
    return {"name": name, "label": label}


def action(name: str, label: str, parameters: tuple[FieldSpec, ...] = ()) -> ActionSpec:
    return {"name": name, "label": label, "parameters": list(parameters)}


def output(name: str, label: str, kind: FieldType | str, unit: str | None = None) -> FieldSpec:
    port: FieldSpec = {"name": name, "label": label, "type": FieldType(kind).value}
    if unit:
        port["unit"] = unit
    return port
