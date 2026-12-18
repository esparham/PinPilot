"""Gpio API routes."""

from __future__ import annotations

import asyncio
import time
from uuid import uuid4
from fastapi import Depends, HTTPException
from gpiozero import DigitalInputDevice, DigitalOutputDevice
from backend.security.auth import require_user
from fastapi import APIRouter
from backend.runtime import service
from backend.api.models import GpioClaim, GpioWrite

router = APIRouter()


def owned_gpio_claim(ident, user):
    session = service.gpio_sessions.get(ident)
    if session is None or session["user"] != user["id"]:
        raise HTTPException(status_code=404, detail="GPIO claim not found")
    session["expires"] = time.monotonic() + 30
    return session


async def expire_gpio_claim(ident):
    while ident in service.gpio_sessions:
        session = service.gpio_sessions[ident]
        await asyncio.sleep(max(0, session["expires"] - time.monotonic()))
        if ident in service.gpio_sessions and session["expires"] <= time.monotonic():
            service.gpio_sessions.pop(ident)
            try:
                session["device"].close()
            finally:
                with service.manager._lock:
                    service.manager.release_resources(ident, [session["pin"]])


@router.post("/api/developer/gpio/claim", dependencies=[Depends(require_user)])
async def claim_developer_gpio(claim: GpioClaim, user=Depends(require_user)):
    ident = "developer-gpio-" + uuid4().hex
    try:
        with service.manager._lock:
            service.manager.allocate_pins(ident, [claim.pin], ["digital_in" if claim.direction == "input" else "digital_out"])
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    try:
        device = (DigitalInputDevice(claim.pin) if claim.direction == "input" else
                  DigitalOutputDevice(claim.pin, initial_value=claim.value))
        service.gpio_sessions[ident] = {"device": device, "pin": claim.pin, "direction": claim.direction,
                                "user": user["id"], "expires": time.monotonic() + 30, "lock": asyncio.Lock()}
        asyncio.create_task(expire_gpio_claim(ident))
        return {"id": ident, "pin": claim.pin, "direction": claim.direction, "gpio_mode": "mock" if service.manager.mock else "real",
                "value": bool(device.value) if claim.direction == "input" else claim.value}
    except Exception:
        service.manager.release_resources(ident, [claim.pin])
        raise


@router.put("/api/developer/gpio/{ident}", dependencies=[Depends(require_user)])
async def write_developer_gpio(ident: str, command: GpioWrite, user=Depends(require_user)):
    session = owned_gpio_claim(ident, user)
    if not session or session["direction"] != "output" or not isinstance(command.value, bool):
        raise HTTPException(status_code=404, detail="Output claim not found")
    async with session["lock"]:
        if ident not in service.gpio_sessions:
            raise HTTPException(status_code=404, detail="GPIO claim released")
        session["device"].value = command.value
        if command.pulse_ms:
            await asyncio.sleep(command.pulse_ms / 1000)
            if ident in service.gpio_sessions:
                session["device"].off()
        return {"value": bool(session["device"].value) if ident in service.gpio_sessions else False}


@router.get("/api/developer/gpio/{ident}", dependencies=[Depends(require_user)])
async def read_developer_gpio(ident: str, user=Depends(require_user)):
    session = owned_gpio_claim(ident, user)
    if not session:
        raise HTTPException(status_code=404, detail="GPIO claim not found")
    return {"value": bool(session["device"].value)}


@router.delete("/api/developer/gpio/{ident}", dependencies=[Depends(require_user)])
async def release_developer_gpio(ident: str, user=Depends(require_user)):
    owned_gpio_claim(ident, user)
    session = service.gpio_sessions.pop(ident, None)
    if session:
        try:
            session["device"].close()
        finally:
            with service.manager._lock:
                service.manager.release_resources(ident, [session["pin"]])
    return {"ok": True}
