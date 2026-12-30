"""Stable MQTT update protocol and trial boot support for MicroPython."""

import hashlib
import os
import time
from binascii import hexlify, unhexlify

APP = "/pinpilot_app.py"
TRIAL = "/pinpilot_trial.py"
NEXT = "/.pinpilot-next"
UPLOAD = "/.pinpilot-upload"
CHUNK = 3072
MAX_IMAGE = 128 * 1024
watchdog = None
trial_deadline = None


def remove(path):
    try:
        os.remove(path)
    except OSError as exc:
        if exc.args[0] != 2:
            raise


def start_trial():
    global watchdog, trial_deadline
    import machine

    watchdog = machine.WDT(timeout=8000)
    trial_deadline = time.ticks_add(time.ticks_ms(), 25000)


def feed_trial():
    if time.ticks_diff(trial_deadline, time.ticks_ms()) > 0:
        watchdog.feed()


def file_digest(path):
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        while block := source.read(1024):
            digest.update(block)
    return hexlify(digest.digest()).decode()


def tag(key, *parts):
    # MicroPython's RP2 build provides SHA-256 but has no standard hmac module.
    # HMAC-SHA256 with a fixed 32-byte key and SHA-256's 64-byte block size.
    block = key + bytes(32)
    inner = hashlib.sha256(bytes(byte ^ 0x36 for byte in block))
    inner.update(":".join(str(part) for part in parts).encode())
    outer = hashlib.sha256(bytes(byte ^ 0x5C for byte in block))
    outer.update(inner.digest())
    return hexlify(outer.digest()).decode()


def matches(expected, supplied):
    if not isinstance(supplied, str) or len(supplied) != len(expected):
        return False
    difference = 0
    for a, b in zip(expected, supplied):
        difference |= ord(a) ^ ord(b)
    return difference == 0


class FirmwareUpdate:
    def __init__(self, key, reset, trial):
        self.key = key
        self.reset = reset
        self.trial = trial
        self.image = None
        self.config = None
        self.challenge = None
        self.upload = None
        self.restart = False

    def status(self, probe):
        if not isinstance(probe, str) or len(probe) != 32 or ":" in probe:
            raise ValueError("Invalid firmware status probe")
        if self.image is None:
            self.image = file_digest(TRIAL if self.trial else APP)
            self.config = tag(self.key, "config", file_digest("/settings.py"),
                              file_digest("/main.py"), file_digest("/pinpilot_ota.py"))
        # A status probe must not invalidate an upload already in progress.
        self.challenge = hexlify(os.urandom(16)).decode()
        return {"challenge": self.challenge, "image": self.image, "config": self.config, "trial": self.trial,
                "proof": tag(self.key, "status", probe, self.challenge, self.image, self.config, int(self.trial))}

    def request(self, values):
        operation = values["operation"]
        if operation == "status":
            return self.status(values["probe"])
        token = values["token"]
        if operation == "confirm" and self.trial:
            if token != self.challenge or not matches(tag(self.key, "confirm", token, self.image), values["proof"]):
                raise ValueError("Invalid firmware confirmation")
            os.rename(TRIAL, APP)
            self.restart = True
            return {}
        if self.trial:
            raise ValueError("Firmware trial is still running")
        if operation == "begin":
            size, image = values["size"], values["image"]
            if (type(size) is not int or not 0 < size <= MAX_IMAGE or not isinstance(image, str) or len(image) != 64
                    or token != self.challenge or not matches(tag(self.key, "begin", token, image, size), values["proof"])):
                raise ValueError("Invalid firmware update authorization")
            self.challenge = None
            self.upload = None
            with open(UPLOAD, "wb"):
                pass
            self.upload = (token, image, size, 0)
            return {"offset": 0}
        if self.upload is None or token != self.upload[0]:
            raise ValueError("Firmware upload has not started")
        _, image, size, offset = self.upload
        if operation == "write":
            data = values["data"]
            start = values["offset"]
            if not isinstance(data, str) or not 0 < len(data) <= CHUNK * 2 or type(start) is not int:
                raise ValueError("Invalid firmware chunk")
            block = unhexlify(data)
            if start == offset and offset + len(block) <= size:
                with open(UPLOAD, "ab") as target:
                    if target.write(block) != len(block):
                        raise OSError("Incomplete firmware write")
                offset += len(block)
                self.upload = (token, image, size, offset)
            elif start < 0 or start + len(block) != offset:
                raise ValueError("Invalid firmware chunk offset")
            return {"offset": offset}
        if operation == "commit":
            self.upload = None
            if offset != size or file_digest(UPLOAD) != image:
                remove(UPLOAD)
                raise ValueError("Firmware upload did not match the authorized image")
            os.rename(UPLOAD, NEXT)
            self.restart = True
            return {}
        raise ValueError("Unknown firmware update operation")

    def after_reply(self):
        if self.restart:
            self.reset()
