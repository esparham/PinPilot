from gpiozero import Button, LED
from backend.plugins.core import gpio_identifiers as ids
from backend.plugins.runtime.interface_drivers import InterfaceSwitch


class LEDDevice:
    def __init__(self, options, context):
        self.context = context
        self.led = None if context.access else LED(context.pins[0], initial_value=options["initial"])
        self.set_enabled(options["initial"])

    def run(self, name, parameters):
        self.set_enabled(parameters["enabled"])

    def set_enabled(self, enabled):
        if self.led is None:
            self.context.access("digital_write", {"SIGNAL": enabled})
        else:
            self.led.value = enabled
        self.context.publish({"enabled": enabled})

    def close(self):
        if self.led is not None:
            self.led.close()
        else:
            self.set_enabled(False)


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

    def run(self, name, parameters):
        if not self.context.mock:
            raise ValueError("Simulation requires mock GPIO")
        self.button.pin.drive_high() if parameters["enabled"] != self.pull_up else self.button.pin.drive_low()

    def close(self):
        self.button.close()


def open_device(kind, options, context):
    if kind == "button_v2" and context.access:
        return InterfaceSwitch(kind, options, context)
    return (ButtonDevice if kind == "button_v2" else LEDDevice)(options, context)
