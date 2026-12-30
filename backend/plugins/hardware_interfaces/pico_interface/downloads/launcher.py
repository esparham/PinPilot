"""USB-installed entry point for the PinPilot MQTT app."""

import machine
import os

from pinpilot_ota import NEXT, TRIAL, remove, start_trial

# A trial that did not promote itself before reset is discarded.
remove(TRIAL)
try:
    os.rename(NEXT, TRIAL)
except OSError as exc:
    if exc.args[0] != 2:
        raise
    import pinpilot_app
else:
    start_trial()
    try:
        import pinpilot_trial
    finally:
        machine.reset()
