from gpiozero import DigitalOutputDevice


class OutputInterface:
    def __init__(self, context):
        self.context = context
        self.pin = DigitalOutputDevice(context.pins[0], initial_value=True)
        self.outputs = dict.fromkeys(("Q0", "Q1", "Q2"), False)

    def exchange(self, capability, values):
        if capability != "digital_write":
            raise ValueError(f"Unknown capability: {capability}")
        for pin, value in values.items():
            previous = self.outputs[pin]
            self.outputs[pin] = value
            if previous != value:
                self.context.emit("output_changed", {"pin": pin, "previous": previous, "value": value})

    def read_pin_states(self):
        return {"source": "commanded", "pins": {pin: {"level": value} for pin, value in self.outputs.items()}}

    def close(self):
        self.pin.close()


def open_device(kind, options, context):
    return OutputInterface(context)
