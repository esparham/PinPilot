from gpiozero import DigitalOutputDevice


class ShiftRegister:
    def __init__(self, pins, access=None, emit=None):
        self.access = access
        self.emit = emit
        self.lines = []
        self.bits = [False] * 8
        try:
            for pin in pins:
                self.lines.append(DigitalOutputDevice(pin))
            self.shift(self.bits)
        except Exception:
            self.close()
            raise

    def shift(self, bits):
        if self.access:
            byte = sum(int(value) << index for index, value in enumerate(bits))
            self.access("shift_write", {"SER": byte, "SRCLK": "clock", "RCLK": "latch"})
            return
        data, clock, latch = self.lines
        latch.off()
        for value in reversed(bits):
            clock.off()
            if value:
                data.on()
            else:
                data.off()
            clock.on()
        latch.on()

    def exchange(self, capability, values):
        if capability != "digital_write" or any(type(value) is not bool for value in values.values()):
            raise ValueError("Expected digital output values")
        bits = self.bits.copy()
        for pin, value in values.items():
            bits[int(pin[1:])] = value
        self.shift(bits)
        previous = self.bits
        self.bits = bits
        if self.emit:
            for i, (old, new) in enumerate(zip(previous, bits)):
                if old != new:
                    self.emit("output_changed", {"pin": f"Q{i}", "previous": old, "value": new})

    def read_pin_states(self):
        return {"source": "commanded", "pins": {f"Q{i}": {"level": value} for i, value in enumerate(self.bits)}}

    def run(self, operation, inputs):
        return {"latched_outputs": {f"Q{index}": value for index, value in enumerate(self.bits)}}

    def close(self):
        for line in reversed(self.lines):
            line.close()


def open_device(kind, options, context):
    return ShiftRegister(context.pins, context.access, context.emit)
