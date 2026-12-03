"""PinPilot virtual source: local system clock."""
from datetime import datetime

from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, action, option, output

ISO_TIME = "iso_time"
TIME = "time"
DATE = "date"
HOUR = "hour"
MINUTE = "minute"
WEEKDAY = "weekday"
TIMESTAMP = "timestamp"

PORTS = (
    output(ISO_TIME, "ISO timestamp", FieldType.TEXT),
    output(TIME, "Time (HH:MM:SS)", FieldType.TEXT),
    output(DATE, "Date", FieldType.TEXT),
    output(HOUR, "Hour", FieldType.INTEGER),
    output(MINUTE, "Minute", FieldType.INTEGER),
    output(WEEKDAY, "Weekday", FieldType.TEXT),
    output(TIMESTAMP, "Unix timestamp", FieldType.NUMBER, "s"),
)


class ClockSource:
    def __init__(self, options):
        self.timezone = options.get("timezone", "local")

    def pinpilot_state(self):
        now = datetime.now().astimezone()
        if self.timezone == "utc":
            from datetime import timezone
            now = datetime.now(timezone.utc)
        return {
            ISO_TIME: now.isoformat(timespec="seconds"),
            TIME: now.strftime("%H:%M:%S"),
            DATE: now.strftime("%Y-%m-%d"),
            HOUR: now.hour,
            MINUTE: now.minute,
            WEEKDAY: now.strftime("%A"),
            TIMESTAMP: now.timestamp(),
        }

    def pinpilot_action(self, name, parameters):
        return self.pinpilot_state()


def create_clock(*, pins, options, on_event):
    return ClockSource(options)


PLUGIN = DevicePlugin(
    plugin_id="pinpilot-system-clock",
    name="System clock source",
    version="2.0.0",
    devices=(DeviceDefinition(
        kind="system_clock",
        name="System clock",
        direction=DeviceDirection.SOURCE,
        interface=DeviceInterface.VIRTUAL,
        pins=0,
        description="Publishes the host's local or UTC clock as typed data outputs.",
        options_schema=(option("timezone", "Timezone", FieldType.TEXT, "local"),),
        outputs=PORTS,
        actions=({**action("read", "Read time"), "result": list(PORTS)},),
        poll_interval_ms=1000,
        icon="◷",
        factory=create_clock,
    ),),
)
