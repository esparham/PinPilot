"""PinPilot virtual source: local system clock."""
from datetime import datetime

from backend.plugins.runtime.driver_runtime import source_hooks


ISO_TIME = "iso_time"
TIME = "time"
DATE = "date"
HOUR = "hour"
MINUTE = "minute"
WEEKDAY = "weekday"
TIMESTAMP = "timestamp"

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


def preview(kind, options):
    return ClockSource(options).pinpilot_state()


resolve, open_device = source_hooks(__file__, create_clock)
