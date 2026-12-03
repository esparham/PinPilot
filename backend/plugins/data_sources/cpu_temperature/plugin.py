"""PinPilot virtual source: Raspberry Pi CPU temperature."""
from pathlib import Path

from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, action, option, output

TEMPERATURE_C = "temperature_c"

TEMPERATURE = output(TEMPERATURE_C, "Temperature", FieldType.NUMBER, "°C")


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


PLUGIN = DevicePlugin(
    plugin_id="pinpilot-cpu-temperature",
    name="CPU temperature source",
    version="2.0.0",
    devices=(DeviceDefinition(
        kind="cpu_temperature",
        name="CPU temperature",
        direction=DeviceDirection.SOURCE,
        interface=DeviceInterface.VIRTUAL,
        pins=0,
        description="Reads CPU temperature from Linux thermal or hwmon sensor files.",
        options_schema=(option("path", "Temperature file (optional override)", FieldType.TEXT, "/sys/class/thermal/thermal_zone0/temp"),),
        outputs=(TEMPERATURE,),
        actions=({**action("read", "Read temperature"), "result": [TEMPERATURE]},),
        poll_interval_ms=2000,
        icon="🌡",
        factory=create_cpu_temperature,
    ),),
)
