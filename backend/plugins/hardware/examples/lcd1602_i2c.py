"""Third-party plugin for a common PCF8574-backed HD44780 16x2 LCD.

Uses PinPilot's existing smbus2 dependency; no extra Python package is required.
The backpack mapping used here is the common P0=RS, P1=RW, P2=E, P3=backlight,
P4..P7=D4..D7 layout. Some backpacks use a different mapping.
"""
import time

from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, option

WRITE_TEXT = "write_text"
SET_BACKLIGHT = "set_backlight"


class LCD1602Runtime:
    RS = 0x01
    ENABLE = 0x04
    BACKLIGHT = 0x08

    def __init__(self, bus, address, backlight):
        self.bus = bus
        self.address = address
        self.backlight_enabled = bool(backlight)
        self.text = ""
        time.sleep(0.05)
        # HD44780 4-bit mode initialization sequence.
        self._write_nibble(0x03)
        time.sleep(0.005)
        self._write_nibble(0x03)
        time.sleep(0.0002)
        self._write_nibble(0x03)
        self._write_nibble(0x02)
        self._command(0x28)  # 4-bit, 2-line, 5x8 font
        self._command(0x0C)  # display on, cursor off
        self._command(0x06)  # increment cursor
        self._command(0x01)  # clear display
        time.sleep(0.002)

    def _backlight_bits(self):
        return self.BACKLIGHT if self.backlight_enabled else 0

    def _expander_write(self, value):
        self.bus.write_byte(self.address, value | self._backlight_bits())

    def _pulse_enable(self, value):
        self._expander_write(value | self.ENABLE)
        time.sleep(0.0005)
        self._expander_write(value & ~self.ENABLE)
        time.sleep(0.0001)

    def _write_nibble(self, nibble, data=False):
        value = (nibble & 0x0F) << 4
        if data:
            value |= self.RS
        self._pulse_enable(value)

    def _write_byte(self, value, data=False):
        self._write_nibble(value >> 4, data)
        self._write_nibble(value & 0x0F, data)

    def _command(self, value):
        self._write_byte(value, data=False)
        if value in (0x01, 0x02):
            time.sleep(0.002)

    def _write_char(self, character):
        codepoint = ord(character)
        # The HD44780 ROM is not Unicode; replace non-Latin-1 characters safely.
        self._write_byte(codepoint if codepoint <= 0xFF else ord("?"), data=True)

    def pinpilot_action(self, name, parameters):
        if name == SET_BACKLIGHT:
            self.backlight_enabled = bool(parameters["enabled"])
            self._expander_write(0)
            return
        if name != WRITE_TEXT:
            raise ValueError(f"Unsupported LCD action: {name}")
        self.text = str(parameters["text"])[:33]
        lines = self.text.replace("\r\n", "\n").replace("\r", "\n").split("\n", 1)
        for row, address in enumerate((0x80, 0xC0)):
            self._command(address)
            line = lines[row] if row < len(lines) else ""
            for character in (line[:16].ljust(16)):
                self._write_char(character)

    def pinpilot_state(self):
        return {"text": self.text}

    def close(self):
        try:
            self.backlight_enabled = False
            self._expander_write(0)
        finally:
            self.bus.close()


def create_lcd(*, pins, options, on_event):
    # pins are [SDA, SCL]; Linux exposes the selected bus as /dev/i2c-N.
    from smbus2 import SMBus

    bus = SMBus(int(options.get("bus", 1)))
    try:
        return LCD1602Runtime(bus, int(options.get("address", 0x27)), options.get("backlight", True))
    except Exception:
        bus.close()
        raise


PLUGIN = DevicePlugin(
    plugin_id="example-lcd1602-i2c",
    name="16×2 I²C LCD",
    version="1.0.0",
    devices=(DeviceDefinition(
        kind="example_lcd1602_i2c",
        name="16×2 LCD Module Display with I²C Interface",
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.I2C,
        pins=2,
        description="HD44780 character display connected through a PCF8574 I²C backpack.",
        pin_roles=(PinRole.I2C_SDA, PinRole.I2C_SCL),
        pin_constraints={"fixed_bcm": [2, 3]},
        options_schema=(
            option("bus", "I²C bus", FieldType.INTEGER, 1, min=0, max=10),
            option("address", "I²C address", FieldType.INTEGER, 39, min=3, max=119),
            option("backlight", "Backlight enabled", FieldType.BOOLEAN, True),
        ),
        actions=(
            action(WRITE_TEXT, "Write text", (option("text", "Text (max 32 characters)", FieldType.TEXT, "Hello PinPilot"),)),
            action(SET_BACKLIGHT, "Set backlight", (option("enabled", "Backlight enabled", FieldType.BOOLEAN, True),)),
        ),
        factory=create_lcd,
    ),),
)
