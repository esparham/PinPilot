"""Built-in PinPilot device plugin: Relay module."""
from backend.plugins.runtime.driver_runtime import gpio_hooks

resolve, open_device = gpio_hooks(__file__)
