"""Static Raspberry Pi board profiles and standard header metadata."""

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
