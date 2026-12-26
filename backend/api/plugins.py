"""Plugins API routes."""

from __future__ import annotations

from backend.sql import statement
import asyncio
import httpx
import logging
import zipfile
import json
from typing import Any
from fastapi import Depends, HTTPException, Request, Response
from fastapi.responses import FileResponse
from pydantic import ValidationError
from backend.security.auth import require_user
from backend.storage.db import connect
from backend.plugins import plugin_errors, plugin_summaries
from backend.plugins import PLUGIN_ERRORS, REJECTED_PACKAGES, check_package, package_directory, refresh_plugins
from backend.plugins import v2
from backend.plugins import bundled, development, marketplace
from backend.automation.workflows import coerce_binding
from fastapi import APIRouter
from backend.runtime import service
from backend.api.models import PackagePreviewPayload

import shutil
import subprocess

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/api/plugins", dependencies=[Depends(require_user)])
async def list_plugins() -> dict[str, Any]:
    return {"plugins": plugin_summaries(), "errors": plugin_errors(),
            "retired_timers": json.loads(service.get_setting("retired_plugin_timers") or "[]")}


@router.post("/api/plugins/{plugin_id}/copy", dependencies=[Depends(require_user)])
async def copy_plugin(plugin_id: str):
    async with service.package_lock:
        package = v2.PACKAGES.get(plugin_id)
        try:
            if package is not None:
                return await asyncio.to_thread(development.copy_package, package)
            if root := REJECTED_PACKAGES.get(plugin_id):
                return await asyncio.to_thread(development.imported_draft, root)
            raise HTTPException(status_code=404, detail="Plugin source is unavailable")
        except (ValueError, KeyError, TypeError, OSError) as exc:
            raise HTTPException(status_code=422, detail=development.issue(exc)["message"]) from exc


@router.post("/api/plugin-development/{operation}", dependencies=[Depends(require_user)])
async def develop_plugin(operation: str, request: Request):
    if operation not in {"validate", "export", "test", "resolve", "preview", "import"}:
        raise HTTPException(status_code=404, detail="Unknown plugin development operation")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > development.DRAFT_LIMIT:
            raise HTTPException(status_code=413, detail="Plugin draft exceeds 1 MB")
        body.extend(chunk)
    try:
        if operation == "import":
            return await asyncio.to_thread(development.import_archive, body)
        if operation == "resolve":
            payload = development.DraftConfiguration.model_validate_json(body)
            return await asyncio.to_thread(development.resolve_draft, payload)
        if operation == "preview":
            payload = development.DraftConfiguration.model_validate_json(body)
            return await asyncio.to_thread(development.preview_draft, payload)
        if operation == "test":
            payload = development.DraftTest.model_validate_json(body)
            if service.plugin_test_lock.locked():
                raise HTTPException(status_code=409, detail="Another plugin draft test is running")
            async with service.plugin_test_lock:
                return await asyncio.to_thread(development.run_test, payload, service.manager.board)
        payload = development.DraftFiles.model_validate_json(body)
        result = await asyncio.to_thread(development.validate, payload.files, export=operation == "export")
        if isinstance(result, bytes):
            return Response(result, media_type="application/zip")
        return result
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail="Invalid plugin draft request") from exc
    except (SyntaxError, ValueError, TypeError, KeyError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
        raise HTTPException(status_code=422, detail=development.issue(exc)) from exc


@router.post("/api/plugin-packages", status_code=201, dependencies=[Depends(require_user)])
async def install_package(request: Request):
    archive = bytearray()
    async for chunk in request.stream():
        if len(archive) + len(chunk) > 10_000_000:
            raise HTTPException(status_code=413, detail="Package exceeds 10 MB")
        archive.extend(chunk)

    return await install_archive(archive)


@router.get("/api/marketplace", dependencies=[Depends(require_user)])
async def marketplace_plugins(refresh: bool = False):
    try:
        index = await marketplace.catalog(refresh)
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, "Cannot retrieve a verified marketplace catalog") from exc
    inventory = await asyncio.to_thread(bundled.inventory)
    return [dict(entry.model_dump(), status=entry.status(inventory)) for entry in index.plugins]


