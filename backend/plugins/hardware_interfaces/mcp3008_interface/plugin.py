from gpiozero import MCP3008

from backend.plugins.runtime.interface_drivers import InterfaceSPI


def resolve(kind, options):
    return {"resources": [{"type": "spi", "bus": 0, "chip_select": options["chip_select"]}]}


class Converter:
    def __init__(self, chip_select, context):
        self.chip_select = chip_select
        self.channels = {}
        self.spi = InterfaceSPI(context) if context.access else None

    def exchange(self, capability, values):
        if capability != "analog_read":
            raise ValueError("Expected analog read")
        if self.spi:
            return {endpoint: self.spi.adc(int(endpoint[2:])) for endpoint in values}
        readings = {}
        for endpoint in values:
            if endpoint not in self.channels:
                self.channels[endpoint] = MCP3008(channel=int(endpoint[2:]), port=0, device=self.chip_select)
            readings[endpoint] = self.channels[endpoint].value
        return readings

    def read_pin_states(self):
        values = self.exchange("analog_read", dict.fromkeys(f"CH{i}" for i in range(8)))
        return {"source": "measured", "pins": {pin: {"normalized_value": value} for pin, value in values.items()}}

    def run(self, operation, inputs):
        return {"channels": self.exchange("analog_read", dict.fromkeys(f"CH{i}" for i in range(8)))}

    def close(self):
        for channel in self.channels.values():
            channel.close()


def open_device(kind, options, context):
    return Converter(options["chip_select"], context)
