"""Raspberry Pi board identification and conservative GPIO header metadata."""

from __future__ import annotations

import os
from pathlib import Path
import re
from struct import iter_unpack
from typing import Any

from backend.plugins.base import PinRole

BOARD_MODELS = {
    "pi-zero": ("Raspberry Pi Zero / Zero W", 40),
    "pi-zero-2": ("Raspberry Pi Zero 2 W", 40),
    "pi1-a": ("Raspberry Pi 1 Model A", 26),
    "pi1-a-plus": ("Raspberry Pi 1 Model A+", 40),
    "pi1-b": ("Raspberry Pi 1 Model B", 26),
    "pi1-b-plus": ("Raspberry Pi 1 Model B+", 40),
    "pi2-b": ("Raspberry Pi 2 Model B", 40),
    "pi3-a-plus": ("Raspberry Pi 3 Model A+", 40),
    "pi3-b": ("Raspberry Pi 3 Model B", 40),
    "pi3-b-plus": ("Raspberry Pi 3 Model B+", 40),
    "pi4-b": ("Raspberry Pi 4 Model B", 40),
    "pi4-400": ("Raspberry Pi 400", 40),
    "pi5": ("Raspberry Pi 5", 40),
}

HEADER_40 = [
    (1, "3V3", None), (2, "5V", None), (3, "GPIO2", 2), (4, "5V", None),
    (5, "GPIO3", 3), (6, "GND", None), (7, "GPIO4", 4), (8, "GPIO14", 14),
    (9, "GND", None), (10, "GPIO15", 15), (11, "GPIO17", 17), (12, "GPIO18", 18),
    (13, "GPIO27", 27), (14, "GND", None), (15, "GPIO22", 22), (16, "GPIO23", 23),
    (17, "3V3", None), (18, "GPIO24", 24), (19, "GPIO10", 10), (20, "GND", None),
    (21, "GPIO9", 9), (22, "GPIO25", 25), (23, "GPIO11", 11), (24, "GPIO8", 8),
    (25, "GND", None), (26, "GPIO7", 7), (27, "GPIO0_ID_SD", 0), (28, "GPIO1_ID_SC", 1),
    (29, "GPIO5", 5), (30, "GND", None), (31, "GPIO6", 6), (32, "GPIO12", 12),
    (33, "GPIO13", 13), (34, "GND", None), (35, "GPIO19", 19), (36, "GPIO16", 16),
    (37, "GPIO26", 26), (38, "GPIO20", 20), (39, "GND", None), (40, "GPIO21", 21),
]

# Safe, commonly routed functions for the standard header. Alternate mappings
# vary by SoC; users can choose documented bus routes, never arbitrary GPIOs.
FUNCTIONS: dict[int, list[str]] = {pin: ["digital_in", "digital_out", PinRole.SOFTWARE_PWM.value] for pin in range(2, 28)}
for pin, role in {
    2: PinRole.I2C_SDA, 3: PinRole.I2C_SCL,
    10: PinRole.SPI_MOSI, 9: PinRole.SPI_MISO, 11: PinRole.SPI_SCLK, 8: PinRole.SPI_CE0,
    14: PinRole.UART_TX, 15: PinRole.UART_RX,
}.items():
    FUNCTIONS[pin].append(role.value)
FUNCTIONS[7].append("spi_ce1")
for pin in (12, 13, 18, 19): FUNCTIONS[pin].append("hardware_pwm")
FUNCTIONS[0] = ["id_eeprom_sda"]
FUNCTIONS[1] = ["id_eeprom_scl"]
ROUTED_PIN_ROLES = set(PinRole) - {PinRole.DIGITAL}

# Display labels are independent of the functions PinPilot can configure.
HEADER_SIGNALS = {
    0: "ID_SD", 1: "ID_SC", 2: "SDA", 3: "SCL", 4: "GPCLK0",
    7: "CE1", 8: "CE0", 9: "MISO", 10: "MOSI", 11: "SCLK",
    12: "PWM", 13: "PWM", 14: "TXD", 15: "RXD", 18: "PWM", 19: "PWM",
}
BCM2711_SIGNALS = {
    12: "PWM0", 13: "PWM1", 18: "PCM_CLK", 19: "PCM_FS", 20: "PCM_DIN", 21: "PCM_DOUT",
}
BOARD_SIGNALS = {
    "pi4-b": BCM2711_SIGNALS,
    "pi4-400": BCM2711_SIGNALS,
    "pi5": {
        12: "PWM0_CHAN0", 13: "PWM0_CHAN1", 14: "TXD0", 15: "RXD0",
        18: "I2S0_SCLK", 19: "I2S0_WS", 20: "I2S0_SDI0", 21: "I2S0_SDO0",
    },
}


def _read_model() -> str | None:
    override = os.getenv("PINPILOT_BOARD_MODEL")
    if override:
        return override
    for path in ("/proc/device-tree/model", "/sys/firmware/devicetree/base/model"):
        try:
            value = Path(path).read_bytes().decode("utf-8", "ignore").replace("\x00", "").strip()
            if value:
                return value
        except OSError:
            pass
    return None