@router.post("/api/marketplace/{plugin_id}/install", dependencies=[Depends(require_user)])
async def marketplace_install(plugin_id: str, sha256: str):
    try:
        entry, archive = await marketplace.package(plugin_id, sha256)
    except httpx.HTTPError as exc:
        raise HTTPException(502, "Cannot download plugin from GitHub") from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return await install_archive(archive, entry)


@router.get("/api/marketplace/bundled", dependencies=[Depends(require_user)])
async def marketplace_bundled():
    return await asyncio.to_thread(lambda: list(bundled.listings(bundled.inventory())))


@router.post("/api/marketplace/{plugin_id}/repair", dependencies=[Depends(require_user)])
async def marketplace_repair(plugin_id: str):
    async with service.package_lock:
        entry = (await asyncio.to_thread(bundled.inventory)).get(plugin_id)
        if entry is None or entry[1] is None:
            raise HTTPException(404, "No bundled recovery copy for this plugin")
        original, backup, _ = entry

        def repair():
            candidate = v2.Package(backup, builtin=True)
            candidate.require_compatible()
            check_package(candidate)
            try:
                candidate.call("ping")
            finally:
                candidate.close()
            try:
                activate_package(candidate, lambda: bundled.activate_recovery(plugin_id))
            except Exception:
                candidate.close()
                raise
            return candidate

        try:
            candidate = await asyncio.to_thread(repair)
        except (KeyError, ValueError, TypeError, OSError, RuntimeError) as exc:
            raise HTTPException(422, str(exc)) from exc
        previous = v2.PACKAGES.get(plugin_id)
        v2.register(candidate)
        refresh_plugins()
        if previous and previous.root.parent == bundled.state_directory():
            await asyncio.to_thread(shutil.rmtree, previous.root, ignore_errors=True)
        for issue in PLUGIN_ERRORS[:]:
            if issue["file"] in {str(root / "plugin.json") for root in (original, backup)}:
                PLUGIN_ERRORS.remove(issue)
    return {"repaired": plugin_id}


def activate_package(candidate, commit):
    previous = v2.PACKAGES.get(candidate.id)
    kinds = previous.devices if previous else candidate.devices
    rows = [row for row in service.stored_devices() if row["kind"] in kinds]
    for row in rows:
        service.require_disconnected(row["id"], on_upgrade=True)
        kind = row["kind"]
        if kind not in candidate.devices:
            raise ValueError(f"Upgrade removes configured kind '{kind}'")
        options = json.loads(row["config_json"]).get("options", {})
        candidate.resolve(kind, options)
    opened = []
    try:
        for row in rows:
            service.manager.remove(row["id"])
        for row in rows:
            opened.append(row["id"])
            ident = row["id"]
            config = json.loads(row["config_json"])
            service.manager.add_device(ident, row["kind"], config, lambda event, ident=ident: service.button_callback(ident, event), candidate)
        commit()
    except Exception:
        candidate.close()
        for ident in opened:
            service.manager.remove(ident)
        for row in rows if previous else ():
            ident = row["id"]
            try:
                service.manager.add_device(ident, row["kind"], json.loads(row["config_json"]),
                                   lambda event, ident=ident: service.button_callback(ident, event), previous)
            except Exception as exc:
                service.restore_errors[ident] = str(exc)
                logger.exception("Could not restore device after failed upgrade")
        raise
    for ident in opened:
        service.restore_errors.pop(ident, None)


async def install_archive(archive, entry=None):
    def check(candidate):
        if entry:
            entry.check(candidate)
        check_package(candidate)

    async with service.package_lock:
        try:
            builtin = bool(entry and entry.bundled_update)
            root = bundled.state_directory() if builtin else package_directory()
            package = await asyncio.to_thread(v2.install, root, archive, check, activate_package, builtin=builtin)
            previous = v2.PACKAGES.get(package.id)
            v2.register(package)
            REJECTED_PACKAGES.pop(package.id, None)
            refresh_plugins()
            if previous and previous.root.parent == root:
                await asyncio.to_thread(shutil.rmtree, previous.root, ignore_errors=True)
        except (KeyError, ValueError, TypeError, OSError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"plugins": plugin_summaries(), "errors": plugin_errors(),
            "retired_timers": json.loads(service.get_setting("retired_plugin_timers") or "[]")}


