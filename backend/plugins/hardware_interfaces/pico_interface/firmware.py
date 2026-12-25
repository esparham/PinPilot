"""Private, per-device record of the last uploaded firmware files."""
import hmac
from pathlib import Path

from backend.plugins.core.contracts import fields, resolve_credentials
from backend.plugins.core.options import coerce_options
from backend.security.auth import secret_key
from . import firmware_settings

MAIN = Path(__file__).with_name("downloads") / "main.py"


def normalized(schema, raw):
    return fields(schema, coerce_options(schema, resolve_credentials(schema, raw)))


def key(device_id):
    return "pico.firmware." + device_id


def fingerprint(device_id, options):
    # Keep even password-derived digests private and scoped to this installation.
    payload = b"\0".join((key(device_id).encode(), MAIN.read_bytes(), firmware_settings(options).encode()))
    return hmac.digest(secret_key(), payload, "sha256").hex()


def status(device_id, options, installed):
    if installed is None:
        return "unknown"
    return "current" if hmac.compare_digest(installed, fingerprint(device_id, options)) else "required"