def _match_model(text: str | None) -> str | None:
    if not text:
        return None
    lowered = text.lower()
    if "raspberry pi zero 2" in lowered: return "pi-zero-2"
    if "raspberry pi zero" in lowered: return "pi-zero"
    if "raspberry pi 5" in lowered: return "pi5"
    if "raspberry pi 400" in lowered: return "pi4-400"
    if "raspberry pi 4" in lowered: return "pi4-b"
    if "raspberry pi 3 model b plus" in lowered or "raspberry pi 3 model b+" in lowered: return "pi3-b-plus"
    if "raspberry pi 3 model a plus" in lowered or "raspberry pi 3 model a+" in lowered: return "pi3-a-plus"
    if "raspberry pi 3" in lowered: return "pi3-b"
    if "raspberry pi 2" in lowered: return "pi2-b"
    if "model a plus" in lowered or "model a+" in lowered: return "pi1-a-plus"
    if "model b plus" in lowered or "model b+" in lowered: return "pi1-b-plus"
    if "model a" in lowered: return "pi1-a"
    if "model b" in lowered: return "pi1-b"
    return None


def board_info(selected_model: str | None = None, *, software_pwm: bool = True) -> dict[str, Any]:
    detected_text = _read_model()
    detected_key = _match_model(detected_text)
    key = selected_model if selected_model in BOARD_MODELS else detected_key
    if key:
        name, header_size = BOARD_MODELS[key]
        detected = bool(detected_key)
    else:
        name, header_size, key, detected = detected_text or "Generic Linux host", 40, "generic", False
    signals = {**HEADER_SIGNALS, **BOARD_SIGNALS.get(key, {})}
    pin_rows = []
    for physical, label, bcm in HEADER_40[:header_size]:
        pin_rows.append({
            "physical": physical, "label": label, "bcm": bcm,
            "kind": "gpio" if bcm is not None else ("ground" if label == "GND" else "power"),
            "signal": signals.get(bcm) if bcm is not None else None,
            "functions": [role for role in FUNCTIONS.get(bcm, []) if software_pwm or role != PinRole.SOFTWARE_PWM] if bcm is not None else [],
            "reserved": bcm in (0, 1) if bcm is not None else True,
        })
    return {"model": key, "name": name, "detected_model": detected_text, "detected": detected, "header_size": header_size, "pins": pin_rows}


def default_i2c_pins(board):
    return [next((pin["bcm"] for pin in board["pins"] if role in pin["functions"]), None)
            for role in (PinRole.I2C_SDA, PinRole.I2C_SCL)]


def _dt_property(path):
    try:
        return path.read_bytes()
    except OSError:
        return b""


def _dt_cells(path):
    data = _dt_property(path)
    return [value for (value,) in iter_unpack(">I", data)] if len(data) % 4 == 0 else []


def _i2c_adapter_pins(node, phandles, header_gpio):
    if b"i2c-gpio" in _dt_property(node / "compatible").split(b"\0"):
        cells = _dt_cells(node / "gpios") or (
            _dt_cells(node / "sda-gpios") + _dt_cells(node / "scl-gpios"))
        if len(cells) == 6 and header_gpio and phandles.get(cells[0]) == phandles.get(cells[3]) == header_gpio:
            return cells[1], cells[4]
        return ()
    for handle in _dt_cells(node / "pinctrl-0"):
        group = phandles.get(handle)
        if group is None:
            continue
        pins = _dt_cells(group / "brcm,pins")
        if not pins:
            declared = (_dt_property(group / "pins") or
                        _dt_property(group / "pin-sda" / "pins") + _dt_property(group / "pin-scl" / "pins"))
            names = declared.rstrip(b"\0").split(b"\0")
            if all(re.fullmatch(rb"gpio[0-9]+", name) for name in names):
                pins = [int(name[4:]) for name in names]
        if len(pins) == 2:
            return pins
    return ()


def i2c_header_routes(board, *, mock=False, tree=Path("/sys/firmware/devicetree/base"),
                      adapters=Path("/sys/bus/i2c/devices"), dev=Path("/dev")):
    if mock:
        return [{"bus": 1, "pins": default_i2c_pins(board)}]
    nodes = [(int(adapter.name[4:]), adapter / "of_node") for adapter in adapters.glob("i2c-*")
             if adapter.name[4:].isdigit() and (dev / adapter.name).exists() and (adapter / "of_node").is_dir()]
    if not nodes:
        return []
    phandles = {cells[0]: path.parent for path in tree.rglob("phandle") if (cells := _dt_cells(path)) and len(cells) == 1}
    gpio_path = _dt_property(tree / "__symbols__" / "gpio").rstrip(b"\0").decode(errors="replace")
    header_gpio = tree / gpio_path.lstrip("/") if gpio_path else None
    available = {pin["bcm"] for pin in board["pins"] if pin["bcm"] is not None and not pin["reserved"]}
    return [{"bus": bus, "pins": list(pins)} for bus, node in sorted(nodes)
            if len(set(pins := _i2c_adapter_pins(node, phandles, header_gpio))) == 2 and available.issuperset(pins)]


def validate_pin_use(board: dict[str, Any], pin: int, role: PinRole | str = PinRole.DIGITAL) -> None:
    row = next((p for p in board["pins"] if p["bcm"] == pin), None)
    if not row:
        raise ValueError(f"BCM GPIO {pin} is not exposed on the selected {board['header_size']}-pin header")
    if row["reserved"]:
        raise ValueError(f"BCM GPIO {pin} is reserved for HAT identification")
    if role == PinRole.SOFTWARE_PWM and role not in row["functions"]:
        raise ValueError("The active GPIO driver cannot provide software PWM. Install or enable a PWM-capable driver such as lgpio and restart PinPilot.")
    if role in ROUTED_PIN_ROLES and role not in row["functions"]:
        raise ValueError(f"BCM GPIO {pin} does not support {role} on the selected board's standard header mapping")
