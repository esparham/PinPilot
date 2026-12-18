"""Built-in PinPilot device plugin: LED."""

from backend.plugins.runtime.driver_runtime import gpio_hooks

resolve, open_local = gpio_hooks(__file__)


class InterfaceLED:
    def __init__(self, options, context):
        initial = options["initial_value"]
        self.pwm = "pwm_write" in context.terminal_capabilities.get("SIGNAL", ())
        if not self.pwm and initial not in (0, 1):
            raise ValueError("Set initial brightness to 0 or 1 for an LED on a digital interface")
        self.context = context
        self.active_high = options["active_high"]
        self.value = 0
        self.last_brightness = 1
        self.write(initial)

    def write(self, brightness):
        duty = brightness if self.active_high else 1 - brightness
        capability, value = ("pwm_write", duty) if self.pwm and duty not in (0, 1) else ("digital_write", bool(duty))
        self.context.access(capability, {"SIGNAL": value})
        self.value = brightness
        if brightness:
            self.last_brightness = brightness
        self.context.publish({"value": float(brightness)})

    def run(self, operation, inputs):
        if operation == "_power":
            brightness = self.last_brightness if inputs["enabled"] else 0
        elif operation == "toggle":
            brightness = 0 if self.value else self.last_brightness
        elif operation in ("on", "off"):
            brightness = self.last_brightness if operation == "on" else 0
        elif operation == "set_brightness":
            brightness = inputs["brightness"]
        elif operation in ("brightness_up", "brightness_down"):
            step = 0.05 if operation == "brightness_up" else -0.05
            brightness = max(0, min(1, self.value + step))
        else:
            raise ValueError(f"Unsupported LED action: {operation}")
        self.write(brightness)

    def close(self):
        if self.value:
            try:
                self.write(0)
            except (ValueError, RuntimeError):
                # The interface can be offline while PinPilot removes the binding.
                pass


def open_device(kind, options, context):
    if context.access:
        return InterfaceLED(options, context)
    return open_local(kind, options, context)
