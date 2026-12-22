"""PinPilot ASGI application composition."""

import logging
from uuid import uuid4
from pathlib import Path

import socketio
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from backend.runtime import service
from backend.api import auth, dashboards, devices, gpio, plugins, sources, system, webhooks
from backend.api.static import PinPilotStaticFiles
from backend.security.credentials import router as credentials_router
from backend.runtime.diagnostics import router as diagnostics_router

version_file = Path(__file__).with_name("VERSION")
api = FastAPI(
    title="PinPilot",
    version=version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else "0.2.0",
    lifespan=service.lifespan,
)


@api.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    reference = uuid4().hex[:12]
    logging.getLogger(__name__).error("Request failed [%s]: %s %s", reference, request.method,
                                    request.url.path, exc_info=(type(exc), exc, exc.__traceback__))
    return JSONResponse(status_code=500, content={
        "detail": f"The server could not complete this request. Open Diagnostics and search for reference {reference}.",
        "error_reference": reference,
    })


for router in (
    diagnostics_router, credentials_router, service.sensor_history.router,
    system.router, auth.router, dashboards.router, gpio.router, plugins.router, sources.router,
    devices.router, webhooks.router, service.workflows.router, service.state_machines.router,
):
    api.include_router(router)

api.add_middleware(
    CORSMiddleware,
    allow_origins=service.configured_origins.split(",") if service.configured_origins else ["*"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

static_dir = Path(__file__).resolve().parent.parent / "frontend" / ".output" / "public"
if static_dir.is_dir():
    api.mount("/", PinPilotStaticFiles(directory=static_dir, html=True), name="frontend")
app = socketio.ASGIApp(service.sio, other_asgi_app=api)
