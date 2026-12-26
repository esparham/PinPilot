"""Authenticated official release catalog. Only signed metadata selects assets."""
import asyncio
import hashlib
import json
import re
import time
from typing import Literal

import httpx
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from pydantic import BaseModel, Field, field_validator

from backend.plugins import bundled
from backend.plugins.core.compatibility import compatibility_error, parse_requirement
from backend.plugins.core.state import PACKAGES

RELEASES = "https://github.com/esparham/PinPilot-Plugins/releases"
PUBLIC_KEY = Ed25519PublicKey.from_public_bytes(bytes.fromhex(
    "89aecd8521960b5115e2ec0e3897332e62114c3cb217764175eccadfe7a7cf42"
))
VERSION = r"^[0-9]+\.[0-9]+\.[0-9]+$"
_lock = asyncio.Lock()


class Entry(BaseModel):
    plugin_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,79}$")
    version: str = Field(pattern=VERSION, max_length=40)
    name: dict[str, str]
    description: dict[str, str]
    category: str
    protocol: int
    sdk: int
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    requires_pinpilot: str | None = None
    bundled_update: bool = False

    @field_validator("requires_pinpilot")
    @classmethod
    def validate_requirement(cls, value):
        if value is not None:
            parse_requirement(value)
        return value

    def compatibility_error(self):
        if self.requires_pinpilot is not None:
            return compatibility_error(parse_requirement(self.requires_pinpilot))
        return None

    def status(self, inventory=None):
        if self.protocol != 2 or self.sdk != 1 or self.compatibility_error():
            return "incompatible"
        current = PACKAGES.get(self.plugin_id)
        inventory = bundled.inventory() if inventory is None else inventory
        if self.bundled_update:
            baseline = inventory.get(self.plugin_id)
            if not baseline or not baseline[1] or not self.requires_pinpilot or (current and not current.builtin):
                return "incompatible"
            baseline_version = bundled.version_key(baseline[2].get("version"))
            current_version = bundled.version_key(current.metadata.get("version")) if current else ()
            if not baseline_version:
                return "incompatible"
            return "update" if bundled.version_key(self.version) > max(baseline_version, current_version) else "installed"
        if self.plugin_id in inventory:
            return "incompatible"
        if not current:
            return "available"
        version = current.metadata["version"]
        if current.builtin or not isinstance(version, str) or not re.fullmatch(VERSION, version) or len(version) > 40:
            return "incompatible"
        if tuple(map(int, version.split("."))) < tuple(map(int, self.version.split("."))):
            return "update"
        return "installed"

    def check(self, candidate):
        if candidate.id != self.plugin_id or candidate.metadata["version"] != self.version:
            raise ValueError("Package does not match the catalog")
        if self.requires_pinpilot is not None and candidate.requirement != parse_requirement(self.requires_pinpilot):
            raise ValueError("Package PinPilot version requirement does not match the catalog")
        if error := self.compatibility_error():
            raise ValueError(error)
        if self.status() not in ("available", "update"):
            raise ValueError("Plugin is already installed or incompatible")


class Catalog(BaseModel):
    schema_version: Literal[1] = Field(alias="schema")
    tag: str = Field(pattern=r"^catalog-[0-9]+-[0-9]+$")
    plugins: list[Entry]


_cache: Catalog | None = None
_expires = 0.0


def verify(data):
    try:
        envelope = json.loads(data)
        payload = envelope["payload"].encode()
        PUBLIC_KEY.verify(bytes.fromhex(envelope["signature"]), payload)
        catalog = Catalog.model_validate_json(payload)
        if len({p.plugin_id for p in catalog.plugins}) != len(catalog.plugins):
            raise ValueError("Duplicate ID")
        return catalog
    except (InvalidSignature, ValueError, TypeError, KeyError, AttributeError) as exc:
        raise ValueError("Invalid marketplace catalog or signature") from exc


async def download(path, limit):
    async with httpx.AsyncClient(timeout=30, follow_redirects=True, max_redirects=4) as client:
        async with client.stream("GET", f"{RELEASES}/{path}") as response:
            response.raise_for_status()
            body = bytearray()
            async for chunk in response.aiter_bytes():
                if len(body) + len(chunk) > limit:
                    raise ValueError("Marketplace download exceeds size limit")
                body.extend(chunk)
            return bytes(body)


async def catalog(refresh=False):
    global _cache, _expires
    async with _lock:
        if refresh or _cache is None or time.monotonic() >= _expires:
            _cache = verify(await download("latest/download/catalog.json", 1_000_000))
            _expires = time.monotonic() + 900
        return _cache


async def package(plugin_id, digest):
    index = await catalog()
    entry = next((p for p in index.plugins if p.plugin_id == plugin_id and p.sha256 == digest), None)
    if entry is None:
        raise ValueError("Plugin selection changed or incompatible. Refresh the marketplace.")
    if error := entry.compatibility_error():
        raise ValueError(error)
    if entry.status() not in ("available", "update"):
        raise ValueError("Plugin selection changed or incompatible. Refresh the marketplace.")
    archive = await download(f"download/{index.tag}/{entry.plugin_id}.pinpilot.zip", 10_000_000)
    if hashlib.sha256(archive).hexdigest() != entry.sha256:
        raise ValueError("Plugin checksum mismatch")
    return entry, archive
