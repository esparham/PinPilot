"""Form links dispatch typed answers and resume durable workflow waits."""

import asyncio
import os
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import httpx
from fastapi import BackgroundTasks, FastAPI, Response

from backend.api import forms
from backend.automation.forms import FORM_TRIGGER, FormDesign
from backend.automation.models import Draft, Publish
from backend.automation.workflows import Workflows
from backend.security.auth import COOKIE_NAME, create_first_admin, create_session
from backend.storage.db import initialize_database
from backend.storage.projects import ImportRequest, export_project, import_project


class WorkflowFormsTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        settings = patch.dict(os.environ, {"PINPILOT_DB_PATH": str(Path(state.name) / "pinpilot.db"),
                                           "PINPILOT_SECRET_KEY": "test-key"})
        settings.start()
        self.addCleanup(settings.stop)
        initialize_database()
        self.invoke = AsyncMock(return_value={"result": {"ready": True}})
        self.workflows = self.runtime()
        self.addAsyncCleanup(self.workflows.stop)
        self.service = SimpleNamespace(workflows=self.workflows)
        service = patch.object(forms, "service", self.service)
        service.start()
        self.addCleanup(service.stop)
        forms.attempts.clear()
        app = FastAPI()
        app.include_router(forms.router)
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
        self.addAsyncCleanup(self.client.aclose)

    def runtime(self):
        definition = SimpleNamespace(actions=[{"name": "activate"}])
        return Workflows(lambda _: definition, self.invoke, Mock())

    def form(self, access="link"):
        created = forms.create_form(FormDesign(title="Maintenance", access=access, fields=[
            {"key": "amount", "kind": "number", "label": "Amount", "required": True},
            {"key": "approved", "kind": "checkbox", "label": "Approved"},
        ]))
        return forms.publish_form(created["id"], forms.Revision(revision=created["revision"]))

    def workflow(self, steps):
        created = self.workflows.create(Draft(name="Maintenance", steps=steps))
        return self.workflows.publish(created["id"], Publish(revision=created["revision"]), BackgroundTasks())["id"]

    async def request(self, data, status=200, **options):
        response = await self.client.post("/api/forms/respond", json=data, **options)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    async def invite(self, runtime, ident):
        for _ in range(100):
            active = await runtime.active_run(ident)
            if active and active.get("form_invite"):
                return active["form_invite"]
            await asyncio.sleep(.005)
        self.fail("Workflow did not issue a form link")

    async def test_trigger_checks_access_rejects_bad_answers_and_revokes_link(self):
        form = self.form("admin")
        ident = self.workflow([{"id": "start", "kind": "trigger", "capability": FORM_TRIGGER,
                                "inputs": {"form_id": form["id"]}}])
        link = {"workflow": ident, "key": form["key"]}
        self.assertEqual((await self.client.get("/api/forms")).status_code, 401)
        await self.request(link, 401)
        password = "test-password-hash"
        admin = create_first_admin("forms-test", password)
        self.client.cookies.set(COOKIE_NAME, create_session(admin, password))
        opened = await self.request(link)
        answers = {**link, "version": opened["version"]}
        await self.request({**answers, "answers": {"amount": True}}, 422)
        await self.request({**answers, "answers": {"amount": 4}}, 403,
                           headers={"Origin": "https://different.example"})
        self.assertEqual(await self.request({**answers, "answers": {"amount": 4}}), {"received": True})
        run, = self.workflows.runs(ident, 30)
        self.assertEqual(run["steps"]["start"]["output"]["payload"], {"amount": 4, "approved": False})
        forms.unpublish_form(form["id"], forms.Revision(revision=form["revision"]))
        await self.request(link, 404)

    async def test_indefinite_wait_survives_restart_and_continues_same_run_only_once(self):
        form = self.form()
        ident = self.workflow([
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "action", "kind": "action", "after": "start", "device_id": "test", "capability": "activate"},
            {"id": "wait", "kind": "wait_form", "after": "action",
             "inputs": {"form_id": form["id"], "seconds": None}},
            {"id": "accepted", "kind": "fields", "after": "wait", "route": "received", "inputs": {
                "answer": {"$ref": {"step": "wait", "path": ["payload", "amount"]}},
                "earlier": {"$ref": {"step": "action", "path": ["result", "ready"]}},
            }},
        ])
        running = await self.workflows.run_manual(ident)
        token = await self.invite(self.workflows, ident)
        self.assertEqual(self.workflows.running, 0)
        await self.workflows.stop()

        restarted = self.runtime()
        self.service.workflows = restarted
        self.addAsyncCleanup(restarted.stop)
        restarted.recover(preserve_forms=True)
        restarted.recover_form_waits()
        self.assertEqual(await self.invite(restarted, ident), token)
        self.assertIsNone((await restarted.active_run(ident))["waiting"]["deadline"])
        opened = await self.request({"invite": token})
        active = restarted.event_runs[ident]
        await self.request({"invite": token, "version": opened["version"], "answers": {"amount": 7}})
        await self.request({"invite": token, "version": opened["version"], "answers": {"amount": 8}}, 404)
        completed = await asyncio.wait_for(active.task, 2)
        self.assertEqual(completed["id"], running["id"])
        self.assertEqual(completed["steps"]["accepted"]["output"]["result"], {"answer": 7, "earlier": True})
        self.assertEqual(self.invoke.await_count, 1)


    async def test_form_wait_accepts_a_year_long_timeout(self):
        form = self.form()
        ident = self.workflow([
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "wait", "kind": "wait_form", "after": "start",
             "inputs": {"form_id": form["id"], "seconds": 31_536_000}},
        ])
        await self.workflows.run_manual(ident)
        token = await self.invite(self.workflows, ident)
        active = await self.workflows.active_run(ident)
        self.assertGreater(active["waiting"]["deadline"] - time.time(), 604_800)
        task = self.workflows.event_runs[ident].task
        opened = await self.request({"invite": token})
        await self.request({"invite": token, "version": opened["version"], "answers": {"amount": 7}})
        result = await asyncio.wait_for(task, 2)
        self.assertEqual(result["status"], "succeeded")

    async def test_expired_invitation_follows_timeout(self):
        form = self.form()
        ident = self.workflow([
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "wait", "kind": "wait_form", "after": "start",
             "inputs": {"form_id": form["id"], "seconds": 1}},
            {"id": "timeout", "kind": "fields", "after": "wait", "route": "timeout",
             "inputs": {"outcome": "expired"}},
        ])
        await self.workflows.run_manual(ident)
        token = await self.invite(self.workflows, ident)
        active = self.workflows.event_runs[ident]
        completed = await asyncio.wait_for(active.task, 2)
        self.assertEqual(completed["steps"]["timeout"]["output"]["result"], {"outcome": "expired"})
        await self.request({"invite": token}, 404)

    async def test_project_transfer_remaps_the_shared_form_and_regenerates_its_link(self):
        form = self.form()
        self.workflow([
            {"id": "start", "kind": "trigger", "capability": FORM_TRIGGER, "inputs": {"form_id": form["id"]}},
            {"id": "wait", "kind": "wait_form", "after": "start", "inputs": {"form_id": form["id"], "seconds": 30}},
        ])
        project = export_project()
        self.assertNotIn(form["key"], project.model_dump_json())
        manager = SimpleNamespace(list_devices=lambda: [])
        import_project(ImportRequest(project=project), manager, self.workflows, None)
        copied, original = forms.list_forms(Response())
        self.assertNotEqual(copied["key"], original["key"])
        self.assertEqual(copied["published"], original["published"])
        imported = next(workflow for workflow in self.workflows.list() if not workflow["enabled"])
        self.assertEqual(imported["form_trigger"], copied["id"])
        self.assertEqual(imported["draft"]["steps"][1]["inputs"]["form_id"], copied["id"])
