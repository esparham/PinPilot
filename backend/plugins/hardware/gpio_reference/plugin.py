from gpiozero import Button, LED
from backend.plugins import gpio_identifiers as ids


class LEDDevice:
    def __init__(self, options, context):
        self.context = context
        self.led = LED(context.pins[0], initial_value=options["initial"])
        context.publish({"enabled": bool(self.led.value)})

    def invoke(self, name, parameters):
        self.led.value = parameters["enabled"]
        self.context.publish({"enabled": bool(self.led.value)})

    def close(self):
        self.led.close()


class ButtonDevice:
    def __init__(self, options, context):
        self.context = context
        self.button = Button(context.pins[0], pull_up=options["pull_up"])
        self.pull_up = options["pull_up"]
        self.button.when_pressed = self.pressed
        self.button.when_released = self.released
        context.publish({ids.PRESSED: self.button.is_pressed})

    def pressed(self):
        self.context.publish({ids.PRESSED: True})
        self.context.emit(ids.PRESSED, {})

    def released(self):
        self.context.publish({ids.PRESSED: False})
        self.context.emit(ids.RELEASED, {})

    def invoke(self, name, parameters):
        if not self.context.mock:
            raise ValueError("Simulation requires mock GPIO")
        self.button.pin.drive_high() if parameters["enabled"] != self.pull_up else self.button.pin.drive_low()

    def close(self):
        self.button.close()


def open_device(kind, options, context):
    return (ButtonDevice if kind == "button_v2" else LEDDevice)(options, context)
