"""Built-in PinPilot device plugin: LEDBoard (5 LEDs)."""
from backend.plugins.core import gpio_identifiers as ids
from backend.plugins.runtime.driver_runtime import gpio_hooks

resolve, open_device = gpio_hooks(__file__)
