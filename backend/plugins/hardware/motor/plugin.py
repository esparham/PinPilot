"""Built-in PinPilot device plugin: DC motor driver."""
from backend.plugins.runtime.driver_runtime import gpio_hooks

resolve, open_device = gpio_hooks(__file__)
