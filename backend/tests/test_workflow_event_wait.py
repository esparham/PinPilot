"""Event waits share device dispatch and release workflow execution capacity."""

import asyncio
import os
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import BackgroundTasks, HTTPException

from backend.automation.models import Draft, Publish, Step, TestRun
from backend.automation.workflows import Workflows
from backend.storage.db import connect, initialize_database


def event_workflow(*, trigger="manual", seconds=30):
    return Draft(name="Confirm", steps=[
        {"id": "start", "kind": "trigger", "capability": trigger,
         "device_id": None if trigger == "manual" else "confirm"},
        {"id": "wait", "kind": "wait_event", "after": "start", "device_id": "confirm",
         "capability": "pressed", "inputs": {"seconds": seconds}},
        {"id": "confirmed", "kind": "fields", "after": "wait", "route": "received", "inputs": {
            "message": "Confirmed", "pressure": {"$ref": {"step": "wait", "path": ["payload", "pressure"]}},
        }},
        {"id": "no_response", "kind": "fields", "after": "wait", "route": "timeout",
         "inputs": {"message": "No response"}},
    ])


class EventWaitTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        settings = patch.dict(os.environ, {"PINPILOT_DB_PATH": str(Path(state.name) / "pinpilot.db")})
        settings.start()
        self.addCleanup(settings.stop)
        initialize_database()
        definition = SimpleNamespace(events=[{"name": "pressed"}, {"name": "released"}],
                                     actions=[{"name": "on"}])
        self.workflows = Workflows(lambda _device: definition, None, Mock())

    async def asyncTearDown(self):
        await self.workflows.stop()

    def publish(self, draft):
        workflow = self.workflows.create(draft)
        self.workflows.publish(workflow["id"], Publish(revision=workflow["revision"]), BackgroundTasks())
        return workflow["id"]

    async def parked(self, workflow_id):
        active = self.workflows.event_runs[workflow_id]
        for _ in range(100):
            if active.run["id"] in self.workflows.event_waits:
                return active
            await asyncio.sleep(0.001)
        self.fail(f"Run did not park: {active.run}")

    async def test_only_new_matching_events_resume_and_expose_payload(self):
        ident = self.publish(event_workflow())
        early = time.monotonic()
        self.workflows.capture_event("confirm", "pressed", {"pressure": -1}, early)
        result = await self.workflows.run_manual(ident)
        active = await self.parked(ident)
        self.assertEqual(result["id"], active.run["id"])
        snapshot, = self.workflows.runs(ident, 30)
        self.assertEqual(snapshot["status"], "waiting")
        self.assertEqual(snapshot["waiting"]["device_id"], "confirm")
        self.assertEqual(snapshot["waiting"]["event"], "pressed")
        self.workflows.capture_event("confirm", "pressed", {"pressure": -1}, early)
        self.workflows.capture_event("other", "pressed", {"pressure": -2})
        self.workflows.capture_event("confirm", "released", {"pressure": -3})
        self.assertFalse(self.workflows.event_waits[result["id"]].future.done())
        self.workflows.capture_event("confirm", "pressed", {"pressure": 42})
        self.workflows.capture_event("confirm", "pressed", {"pressure": 99})
        completed = await asyncio.wait_for(active.task, 2)
        self.assertEqual(completed["steps"]["confirmed"]["output"]["result"],
                         {"message": "Confirmed", "pressure": 42})
        self.assertEqual(completed["steps"]["no_response"]["status"], "skipped")
        self.assertEqual(self.workflows.runs(ident, 30), [completed])
        self.assertFalse(self.workflows.event_waits)

    async def test_device_wait_accepts_long_and_indefinite_timeouts(self):
        for seconds in (None, 31_536_000):
            with self.subTest(seconds=seconds):
                ident = self.publish(event_workflow(seconds=seconds))
                await self.workflows.run_manual(ident)
                active = await self.parked(ident)
                wait = self.workflows.event_waits[active.run["id"]]
                self.assertEqual(wait.deadline, None if seconds is None else wait.started + seconds)
                self.assertEqual(self.workflows.running, 0)
                self.workflows.capture_event("confirm", "pressed", {"pressure": 5}, wait.started + 86_400)
                run = await asyncio.wait_for(active.task, 2)
                self.assertEqual(run["steps"]["confirmed"]["output"]["result"]["pressure"], 5)
                self.assertEqual(run["steps"]["no_response"]["status"], "skipped")

    async def test_timeout_ignores_later_events_and_releases_subscription(self):
        ident = self.publish(event_workflow(seconds=1))
        await self.workflows.run_manual(ident)
        active = await self.parked(ident)
        wait = self.workflows.event_waits[active.run["id"]]
        self.workflows.capture_event("confirm", "pressed", {"pressure": 10}, wait.deadline)
        self.assertFalse(wait.future.done())
        completed = await asyncio.wait_for(active.task, 2)
        self.assertEqual(completed["steps"]["no_response"]["output"]["result"], {"message": "No response"})
        self.assertEqual(completed["steps"]["confirmed"]["status"], "skipped")
        self.workflows.capture_event("confirm", "pressed", {"pressure": 99})
        self.assertFalse(self.workflows.event_waits)
        self.assertEqual(self.workflows.runs(ident, 30), [completed])

    async def test_cancel_releases_subscription_and_allows_next_run(self):
        ident = self.publish(event_workflow())
        await self.workflows.run_manual(ident)
        active = await self.parked(ident)
        cancelled = await self.workflows.cancel_run(ident, active.run["id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(cancelled["steps"]["wait"]["status"], "cancelled")
        self.assertFalse(self.workflows.event_waits)
        self.assertIsNone(await self.workflows.active_run(ident))
        self.workflows.capture_event("confirm", "pressed", {"pressure": 1})
        await self.workflows.run_manual(ident)
        next_run = await self.parked(ident)
        self.assertNotEqual(next_run.run["id"], active.run["id"])
        self.assertEqual(next_run.run["status"], "waiting")

    async def test_cancel_keeps_active_run_until_in_flight_action_finishes(self):
        started = asyncio.Event()
        finish = asyncio.Event()

        async def invoke(*_args):
            started.set()
            await finish.wait()
            return {"result": {}}

        self.workflows.invoke = invoke
        draft = event_workflow()
        draft.steps[1].after = "ready"
        draft.steps.insert(1, Step(id="ready", kind="action", after="start", device_id="led", capability="on"))
        ident = self.publish(draft)
        run = await self.workflows.run_manual(ident)
        await asyncio.wait_for(started.wait(), 2)
        cancel = asyncio.create_task(self.workflows.cancel_run(ident, run["id"]))
        try:
            await asyncio.sleep(0)
            self.assertFalse(cancel.done())
            self.assertEqual((await self.workflows.run_manual(ident))["status"], "skipped")
            self.assertEqual(self.workflows.running, 1)
        finally:
            finish.set()
        self.assertEqual((await asyncio.wait_for(cancel, 2))["status"], "cancelled")
        self.assertFalse(self.workflows.event_waits)

    async def test_overlapping_event_and_manual_starts_are_skipped(self):
        ident = self.publish(event_workflow(trigger="released"))
        with connect() as db:
            rows = self.workflows.triggered(db, "confirm", "released")
        await self.workflows.dispatch(rows, {}, "first", ())
        active = await self.parked(ident)
        for i in range(3):
            await self.workflows.dispatch(rows, {"overlap": i}, "overlap", ())
        self.workflows.capture_event("confirm", "pressed", {"pressure": 1})
        await asyncio.wait_for(active.task, 2)
        self.assertEqual(len(self.workflows.runs(ident, 30)), 1)

        ident = self.publish(event_workflow())
        await self.workflows.run_manual(ident)
        self.assertEqual((await self.workflows.run_manual(ident))["status"], "skipped")
        await self.parked(ident)
        self.assertEqual(len(self.workflows.runs(ident, 30)), 1)

    async def test_parked_run_frees_slot_and_reacquires_it_before_resuming(self):
        with patch("backend.automation.workflows.MAX_EXECUTING_RUNS", 1):
            ident = self.publish(event_workflow())
            await self.workflows.run_manual(ident)
            active = await self.parked(ident)
            self.assertEqual(self.workflows.running, 0)
            other = self.publish(Draft(name="Other", steps=[
                {"id": "start", "kind": "trigger", "capability": "manual"},
                {"id": "pause", "kind": "wait", "after": "start", "inputs": {"seconds": 0.1}},
            ]))
            task = asyncio.create_task(self.workflows.run_manual(other))
            await asyncio.sleep(0)
            self.assertEqual(self.workflows.running, 1)
            self.workflows.capture_event("confirm", "pressed", {"pressure": 1})
            await asyncio.sleep(0)
            self.assertFalse(active.task.done())
            self.assertEqual(self.workflows.running, 1)
            self.assertEqual((await task)["status"], "succeeded")
            self.assertEqual((await asyncio.wait_for(active.task, 2))["status"], "succeeded")
            self.assertEqual(self.workflows.running, 0)

    async def test_draft_simulation_and_invalid_timeouts(self):
        draft = event_workflow()
        received = await self.workflows.test(TestRun(
            draft=draft, mode="workflow", event_samples={"wait": {"pressure": 7}},
        ))
        self.assertEqual(received["steps"]["confirmed"]["output"]["result"]["pressure"], 7)
        expired = await self.workflows.test(TestRun(draft=draft, mode="workflow"))
        self.assertEqual(expired["steps"]["no_response"]["status"], "succeeded")
        self.assertFalse(self.workflows.event_waits)
        for seconds in (0, -1, True, "30", float("inf")):
            with self.subTest(seconds=seconds):
                with self.assertRaises(HTTPException) as error:
                    await self.workflows.test(TestRun(draft=event_workflow(seconds=seconds), mode="workflow"))
                self.assertEqual(error.exception.status_code, 422)

    async def test_wait_in_subworkflow_parks_and_resumes_the_calling_run(self):
        child = event_workflow()
        child.steps[0].capability = "__subworkflow"
        child = Draft.model_validate({
            "name": "Wait and return",
            "steps": [
                *(step.model_dump() for step in child.steps),
                {"id": "merge", "kind": "merge", "after": "confirmed", "merge_from": ["no_response"]},
                {"id": "return", "kind": "return", "after": "merge",
                 "inputs": {"received": {"$ref": {"step": "wait", "path": ["result", "received"]}}}},
            ],
        })
        child_id = self.publish(child)
        ident = self.publish(Draft(name="Parent", steps=[
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "call", "kind": "call", "after": "start", "capability": child_id},
        ]))
        await self.workflows.run_manual(ident)
        active = await self.parked(ident)
        self.assertEqual(self.workflows.running, 0)
        self.workflows.capture_event("confirm", "pressed", {"pressure": 5})
        run = await asyncio.wait_for(active.task, 2)
        self.assertEqual(run["steps"]["call"]["output"], {"result": {"received": True}})
        child_run, = self.workflows.runs(child_id, 30)
        self.assertEqual(child_run["parent_run_id"], run["id"])
        self.assertFalse(self.workflows.event_runs)

    async def test_restart_marks_parked_run_interrupted(self):
        ident = self.publish(event_workflow())
        await self.workflows.run_manual(ident)
        active = await self.parked(ident)
        restarted = Workflows(None, None, Mock())
        restarted.recover()
        history, = restarted.runs(ident, 30)
        self.assertEqual(history["id"], active.run["id"])
        self.assertEqual(history["status"], "interrupted")
        self.assertEqual(history["steps"]["wait"]["status"], "interrupted")
        self.assertNotIn("waiting", history)
        self.assertFalse(restarted.event_waits)