@router.get("/api/plugin-assets/{plugin_id}/{asset:path}")
async def plugin_asset(plugin_id: str, asset: str):
    package = v2.PACKAGES.get(plugin_id)
    if not package:
        raise HTTPException(status_code=404)
    try:
        root = (package.root / "web").resolve()
        path = v2._path(root, asset).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError()
    except ValueError:
        raise HTTPException(status_code=404)
    return FileResponse(path, headers={
        "Content-Security-Policy": "sandbox allow-scripts; default-src 'none'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'",
        "X-Content-Type-Options": "nosniff", "Cache-Control": "no-cache",
    })


@router.get("/api/plugin-downloads/{plugin_id}/{filename}", dependencies=[Depends(require_user)])
async def plugin_download(plugin_id: str, filename: str):
    package = v2.PACKAGES.get(plugin_id)
    if package is None:
        raise HTTPException(status_code=404)
    try:
        path = package.download_path(filename)
    except (KeyError, ValueError):
        raise HTTPException(status_code=404) from None
    return FileResponse(path, filename=filename, media_type="application/octet-stream",
                        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"})


@router.post("/api/plugin-packages/preview/{kind}", dependencies=[Depends(require_user)])
async def preview_package(kind: str, payload: PackagePreviewPayload):
    package = v2.KINDS.get(kind)
    if not package:
        raise HTTPException(status_code=404, detail="Package device not found")
    raw_options = payload.options
    instance_id = payload.instance_id
    if instance_id:
        row = next((device for device in service.stored_devices() if device["id"] == instance_id and device["kind"] == kind), None)
        if not row:
            raise HTTPException(status_code=404, detail="Instance not found")
        saved = json.loads(row["config_json"]).get("options", {})
        raw_options = v2.merge_options(package.public_schema(kind), saved, raw_options)
    try:
        preview_args = {"input": payload.input} if kind == "script_source" else {}
        if kind == "ai_source" and payload.parameters is not None:
            action = next(item for item in package.contract(kind).actions if item["name"] == "generate")
            parameters = dict(payload.parameters)
            if "prompt" in parameters:
                parameters["prompt"] = coerce_binding("prompt", parameters["prompt"], "text")
            preview_args["parameters"] = v2.action_inputs(action, parameters)
        return await asyncio.to_thread(package.preview, kind, raw_options, **preview_args)
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=v2.redact(package.public_schema(kind), raw_options, str(exc))) from exc


@router.delete("/api/plugins/{plugin_id}", dependencies=[Depends(require_user), Depends(service.device_mutation)])
async def uninstall_plugin(plugin_id: str) -> dict[str, str]:
    plugin = next((item for item in plugin_summaries() if item["plugin_id"] == plugin_id), None)
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")
    if plugin["builtin"]:
        raise HTTPException(status_code=400, detail="Built-in plugins cannot be removed")
    kinds = [device["kind"] for device in plugin["devices"]]
    if kinds:
        placeholders = ",".join("?" for _ in kinds)
        with connect() as db:
            count = db.execute(statement("api_plugins.uninstall_plugin_select").format(placeholders=placeholders), kinds).fetchone()[0]
        if count:
            raise HTTPException(status_code=409, detail="Remove configured devices from this plugin before uninstalling it")
    package = v2.PACKAGES[plugin_id]
    (package_directory() / f"{plugin_id}.active").unlink(missing_ok=True)
    v2.PACKAGES.pop(plugin_id)
    for kind in package.devices:
        v2.KINDS.pop(kind, None)
    refresh_plugins()
    await asyncio.to_thread(package.close)
    await asyncio.to_thread(shutil.rmtree, package.root, ignore_errors=True)
    return {"removed": plugin_id}
