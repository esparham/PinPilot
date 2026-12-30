"""Private, per-device record of the last uploaded firmware files."""
import hmac

from backend.plugins.core.contracts import fields, resolve_credentials
from backend.plugins.core.options import coerce_options
from backend.security.auth import secret_key
from .settings import firmware_files, firmware_settings


def normalized(schema, raw):
    return fields(schema, coerce_options(schema, resolve_credentials(schema, raw)))


def key(device_id):
    return "pico.firmware." + device_id


def update_key(device_id):
    return hmac.digest(secret_key(), b"pinpilot/pico/ota/v1:" + device_id.encode(), "sha256")


def usb_options(device_id, options):
    if options["transport"] != "mqtt":
        return options
    return {**options, "update_key": update_key(device_id)}


def fingerprint(device_id, options):
    # Keep even password-derived digests private and scoped to this installation.
    files = firmware_files(options)
    payload = b"\0".join((key(device_id).encode(), firmware_settings(usb_options(device_id, options)).encode(),
                          *(file.read_bytes() for file in files.values())))
    return hmac.digest(secret_key(), payload, "sha256").hex()


def status(device_id, options, installed):
    if installed is None:
        return "unknown"
    return "current" if hmac.compare_digest(installed, fingerprint(device_id, options)) else "required"
