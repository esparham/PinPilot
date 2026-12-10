"""Built-in PinPilot device plugin: Rotary encoder (KY-040)."""
from backend.plugins.driver_runtime import gpio_hooks

resolve, open_device = gpio_hooks(__file__)
