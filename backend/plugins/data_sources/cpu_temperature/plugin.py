"""PinPilot virtual source: Raspberry Pi CPU temperature."""
from pathlib import Path

from backend.plugins.runtime.driver_runtime import source_hooks


TEMPERATURE_C = "temperature_c"

class CpuTemperatureSource:
    def __init__(self, options):
        self.path = Path(options.get("path", "/sys/class/thermal/thermal_zone0/temp"))

    def pinpilot_state(self):
        candidates = [self.path]
        candidates.extend(sorted(Path("/sys/class/hwmon").glob("hwmon*/temp*_input")))
        for path in candidates:
            try:
                raw = float(path.read_text(encoding="utf-8").strip())
                return {TEMPERATURE_C: raw / 1000 if raw > 1000 else raw, "available": True}
            except (OSError, ValueError):
                continue
        return {TEMPERATURE_C: None, "available": False}

    def pinpilot_action(self, name, parameters):
        reading = self.pinpilot_state()
        if not reading["available"]:
            raise ValueError("No CPU temperature reading is available on this host.")
        return {TEMPERATURE_C: reading[TEMPERATURE_C]}


def create_cpu_temperature(*, pins, options, on_event):
    return CpuTemperatureSource(options)


def preview(kind, options):
    return CpuTemperatureSource(options).pinpilot_state()


resolve, open_device = source_hooks(__file__, create_cpu_temperature)
