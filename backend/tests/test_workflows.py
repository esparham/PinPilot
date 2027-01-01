"""Regression tests for workflow controls and manual runs."""

import asyncio
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.security.auth import require_user
from backend.storage.db import connect, device_name_keys, initialize_database
from backend.automation.workflows import Draft, TestRun, Workflows


class WorkflowControlsTests(unittest.TestCase):
    def test_subworkflow_calls_use_published_inputs_outputs_and_history(self):
        workflows = Workflows(None, None, Mock())
        from fastapi import BackgroundTasks, HTTPException
        from backend.automation.models import Publish, SaveDraft

        def binding(step, *path):
            return {"$ref": {"step": step, "path": list(path)}}

        child = {"name": "Reusable", "steps": [
            {"id": "start", "kind": "trigger", "capability": "__subworkflow", "inputs": {"value": 1}},
            {"id": "return", "kind": "return", "after": "start",
             "inputs": {"answer": binding("start", "payload", "value")}},
        ]}
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ):
            initialize_database()

            def publish(draft):
                created = workflows.create(Draft.model_validate(draft))
                workflows.publish(created["id"], Publish(revision=1), BackgroundTasks())
                return created["id"]

            target = publish(child)
            wrapper = {"name": "Nested", "steps": [
                child["steps"][0],
                {"id": "call", "kind": "call", "after": "start", "capability": target,
                 "inputs": {"value": binding("start", "payload", "value")}},
                {"id": "return", "kind": "return", "after": "call",
                 "inputs": {"answer": binding("call", "result", "answer")}},
            ]}
            nested = publish(wrapper)
            for value in (7, 42):
                caller = {"name": f"Caller {value}", "steps": [
                    {"id": "start", "kind": "trigger", "capability": "manual"},
                    {"id": "call", "kind": "call", "after": "start", "capability": nested, "inputs": {"value": value}},
                    {"id": "end", "kind": "fields", "after": "call",
                     "inputs": {"answer": binding("call", "result", "answer")}},
                ]}
                parent = publish(caller)
                for result in (asyncio.run(workflows.run_manual(parent)),
                               asyncio.run(workflows.test(TestRun(draft=Draft.model_validate(caller), mode="workflow")))):
                    self.assertEqual(result["status"], "succeeded", result)
                    self.assertEqual(result["steps"]["end"]["output"], {"result": {"answer": value}})
                    self.assertEqual(result["steps"]["call"]["subworkflow_run"]["revision"], 1)
            # Editing a draft does not change callers until the new revision is published.
            edited = {**child, "revision": 1, "steps": [
                child["steps"][0], {"id": "return", "kind": "return", "after": "start", "inputs": {"answer": 99}},
            ]}
            workflows.save(target, SaveDraft.model_validate(edited), BackgroundTasks())
            self.assertEqual(asyncio.run(workflows.run_manual(parent))["steps"]["end"]["output"], {"result": {"answer": 42}})
            workflows.publish(target, Publish(revision=2), BackgroundTasks())
            self.assertEqual(asyncio.run(workflows.run_manual(parent))["steps"]["end"]["output"], {"result": {"answer": 99}})
            history = workflows.runs(target, 30)
            self.assertEqual(len(history), 4)
            self.assertTrue(all(run["parent_run_id"] for run in history))
            cyclic = {"name": "Cycle", "revision": 2, "steps": [
                child["steps"][0], {"id": "call", "kind": "call", "after": "start", "capability": nested},
                {"id": "return", "kind": "return", "after": "call"},
            ]}
            with self.assertRaises(HTTPException) as error:
                workflows.save(target, SaveDraft.model_validate(cyclic), BackgroundTasks())
            self.assertEqual(error.exception.status_code, 422)
            with self.assertRaises(HTTPException) as error:
                workflows.delete(target, BackgroundTasks())
            self.assertEqual(error.exception.status_code, 409)

            from backend.storage.projects import ImportRequest, export_project, import_project
            exported = export_project()
            manager = Mock()
            manager.list_devices.return_value = []
            imported = import_project(ImportRequest(project=exported), manager, workflows, None)
            self.assertEqual(imported["workflows"], 4)
            copies = {row["id"]: row for row in workflows.list() if row["id"] not in {item.id for item in exported.workflows}}
            for ident, row in copies.items():
                workflows.resume(ident)
                for step in row["draft"]["steps"]:
                    if step["kind"] == "call":
                        self.assertIn(step["capability"], copies)
            imported_caller = next(row["id"] for row in copies.values() if row["draft"]["name"] == "Caller 42")
            result = asyncio.run(workflows.run_manual(imported_caller))
            self.assertEqual(result["steps"]["end"]["output"], {"result": {"answer": 99}})

    def test_merge_collects_only_active_branches_each_iteration(self):
        def ref(step, *path):
            return {"$ref": {"step": step, "path": ["result", *path]}}

        workflow = Workflows(None, None, Mock())
        draft = Draft(name="Merge readings", steps=[
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "loop", "kind": "foreach", "after": "start", "inputs": {"items": [1, 2]}},
            {"id": "condition", "kind": "if", "after": "loop", "route": "each",
             "inputs": {"left": ref("loop", "item"), "right": 1}},
            {"id": "first", "kind": "fields", "after": "condition", "route": "true", "inputs": {"value": "first"}},
            {"id": "second", "kind": "fields", "after": "condition", "route": "false", "inputs": {"value": "second"}},
            {"id": "shared", "kind": "fields", "after": "loop", "route": "each", "inputs": {"item": ref("loop", "item")}},
            {"id": "merge", "kind": "merge", "after": "first", "merge_from": ["second", "shared"]},
            {"id": "end", "kind": "fields", "after": "merge", "inputs": {"branches": ref("merge", "branches")}},
        ])
        for mode in ("workflow", "through"):
            with self.subTest(mode=mode):
                result = asyncio.run(workflow.test(TestRun(draft=draft, mode=mode, step_id="end")))
                self.assertEqual(result["status"], "succeeded", result)
                iterations = result["steps"]["loop"]["output"]["result"]["iterations"]
                for index, key in enumerate(("first", "second")):
                    steps = iterations[index]["steps"]
                    self.assertEqual(steps["end"]["output"]["result"]["branches"], {
                        key: {"result": {"value": key}}, "shared": {"result": {"item": index + 1}},
                    })

        draft.steps[-2].merge_from = ["end"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            workflow.validate(draft)

    def test_removed_workflow_sources_are_deleted_after_their_last_reference(self):
        detach = AsyncMock()
        renamed = AsyncMock()
        definition = SimpleNamespace(actions=[{"name": "read"}])
        workflows = Workflows(lambda _: definition, None, None, detach_device=detach, on_device_renamed=renamed)
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        trigger = {"id": "start", "kind": "trigger", "capability": "manual"}
        fallback = {"id": "finish", "kind": "fields", "after": "start", "inputs": {"ok": True}}

        def action(device_id):
            return {"id": device_id, "kind": "action", "after": "start", "device_id": device_id, "capability": "read"}

        def device_ids():
            with connect() as db:
                return {row["id"] for row in db.execute("SELECT id FROM devices")}

        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            with connect() as db:
                db.executemany("INSERT INTO devices(id,name,kind,config_json) VALUES(?,?, 'source',?)", [
                    ("private", "Private", '{"workflow_only":true}'),
                    ("tested", "Created while testing", '{"workflow_only":true}'),
                    ("discarded", "Discarded draft", '{"workflow_only":true}'),
                    ("deleted", "Deleted draft", '{"workflow_only":true}'),
                    ("shared", "Shared", '{"workflow_only":true}'),
                    ("published", "Published", '{"workflow_only":true}'),
                    ("standalone", "Standalone", '{}'),
                ])
            route = "/api/workflows"
            original = {"name": "Cleanup", "steps": [trigger, action("published")]}
            flow = client.post(route, json=original).json()
            path = f"{route}/{flow['id']}"
            self.assertEqual(client.post(f"{path}/publish", json={"revision": 1}).status_code, 200)
            shared = client.post(route, json={"name": "Shared", "steps": [trigger, action("shared")]}).json()
            discarded = client.post(f"{route}/cleanup-sources", json=["discarded", "shared", "published", "standalone"])
            self.assertEqual(discarded.status_code, 200, discarded.text)
            self.assertEqual(device_ids(), {"private", "tested", "deleted", "shared", "published", "standalone"})
            edited = {"name": "Cleanup", "steps": [trigger, action("private"), action("shared"), action("standalone")]}
            self.assertEqual(client.put(path, json={**edited, "revision": 1}).status_code, 200)
            without_sources = {"name": "Cleanup", "steps": [trigger, fallback]}
            removal = {**without_sources, "removed_device_ids": ["tested"]}
            self.assertEqual(client.put(path, json={**removal, "revision": 1}).status_code, 409)
            self.assertEqual(device_ids(), {"private", "tested", "deleted", "shared", "published", "standalone"})
            saved = client.put(path, json={**removal, "revision": 2})
            self.assertEqual(saved.status_code, 200)
            self.assertEqual(set(saved.json()["draft"]), {"name", "steps", "pins"})
            self.assertEqual(device_ids(), {"deleted", "shared", "published", "standalone"})
            self.assertCountEqual([call.args[0] for call in detach.await_args_list], ["discarded", "private", "tested"])
            renamed.assert_not_awaited()

            self.assertEqual(client.request("DELETE", f"{route}/{shared['id']}", json=["deleted"]).status_code, 200)
            self.assertEqual(device_ids(), {"published", "standalone"})
            for revision in range(3, 13):
                if revision != 3:
                    self.assertEqual(client.put(path, json={**without_sources, "revision": revision - 1}).status_code, 200)
                self.assertEqual(client.post(f"{path}/publish", json={"revision": revision}).status_code, 200)
                self.assertEqual(device_ids(), {"published", "standalone"} if revision < 12 else {"standalone"})
                if revision == 3:
                    renamed.assert_awaited_once_with("published", "Published (archived publishe)")
                    with connect() as db:
                        db.execute("INSERT INTO devices(id,name,kind,config_json) VALUES('orphan','Orphan','source',?)",
                                   ('{"workflow_only":true}',))
                        self.assertNotIn("published", device_name_keys(db))
                    asyncio.run(workflows.cleanup_devices())
                    self.assertEqual(device_ids(), {"published", "standalone"})
                    renamed.assert_awaited_once()
            self.assertCountEqual([call.args[0] for call in detach.await_args_list[-4:]], ["deleted", "shared", "orphan", "published"])

    def test_workflow_gaps_block_only_tests_that_need_the_gap(self):
        workflows = Workflows(None, None, Mock())
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        draft = {"name": "Replace middle step", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "before", "kind": "fields", "after": "start", "inputs": {"value": 1}},
            {"id": "missing", "kind": "gap", "after": "before"},
            {"id": "after", "kind": "fields", "after": "missing", "route": "true", "inputs": {"value": 2}},
        ]}
        with self.assertRaisesRegex(ValueError, "empty workflow steps"):
            workflows.validate(Draft(**draft))
        with TestClient(app) as client:
            for mode in ("step", "through"):
                with self.subTest(mode=mode):
                    response = client.post("/api/workflows/test", json={"draft": draft, "mode": mode, "step_id": "after"})
                    self.assertEqual(response.status_code, 422, response.text)
                    self.assertIn("empty workflow steps", response.json()["detail"])
            before = client.post("/api/workflows/test", json={"draft": draft, "mode": "through", "step_id": "before"})
            self.assertEqual(before.status_code, 200, before.text)
            self.assertEqual(before.json()["steps"]["before"]["output"], {"result": {"value": 1}})

    def test_saving_step_position_preserves_workflow_connections(self):
        workflows = Workflows(None, None, None)
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        draft = {"name": "Layout", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "fields", "kind": "fields", "after": "start", "inputs": {"value": 1}},
        ]}
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            workflow = client.post("/api/workflows", json=draft).json()
            path = f"/api/workflows/{workflow['id']}"
            self.assertIsNone(workflow["draft"]["steps"][1]["position"])
            position = {"x": -51, "y": -260}
            draft["steps"][1]["position"] = position
            response = client.put(path, json={**draft, "revision": workflow["revision"]})
            self.assertEqual(response.status_code, 200, response.text)
            saved = client.get("/api/workflows").json()[0]["draft"]["steps"][1]
            self.assertEqual(saved["position"], position)
            self.assertEqual(saved["after"], "start")
            self.assertEqual(saved["inputs"], {"value": 1})

    def test_trigger_replacement_preserves_connections_and_checks_manual_fields(self):
        definition = SimpleNamespace(events=[{"name": "pressed"}, {"name": "released"}])
        workflows = Workflows(lambda _: definition, None, None)
        draft = Draft(name="Trigger replacement", steps=[
            {"id": "start", "kind": "trigger", "device_id": "button", "capability": "pressed"},
            {"id": "fields", "kind": "fields", "name": "Copy state", "after": "start",
             "inputs": {"state": {"$ref": {"step": "start", "path": ["payload", "value"]}}}},
        ])
        draft.steps[0].capability = "released"
        trigger, steps = workflows.validate(draft)
        self.assertEqual(steps["fields"].after, trigger.id)
        trigger.device_id, trigger.capability = None, "manual"
        with self.assertRaisesRegex(ValueError, "Copy state.*Manual"):
            workflows.validate(draft)
        steps["fields"].inputs["state"]["$ref"]["path"] = ["payload"]
        workflows.validate(draft)

    def test_transform_switch_rules_and_loop_compose(self):
        def ref(step, *path):
            return {"$ref": {"step": step, "path": ["result", *path]}}

        definition = SimpleNamespace(actions=[{"name": "use", "parameters": [{"name": "value", "type": "integer"}]}])
        invoke = AsyncMock(side_effect=lambda _, _action, params, *_rest: {"result": {"used": params["value"]}})
        workflows = Workflows(lambda _: definition, invoke, Mock())
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        gate = {"id": "gate", "kind": "if", "after": "transform", "condition_mode": "all",
                "rules": [{"id": "rule_1", "comparison": "eq"}, {"id": "rule_2", "comparison": "gt"}],
                "inputs": {"rule_1_left": ref("transform", "value", "status"), "rule_1_right": 200,
                           "rule_2_left": ref("transform", "value", "items", 0), "rule_2_right": 0}}
        draft = {"name": "Process items", "steps": [
            {"id": "trigger", "kind": "trigger", "capability": "manual"},
            {"id": "transform", "kind": "transform", "after": "trigger", "inputs": {"data": [0, 4, 9]},
             "condition_js": "function transform(data) { return { status: 200, items: data.filter(x => x > 0) }; }"},
            gate,
            {"id": "switch", "kind": "switch", "after": "gate", "route": "true",
             "cases": [{"id": "case_1", "name": "OK"}, {"id": "case_2", "name": "Duplicate"}],
             "inputs": {"value": ref("transform", "value", "status"), "case_1": 200, "case_2": 200}},
            {"id": "loop", "kind": "foreach", "after": "switch", "route": "case_1",
             "inputs": {"items": ref("transform", "value", "items")}},
            {"id": "each", "kind": "action", "after": "loop", "route": "each", "device_id": "device",
             "capability": "use", "inputs": {"value": ref("loop", "item")}},
            {"id": "display", "kind": "show", "after": "each",
             "inputs": {"value": ref("each", "used")}},
            {"id": "done", "kind": "fields", "after": "loop", "inputs": {"count": ref("loop", "count")}},
            {"id": "duplicate", "kind": "fields", "after": "switch", "route": "case_2", "inputs": {"ok": False}},
            {"id": "fallback", "kind": "fields", "after": "switch", "route": "default", "inputs": {"ok": False}},
        ]}
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            workflow = client.post("/api/workflows", json=draft).json()
            path = f"/api/workflows/{workflow['id']}"
            published = client.post(f"{path}/publish", json={"revision": 1})
            self.assertEqual(published.status_code, 200)
            self.assertEqual(published.json()["published_device_ids"], ["device"])
            result = client.post(f"{path}/run").json()
            self.assertEqual(result["status"], "succeeded", result)
            steps = result["steps"]
            self.assertEqual(steps["switch"]["output"]["result"]["case"], "OK")
            self.assertEqual(steps["duplicate"]["status"], "skipped")
            self.assertEqual(steps["fallback"]["status"], "skipped")
            self.assertEqual(steps["done"]["output"]["result"], {"count": 2})
            iterations = steps["loop"]["output"]["result"]["iterations"]
            self.assertEqual([entry["steps"]["each"]["output"]["result"]["used"] for entry in iterations], [4, 9])
            self.assertEqual([entry["steps"]["display"]["output"]["result"] for entry in iterations], [4, 9])
            self.assertTrue(all(entry["steps"]["display"]["kind"] == "show" for entry in iterations))
            self.assertEqual(steps["loop"]["kind"], "foreach")
            self.assertEqual([call.args[2]["value"] for call in invoke.await_args_list], [4, 9])

            draft["steps"][3]["inputs"]["value"] = 404
            tested = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"}).json()["steps"]
            self.assertEqual(tested["fallback"]["status"], "succeeded")
            self.assertEqual(tested["loop"]["status"], "skipped")
            switch = draft["steps"][3]
            switch["cases"][0]["comparison"] = "gt"
            tested = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"}).json()["steps"]
            self.assertEqual(tested["switch"]["output"]["result"]["branch"], "case_1")
            self.assertEqual(tested["duplicate"]["status"], "skipped")
            del switch["cases"][0]["comparison"]

            switch["inputs"]["value"] = 200.0
            tested = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"}).json()["steps"]
            self.assertEqual(tested["switch"]["output"]["result"]["branch"], "default")
            draft["steps"][3]["inputs"]["value"] = 200
            gate["condition_mode"] = "any"
            gate["inputs"]["rule_1_right"] = 201
            tested = client.post("/api/workflows/test", json={"draft": draft, "mode": "through", "step_id": "done"}).json()["steps"]
            self.assertEqual(tested["gate"]["output"]["result"], {"matched": True})
            self.assertEqual(len(tested["loop"]["output"]["result"]["iterations"]), 2)
            self.assertEqual(tested["done"]["status"], "succeeded")

            invoke.reset_mock()
            draft["steps"][4]["inputs"]["items"] = []
            tested = client.post("/api/workflows/test", json={"draft": draft, "mode": "through", "step_id": "done"}).json()["steps"]
            self.assertEqual(tested["done"]["output"]["result"], {"count": 0})
            invoke.assert_not_awaited()
            draft["steps"][4]["inputs"]["items"] = ref("transform", "value", "items")

            invoke.reset_mock()
            invoke.side_effect = ValueError("Could not process item")
            result = client.post("/api/workflows/test", json={"draft": draft, "mode": "through", "step_id": "loop"}).json()
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["steps"]["loop"]["error"], "For each stopped on item 1")
            invoke.assert_awaited_once()

    def test_condition_cases_take_the_first_matching_branch_or_default(self):
        workflows = Workflows(None, None, Mock())
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        inputs = {"value": 20}
        value = {"$ref": {"step": "source", "path": ["result", "value"]}}
        gate_inputs = {"case_1_left": value, "case_1_right": 10, "case_2_left": value, "case_2_right": 5}
        branches = {"case_1": "High", "case_2": "Medium", "default": "Default"}
        draft = {"name": "Route by threshold", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "source", "kind": "fields", "after": "start", "inputs": inputs},
            {"id": "gate", "kind": "if", "after": "source", "condition_mode": "cases",
             "cases": [{"id": "case_1", "name": "High", "comparison": "gt"},
                       {"id": "case_2", "name": "Medium", "comparison": "ge"}], "inputs": gate_inputs},
            *({"id": branch, "kind": "fields", "after": "gate", "route": branch, "inputs": {"ran": True}}
              for branch in branches),
        ]}
        with TestClient(app) as client:
            for number, branch in [(20, "case_1"), (5, "case_2"), (0, "default")]:
                with self.subTest(number=number):
                    inputs["value"] = number
                    response = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"})
                    self.assertEqual(response.status_code, 200, response.text)
                    steps = response.json()["steps"]
                    self.assertEqual(steps["gate"]["output"]["result"],
                                     {"matched": branch != "default", "branch": branch, "case": branches[branch]})
                    for child in branches:
                        self.assertEqual(steps[child]["status"], "succeeded" if child == branch else "skipped")

            inputs["value"] = 20
            gate_inputs["case_2_left"] = {"$ref": {"step": "source", "path": ["result", "missing"]}}
            response = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"})
            self.assertEqual(response.json()["steps"]["case_1"]["status"], "succeeded")

            gate = draft["steps"][2]
            gate["condition_mode"] = "match"
            gate["cases"][0]["comparison"] = "eq"
            gate_inputs.update(value=value, case_1=20, case_2=30)
            for number, branch in [(20, "case_1"), (20.0, "default"), (35, "case_2")]:
                with self.subTest(shared_value=number, branch=branch):
                    inputs["value"] = number
                    response = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"})
                    self.assertEqual(response.status_code, 200, response.text)
                    steps = response.json()["steps"]
                    self.assertEqual(steps[branch]["status"], "succeeded")
                    self.assertEqual(steps["gate"]["output"]["result"],
                                     {"matched": branch != "default", "value": number,
                                      "branch": branch, "case": branches[branch]})

    def test_wait_delays_the_next_step_and_validates_duration(self):
        progress = AsyncMock()
        workflows = Workflows(None, None, Mock(), on_step_progress=progress)
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        duration = {"seconds": 0.05}
        draft = {"name": "Wait and continue", "steps": [
            {"id": "start", "kind": "trigger", "capability": "manual"},
            {"id": "pause", "kind": "wait", "after": "start", "inputs": duration},
            {"id": "display", "kind": "show", "after": "pause",
             "inputs": {"value": {"$ref": {"step": "pause", "path": ["payload"]}}}},
            {"id": "source", "kind": "fields", "after": "pause", "inputs": {"value": [1, False, None]}},
            {"id": "relay", "kind": "wait", "after": "source", "inputs": {"seconds": 0}},
            {"id": "finish", "kind": "fields", "after": "relay",
             "inputs": {"received": {"$ref": {"step": "relay", "path": ["result", "value"]}}}},
        ]}
        with TestClient(app) as client:
            sample = {"message": "started"}
            progress_id = "a" * 32
            response = client.post("/api/workflows/test", json={
                "draft": draft, "mode": "workflow", "sample": sample, "progress_id": progress_id,
            })
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual([call.args[0] for call in progress.await_args_list], [
                {"workflow_id": None, "progress_id": progress_id, "run_id": response.json()["id"],
                 "step_id": step["id"], "running": running}
                for step in draft["steps"] for running in (True, False)
            ])
            steps = response.json()["steps"]
            self.assertGreaterEqual(steps["pause"]["duration_ms"], 50)
            self.assertEqual(steps["pause"]["output"], {"payload": sample})
            self.assertEqual(steps["display"]["output"], {"result": sample})
            self.assertEqual(steps["relay"]["output"], steps["source"]["output"])
            self.assertEqual(steps["finish"]["output"]["result"], {"received": [1, False, None]})

            for value in (True, "1", -1, 301):
                with self.subTest(value=value):
                    duration["seconds"] = value
                    response = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"})
                    self.assertEqual(response.status_code, 422, response.text)

    def test_sampled_wait_keeps_only_the_latest_pending_reading(self):
        workflows = Workflows(None, None, Mock())
        row = {"id": "dial", "trigger_event": "value_changed", "published_revision": 1,
               "published_json": '{"steps": [{"kind": "wait"}]}'}

        async def sample_burst():
            started = asyncio.Event()
            release = asyncio.Event()
            processed = []

            async def execute(_row, payload, _chain, _path):
                processed.append(payload["value"])
                started.set()
                await release.wait()

            with patch.object(workflows, "execute_published", side_effect=execute), patch("backend.automation.workflows.connect") as connect:
                connect.return_value.execute.return_value.fetchone.return_value = row
                first = asyncio.create_task(workflows.dispatch([row], {"value": 0}, "first", (), sampled=True))
                await asyncio.wait_for(started.wait(), timeout=1)
                for value in range(1, 21):
                    await workflows.dispatch([row], {"value": value}, "burst", (), sampled=True)
                self.assertEqual(processed, [0])
                release.set()
                await first
                self.assertEqual(processed, [0, 20])
                self.assertEqual(workflows.sampled_runs, {})
                workflows.activity.assert_not_called()

        asyncio.run(sample_burst())

    def test_javascript_condition_routes_bound_data_and_requires_a_boolean(self):
        workflows = Workflows(lambda _: None, None, Mock())
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        condition = {
            "id": "check", "kind": "if", "after": "http", "condition_mode": "javascript",
            "condition_js": "function condition(data) { return data.items.some(item => item.active && item.total > 100); }",
            "inputs": {"data": {"$ref": {"step": "http", "path": ["result"]}}, "left": 10, "right": 10},
        }
        draft = {"name": "Check response", "steps": [
            {"id": "trigger", "kind": "trigger", "capability": "manual"},
            {"id": "http", "kind": "fields", "after": "trigger", "inputs": {"items": [{"active": True, "total": 150}]}},
            condition,
            {"id": "matched", "kind": "fields", "after": "check", "route": "true", "inputs": {"route": "matched"}},
            {"id": "unmatched", "kind": "fields", "after": "check", "route": "false", "inputs": {"route": "unmatched"}},
        ]}

        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            workflow = client.post("/api/workflows", json=draft).json()
            path = f"/api/workflows/{workflow['id']}"
            self.assertEqual(client.post(f"{path}/publish", json={"revision": 1}).status_code, 200)
            steps = client.post(f"{path}/run").json()["steps"]
            self.assertEqual(steps["check"]["output"], {"result": {"matched": True}})
            self.assertEqual((steps["matched"]["status"], steps["unmatched"]["status"]), ("succeeded", "skipped"))

            draft["steps"][1]["inputs"]["items"][0]["total"] = 20
            steps = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"}).json()["steps"]
            self.assertEqual(steps["check"]["output"], {"result": {"matched": False}})
            self.assertEqual((steps["matched"]["status"], steps["unmatched"]["status"]), ("skipped", "succeeded"))

            condition["condition_js"] = "function condition(data) { return data.items.length; }"
            steps = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"}).json()["steps"]
            self.assertIn("must return true or false", steps["check"]["error"])
            self.assertEqual((steps["matched"]["status"], steps["unmatched"]["status"]), ("skipped", "skipped"))

            condition["condition_mode"] = "comparison"
            steps = client.post("/api/workflows/test", json={"draft": draft, "mode": "workflow"}).json()["steps"]
            self.assertEqual(steps["check"]["output"], {"result": {"matched": True}})

    def test_show_result_preserves_the_response_in_history_without_invoking_another_action(self):
        definition = SimpleNamespace(actions=[{"name": "request", "parameters": []}])
        response = {"body": "x" * 129_000, "token": "private"}
        invoke = AsyncMock(return_value={"result": response})
        workflows = Workflows(lambda _: definition, invoke, Mock())
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        draft = {"name": "Inspect response", "steps": [
            {"id": "trigger", "kind": "trigger", "capability": "manual"},
            {"id": "http", "kind": "action", "after": "trigger", "device_id": "source", "capability": "request"},
            {"id": "display", "kind": "show", "after": "http",
             "inputs": {"value": {"$ref": {"step": "http", "path": ["result"]}}}},
            {"id": "display-token", "kind": "show", "after": "http",
             "inputs": {"value": {"$ref": {"step": "http", "path": ["result", "token"]}}}},
        ]}

        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            created = client.post("/api/workflows", json=draft).json()
            path = f"/api/workflows/{created['id']}"
            self.assertEqual(client.post(f"{path}/publish", json={"revision": 1}).status_code, 200)
            self.assertEqual(client.post(f"{path}/run").status_code, 200)
            invoke.assert_awaited_once()
            steps = client.get(f"{path}/runs").json()[0]["steps"]
            self.assertEqual(steps["display"]["kind"], "show")
            self.assertEqual(steps["display"]["output"], {"result": {**response, "token": "[redacted]"}})
            self.assertEqual(steps["display-token"]["output"], {"result": "[redacted]"})
            self.assertEqual(client.delete(path).status_code, 200)
            self.assertEqual(client.get("/api/workflows").json(), [])
            with connect() as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM workflow_runs").fetchone()[0], 0)

    def test_restart_uses_the_published_revision(self):
        definitions = {
            "source": SimpleNamespace(events=[{"name": "tick"}]),
            "target": SimpleNamespace(actions=[{"name": "write"}]),
        }
        workflows = Workflows(definitions.__getitem__, None, None)
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        draft = {"name": "Logger", "steps": [
            {"id": "trigger", "kind": "trigger", "device_id": "source", "capability": "tick"},
            {"id": "action", "kind": "action", "after": "trigger", "device_id": "target", "capability": "write"},
        ]}

        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            created = client.post("/api/workflows", json=draft)
            self.assertEqual(created.status_code, 200)
            path = f"/api/workflows/{created.json()['id']}"
            self.assertEqual(client.post(f"{path}/resume").status_code, 409)
            self.assertTrue(client.post(f"{path}/publish", json={"revision": 1}).json()["enabled"])
            self.assertEqual(client.post(f"{path}/run").status_code, 409)
            self.assertFalse(client.post(f"{path}/pause").json()["enabled"])
            with connect() as db:
                self.assertEqual(workflows.triggered(db, "source", "tick"), [])

            saved = client.put(path, json={"name": "Unfinished draft", "steps": [], "revision": 1})
            self.assertEqual(saved.json()["revision"], 2)
            restarted = client.post(f"{path}/resume")
            self.assertEqual(restarted.status_code, 200)
            self.assertTrue(restarted.json()["enabled"])
            self.assertEqual(restarted.json()["published_revision"], 1)
            self.assertEqual(restarted.json()["draft"]["name"], "Unfinished draft")
            with connect() as db:
                self.assertEqual(len(workflows.triggered(db, "source", "tick")), 1)

    def test_manual_run_executes_the_published_revision_and_records_history(self):
        definition = SimpleNamespace(actions=[{"name": "write", "parameters": [{"name": "message", "type": "text"}]}])
        invoke = AsyncMock(return_value={"result": {}})
        workflows = Workflows(lambda _: definition, invoke, Mock())
        app = FastAPI()
        app.include_router(workflows.router)
        app.dependency_overrides[require_user] = lambda: None
        draft = {"name": "Logger", "steps": [
            {"id": "trigger", "kind": "trigger", "capability": "manual"},
            {"id": "action", "kind": "action", "after": "trigger", "device_id": "target",
             "capability": "write", "inputs": {"message": "published"}},
        ]}

        with tempfile.TemporaryDirectory() as directory, patch.dict(
            "os.environ", {"PINPILOT_DB_PATH": str(Path(directory) / "test.db")},
        ), TestClient(app) as client:
            initialize_database()
            created = client.post("/api/workflows", json=draft).json()
            path = f"/api/workflows/{created['id']}"
            self.assertEqual(client.post(f"{path}/run").status_code, 409)
            published = client.post(f"{path}/publish", json={"revision": 1})
            self.assertTrue(published.json()["manual_trigger"])
            invoke.assert_not_awaited()

            draft["steps"][0].update(device_id="source", capability="tick")
            draft["steps"][1]["inputs"]["message"] = "draft"
            self.assertTrue(client.put(path, json={**draft, "revision": 1}).json()["manual_trigger"])
            response = client.post(f"{path}/run")
            self.assertEqual(response.status_code, 200)
            result = response.json()
            self.assertEqual((result["status"], result["revision"]), ("succeeded", 1))
            self.assertEqual(invoke.await_args.args[:3], ("target", "write", {"message": "published"}))
            self.assertFalse(invoke.await_args.args[-1])
            self.assertEqual(client.get(f"{path}/runs").json(), [result])

            client.post(f"{path}/pause")
            self.assertEqual(client.post(f"{path}/run").status_code, 409)
            self.assertEqual(invoke.await_count, 1)
