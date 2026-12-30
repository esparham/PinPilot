"""Install the bundled PinPilot app over the board's MQTT request channel."""

import hashlib
import hmac
import time
from uuid import uuid4

from .downloads.pinpilot_ota import CHUNK, MAX_IMAGE
from .firmware import usb_options
from .settings import LAUNCHER, MAIN, OTA, firmware_settings

USB_REQUIRED = "Connect the Pico by USB and run MQTT setup once to enable wireless firmware updates."
UNAVAILABLE = "Pico is unavailable"


def update_channel(pico):
    if pico.options["transport"] != "mqtt" or pico.context.mock:
        raise ValueError("Wireless firmware updates require a real Pico connected over MQTT")
    if "firmware_update" not in pico.transfer("hello", {}).get("capabilities", ()):
        raise ValueError(USB_REQUIRED)

    options = usb_options(pico.context.instance_id, pico.options)

    def tag(*parts):
        message = ":".join(str(part) for part in parts).encode()
        return hmac.digest(options["update_key"], message, "sha256").hex()

    config = tag("config", hashlib.sha256(firmware_settings(options).encode()).hexdigest(),
                 hashlib.sha256(LAUNCHER.read_bytes()).hexdigest(), hashlib.sha256(OTA.read_bytes()).hexdigest())

    def request(operation, **values):
        return pico.transfer("firmware_update", {"operation": operation, **values})

    def status():
        probe = uuid4().hex
        state = request("status", probe=probe)
        if (not isinstance(state, dict) or type(state.get("trial")) is not bool
                or not all(isinstance(state.get(field), str) and state[field].isascii() and len(state[field]) == length
                           for field, length in (("challenge", 32), ("image", 64), ("config", 64), ("proof", 64)))):
            raise ValueError("Invalid Pico firmware status")
        challenge = state["challenge"]
        expected = tag("status", probe, challenge, state["image"], state["config"], int(state["trial"]))
        if not hmac.compare_digest(expected, state["proof"]):
            raise ValueError(USB_REQUIRED)
        if not hmac.compare_digest(config, state["config"]):
            raise ValueError("Pico settings or its USB-installed updater have changed. Run USB setup to synchronize them.")
        return state

    return request, status, tag


def available(pico):
    try:
        _, status, _ = update_channel(pico)
        status()
    except (ValueError, OSError):
        return False
    return True


def install(pico):
    request, status, tag = update_channel(pico)
    image = MAIN.read_bytes()
    if not 0 < len(image) <= MAX_IMAGE:
        raise ValueError("The bundled Pico app exceeds the wireless update size limit")
    digest = hashlib.sha256(image).hexdigest()

    def reconnecting_request(operation, **values):
        try:
            return request(operation, **values)
        except ValueError as exc:
            if str(exc) != UNAVAILABLE:
                raise
            # The board can reboot before its acknowledgement reaches the host.
            return None

    state = status()
    if not state["trial"] and state["image"] == digest:
        return

    if not state["trial"]:
        token = state["challenge"]
        request("begin", token=token, size=len(image), image=digest,
                proof=tag("begin", token, digest, len(image)))
        deadline = time.monotonic() + 16
        for offset in range(0, len(image), CHUNK):
            if time.monotonic() > deadline:
                raise ValueError("Pico firmware transfer timed out. Try again.")
            block = image[offset:offset + CHUNK]
            values = {"token": token, "offset": offset, "data": block.hex()}
            reply = reconnecting_request("write", **values)
            if reply is None:
                reply = request("write", **values)
            if reply["offset"] != offset + len(block):
                raise ValueError("Pico did not acknowledge the firmware chunk")
        reconnecting_request("commit", token=token)

    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if state and state["image"] == digest:
            if not state["trial"]:
                return
            token = state["challenge"]
            reconnecting_request("confirm", token=token, proof=tag("confirm", token, digest))
        time.sleep(0.5)
        try:
            state = status()
        except ValueError as exc:
            if str(exc) != UNAVAILABLE:
                raise
            state = None
    raise ValueError("The Pico did not confirm the new firmware after restarting. Check its connection or use USB setup.")
