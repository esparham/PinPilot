"""Built-in PinPilot device plugin: Custom SPI device."""
from backend.plugins.driver_runtime import gpio_hooks

resolve, open_device = gpio_hooks(__file__)
