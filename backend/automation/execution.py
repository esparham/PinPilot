"""Workflow step execution and bounded run history."""

from __future__ import annotations

from backend.sql import statement
import asyncio
import json
import time
from contextlib import closing
from uuid import uuid4
from backend.storage.db import connect
from backend.runtime.javascript import run_js_function
from backend.plugins.core.translations import english_text
from backend.plugins.v2 import redact as redact_options
from backend.automation.models import MAX_RUN_BYTES, MAX_LOOP_ITEMS, MAX_STEP_EXECUTIONS, COMPARISONS, SUBWORKFLOW_TRIGGER
from backend.automation.values import dump, lookup, map_values, recorded, redact, resolve_action_input
from backend.automation.graph import ancestors, iteration_owners, step_name, validate_logic


async def execute_run(self, draft, trigger, steps, payload, *, mode, selected, previous,
                   workflow_id, revision, chain, path, replay, progress_id,
                   budget=None, parent_run=None, returned=None, event_run=None, event_samples=None):
    root = event_run.run if event_run and parent_run is None else None
    ident = root["id"] if root is not None else uuid4().hex
    journal = event_run.form_context["journal"] if root is not None and event_run.form_context else None
    visit_number = 0
    started = root["started_at"] if root is not None else time.time()
    live = mode == "live"
    pins = {} if live else draft.pins
    data = {trigger.id: {"payload": payload}, **(previous or {}), **pins}
    if live or trigger.id not in pins:
        data[trigger.id] = {"payload": payload}
    statuses = {}
    inspection_steps = set()
    payload_bytes = 0
    if budget is None:
        budget = [0]
    loop_scopes = {step.id: tuple(iteration_owners(step, steps)) for step in draft.steps}
    dependencies = {step.id: ancestors(step, steps) for step in draft.steps}
    binding_sources = {step.id: ancestors(step, steps, bindings=True) for step in draft.steps}
    completed_routes = {}
    children = {}
    for step in draft.steps:
        if step.kind != "merge":
            children.setdefault(step.after, []).append(step)
    run = root if root is not None else {
        "id": ident, "workflow_id": workflow_id, "revision": revision, "mode": mode,
        "started_at": started, "status": "running",
    }
    run.update(steps=statuses, trigger_id=trigger.id)
    if parent_run:
        run["parent_run_id"] = parent_run
    needed = set(steps)
    if mode == "step":
        needed = {selected}
    elif mode == "through":
        needed = {selected, *dependencies[selected]}
        full_loops = {step.id for step in draft.steps if step.kind == "foreach"
                      and (step.id == selected or any((step.id, "next") in steps[ident].connections()
                                                      for ident in needed))}
        needed.update(ident for ident, owners in loop_scopes.items() if full_loops.intersection(owners))
    if any(steps[ident].kind == "gap" for ident in needed):
        raise ValueError("Replace or remove empty workflow steps on this path first")
    merges = sorted((step for step in draft.steps if step.kind == "merge" and step.id in needed),
                    key=lambda step: len(dependencies[step.id]))
    for step in merges:
        validate_logic(step, step.inputs)

    async def run_merges(owner):
        for step in merges:
            if next(iter(loop_scopes[step.id]), None) != owner:
                continue
            if any(statuses.get(source, {}).get("status") == "failed" for source in dependencies[step.id]):
                continue
            if any(completed_routes.get(source) == route for source, route in step.connections()):
                await visit(step)

    async def report_step(step_id, running):
        if self.on_step_progress and (workflow_id or progress_id):
            await self.on_step_progress({
                "workflow_id": workflow_id, "progress_id": progress_id, "run_id": ident,
                "step_id": step_id, "running": running,
            })

    async def follow(step, route):
        if mode != "step":
            completed_routes[step.id] = route
            for child in children.get(step.id, ()):
                if child.route == route:
                    await visit(child)

    async def visit(step):
        nonlocal payload_bytes, visit_number
        if step.id not in needed:
            return
        visit_number += 1
        visit_key = str(visit_number)
        if journal is not None and visit_key in journal:
            saved = journal[visit_key]
            if saved["step"] != step.id:
                raise ValueError("Could not restore the workflow checkpoint.")
            budget[0] += saved["count"]
            statuses[step.id] = saved["status"]
            if saved["status"].get("kind") == "show" or step.kind == "action":
                inspection_steps.add(step.id)
            if saved["route"] is not None:
                data[step.id] = saved["data"]
                payload_bytes += len(dump(saved["data"]).encode())
                await follow(step, saved["route"])
            return
        before_budget = budget[0]
        stamp = time.monotonic()
        ready = False
        selected_route = "next"
        status = {"status": "succeeded", "name": step_name(step)}
        fields = []
        inputs = {}
        case_condition = step.kind == "if" and step.condition_mode == "cases"
        shared_value = step.uses_shared_value()
        if step.kind in {"show", "foreach"}:
            status["kind"] = step.kind
        if step.kind == "show":
            inspection_steps.add(step.id)
        statuses[step.id] = status
        try:
            await report_step(step.id, True)
            if self.resetting:
                raise ValueError("PinPilot is resetting")
            if event_run:
                event_run.check_cancelled()
            budget[0] += 1
            if budget[0] > MAX_STEP_EXECUTIONS:
                raise ValueError(f"A workflow run can execute up to {MAX_STEP_EXECUTIONS} steps")
            if step.id in pins and step.kind != "foreach":
                status["status"] = "pinned"
            elif step.kind != "trigger":
                allowed = binding_sources[step.id]
                action = self.capability(step) if step.kind == "action" else {}
                inspecting = step.kind == "show" or action.get("inspection_only")
                scripted_condition = step.kind == "if" and step.condition_mode == "javascript"
                if inspecting:
                    inspection_steps.add(step.id)
                    status["name"] = step.name or english_text(action.get("label")) or status["name"]

                def resolve(source, pieces):
                    if source not in allowed:
                        raise ValueError("Choose an output from an earlier step on this path")
                    if source not in data:
                        earlier = steps[source]
                        name = step_name(earlier)
                        if not earlier.name and earlier.kind in {"trigger", "action"}:
                            try:
                                name = english_text(self.capability(earlier).get("label")) or name
                            except ValueError:
                                pass
                        raise ValueError(f"Run the earlier step '{name}' to supply this input")
                    if (not live and not replay and source == trigger.id and trigger.device_id
                            and len(pieces) > 1 and pieces[0] == "payload" and data[source].get("payload") == {}):
                        raise ValueError(f"Trigger sample is missing '{pieces[1]}'. Capture an event or enter a sample.")
                    if inspecting:
                        return lookup(redact(data[source]), pieces)
                    value = lookup(data[source], pieces)
                    if not live and value == "[redacted]":
                        raise ValueError("This output is redacted. Supply a test value for this input.")
                    return value

                active_inputs = step.active_inputs()

                def resolve_input(field_name):
                    try:
                        inputs[field_name] = map_values(active_inputs[field_name], resolve)
                    except ValueError as exc:
                        status["input_errors"] = {field_name: str(exc)}
                        raise ValueError(f"Input '{field_name}': {exc}") from exc
                    return inputs[field_name]

                if not case_condition:
                    for field_name in active_inputs:
                        resolve_input(field_name)
                if not inspecting and not scripted_condition and step.kind not in {"foreach", "transform"}:
                    status["inputs"] = inputs
                validate_logic(step, active_inputs if case_condition or step.kind in {"wait_event", "wait_form"} else inputs)
                if step.kind == "action":
                    values = {**inputs}
                    fields = action.get("parameters", [])
                    for field in fields:
                        name = field["name"]
                        if "inputs" in status and field.get("type") == "secret" and name in inputs:
                            # Preserve the in-memory value for invocation while masking inspection.
                            status["inputs"] = {**status["inputs"], name: "[redacted]"}
                        value = values.get(name)
                        try:
                            if name in values:
                                values[name] = resolve_action_input(field, step.inputs.get(name), value)
                        except (ValueError, TypeError) as exc:
                            status["input_errors"] = {name: str(exc)}
                            raise ValueError(f"Input '{name}': {exc}") from exc
                    if replay:
                        if step.id not in (previous or {}):
                            raise ValueError("Replay requires a recorded output or a fixture for this action")
                        data[step.id] = previous[step.id]
                    else:
                        data[step.id] = await self.invoke(step.device_id, step.capability, values, chain or ident, path, not live)
                        if diagnostic := data[step.id].pop("script_output", None):
                            status["script_output"] = redact_options(fields, inputs, diagnostic)
                elif step.kind == "call":
                    if replay:
                        if step.id not in (previous or {}):
                            raise ValueError("Replay requires a recorded subworkflow output")
                        data[step.id] = previous[step.id]
                    else:
                        output = {}
                        child = await self.call_subworkflow(step.capability, inputs, live=live, chain=chain or ident,
                                                            path=path, budget=budget, parent_run=ident, output=output,
                                                            event_run=event_run, event_samples=event_samples)
                        status["subworkflow_run"] = {"id": child["id"], "workflow_id": step.capability,
                                                     "revision": child["revision"], "status": child["status"]}
                        if not live:
                            status["subworkflow_run"]["steps"] = {
                                key: {field: item[field] for field in ("name", "status", "error", "duration_ms")
                                      if field in item} for key, item in child["steps"].items()
                            }
                        if child["status"] == "failed":
                            raise ValueError(next((item["error"] for item in child["steps"].values() if item.get("error")),
                                                  child.get("error", "Subworkflow failed")))
                        data[step.id] = {"result": output}
                elif case_condition:
                    branch, name = "default", "Default"
                    for index, case in enumerate(step.cases, start=1):
                        left = resolve_input(f"{case.id}_left")
                        right = resolve_input(f"{case.id}_right")
                        if COMPARISONS[case.comparison](left, right):
                            branch, name = case.id, case.name.strip() or f"Case {index}"
                            break
                    data[step.id] = {"result": {"matched": branch != "default", "branch": branch, "case": name}}
                elif shared_value:
                    value = inputs["value"]
                    encoded_value = json.dumps(value, sort_keys=True)
                    branch, name = "default", "Default"
                    for index, case in enumerate(step.cases, start=1):
                        target = inputs[case.id]
                        if case.comparison in {"eq", "ne"}:
                            equal = encoded_value == json.dumps(target, sort_keys=True)
                            matched = equal if case.comparison == "eq" else not equal
                        else:
                            matched = COMPARISONS[case.comparison](value, target)
                        if matched:
                            branch, name = case.id, case.name.strip() or f"Case {index}"
                            break
                    result = {"value": value, "branch": branch, "case": name}
                    if step.kind == "if":
                        result["matched"] = branch != "default"
                    data[step.id] = {"result": result}
                elif step.kind == "if":
                    if scripted_condition:
                        matched = await asyncio.to_thread(run_js_function, step.condition_js, inputs.get("data"), "condition")
                    elif step.condition_mode in {"all", "any"}:
                        combine = all if step.condition_mode == "all" else any
                        matched = combine(COMPARISONS[rule.comparison](inputs[f"{rule.id}_left"], inputs[f"{rule.id}_right"])
                                          for rule in step.rules)
                    else:
                        matched = COMPARISONS[step.comparison](inputs["left"], inputs["right"])
                    data[step.id] = {"result": {"matched": matched}}
                elif step.kind == "transform":
                    raw = await asyncio.to_thread(run_js_function, step.condition_js, inputs.get("data"), "transform",
                                                  allow_null=True)
                    if not isinstance(raw, str):
                        raise ValueError("transform(data) must return a JSON value")
                    data[step.id] = {"result": {"value": json.loads(raw)}}
                elif step.kind == "merge":
                    branches = {source: data[source] for source, route in step.connections()
                                if completed_routes.get(source) == route}
                    data[step.id] = {"result": {"branches": branches}}
                    status["output"] = recorded({"result": {"branches": {
                        source: statuses[source].get("output", output) for source, output in branches.items()
                    }}})
                elif step.kind == "wait":
                    previous_output = resolve(step.after, [])
                    await self.delay(inputs["seconds"])
                    data[step.id] = previous_output
                    parent_output = statuses.get(step.after, {}).get("output")
                    status["output"] = recorded(previous_output) if parent_output is None else parent_output
                elif step.kind in {"wait_event", "wait_form"}:
                    if step.kind == "wait_event":
                        self.capability(step)
                    if replay:
                        if step.id not in (previous or {}):
                            raise ValueError("Replay requires a recorded event wait output")
                        data[step.id] = previous[step.id]
                    else:
                        if live:
                            status["status"] = "waiting"
                            if step.kind == "wait_form":
                                event_payload = await self.wait_for_form(event_run, step, visit_key)
                            else:
                                event_payload = await self.wait_for_event(event_run, step, inputs["seconds"])
                            status["status"] = "succeeded"
                        else:
                            default_sample = {} if inputs["seconds"] is None else None
                            event_payload = (event_samples or {}).get(step.id, default_sample)
                        data[step.id] = {"payload": event_payload, "result": {"received": event_payload is not None}}
                elif step.kind == "foreach":
                    items = inputs["items"]
                    if not isinstance(items, list):
                        raise ValueError("For each needs an array")
                    if len(items) > MAX_LOOP_ITEMS:
                        raise ValueError(f"For each can process up to {MAX_LOOP_ITEMS} items")
                    inspection_steps.add(step.id)
                    iterations = []
                    body = [ident for ident, owners in loop_scopes.items() if step.id in owners and ident in needed]
                    if body:
                        completed_routes[step.id] = "each"
                        for index, item in enumerate(items):
                            for body_id in body:
                                statuses.pop(body_id, None)
                                completed_routes.pop(body_id, None)
                                if body_id not in pins:
                                    data.pop(body_id, None)
                            data[step.id] = {"result": {"item": item, "index": index}}
                            for child in children.get(step.id, ()):
                                if child.route == "each":
                                    await visit(child)
                                    if any(statuses.get(ident, {}).get("status") == "failed" for ident in body):
                                        break
                            await run_merges(step.id)
                            iteration = {
                                body_id: {key: entry[key] for key in ("name", "status", "kind", "output", "error", "subworkflow_run") if key in entry}
                                for body_id in body if (entry := statuses.get(body_id)) is not None
                                and loop_scopes[body_id][0] == step.id
                            }
                            iterations.append({"index": index, "steps": iteration})
                            if any(statuses.get(ident, {}).get("status") == "failed" for ident in body):
                                status["output"] = recorded({"result": {"count": len(items), "iterations": iterations}})
                                raise ValueError(f"For each stopped on item {index + 1}")
                    data[step.id] = {"result": {"count": len(items), "iterations": iterations}}
                elif step.kind == "show":
                    data[step.id] = {"result": inputs["value"]}
                else:
                    data[step.id] = {"result": inputs}
            if event_run:
                event_run.check_cancelled()
            if shared_value or case_condition:
                selected_route = lookup(data[step.id], ["result", "branch"])
            elif step.kind == "if":
                selected_route = "true" if lookup(data[step.id], ["result", "matched"]) else "false"
            elif step.kind in {"wait_event", "wait_form"}:
                selected_route = "received" if lookup(data[step.id], ["result", "received"]) else "timeout"
            payload_bytes += len(dump(data[step.id]).encode())
            if payload_bytes > MAX_RUN_BYTES:
                raise ValueError("Workflow outputs exceed the run size limit")
            if "output" not in status:
                status["output"] = recorded(redact_options(fields, inputs, data[step.id]))
            ready = True
        except asyncio.CancelledError:
            status["status"] = (event_run.cancel_status if event_run else None) or "interrupted"
            raise
        except Exception as exc:
            completed_routes.pop(step.id, None)
            data.pop(step.id, None)
            error = redact_options(fields, inputs, str(exc))[:1000] or type(exc).__name__
            if diagnostic := getattr(exc, "script_output", None):
                status["script_output"] = redact_options(fields, inputs, diagnostic)
            if "input_errors" in status:
                status["input_errors"] = redact_options(fields, inputs, status["input_errors"])
            status.update(status="failed", error=error)
        finally:
            if "inputs" in status:
                status["inputs"] = recorded(redact_options(fields, inputs, status["inputs"]))
            status["duration_ms"] = round((time.monotonic() - stamp) * 1000)
            await report_step(step.id, False)
        # On recovery, traverse the same graph with completed outputs. A loop
        # rebuilds its iteration state from the journaled visits in its body.
        if journal is not None and step.kind != "foreach":
            journal[visit_key] = {
                "step": step.id, "status": status, "route": selected_route if ready else None,
                "data": data.get(step.id), "count": budget[0] - before_budget,
            }
        if ready:
            await follow(step, selected_route)

    await visit(steps[selected] if mode == "step" else trigger)
    if mode != "step":
        await run_merges(None)
    if event_run:
        event_run.check_cancelled()
    for step in steps:
        if step in needed and step not in statuses:
            statuses[step] = {"status": "skipped", "name": step_name(steps[step])}
    run["status"] = "failed" if any(item["status"] == "failed" for item in statuses.values()) else "succeeded"
    if trigger.capability == SUBWORKFLOW_TRIGGER and mode in {"live", "workflow"} and run["status"] == "succeeded":
        return_step = next(step for step in draft.steps if step.kind == "return")
        if statuses[return_step.id]["status"] not in {"succeeded", "pinned"}:
            run.update(status="failed", error="Subworkflow did not reach Return outputs")
            statuses[return_step.id].update(status="failed", error=run["error"])
        elif returned is not None:
            returned.update(data[return_step.id]["result"])
    run["duration_ms"] = round((time.time() - started) * 1000)
    if live:
        save_run(run, inspection_steps, clear_form_wait=journal is not None)
        self.activity("workflow", f"'{draft.name}' {run['status']}",
                      level="error" if run["status"] == "failed" else "info",
                      detail={"workflow_id": workflow_id, "run_id": ident})
    return run


def save_run(run, inspection_steps=(), *, clear_form_wait=False):
    try:
        encoded = dump(run)
    except ValueError:
        # Prioritize display steps when their source outputs duplicate the snapshot.
        summaries = {key: {k: v for k, v in item.items() if k not in {"inputs", "output"}}
                     for key, item in run["steps"].items()}
        displays = {key: item for key, item in run["steps"].items() if key in inspection_steps}
        snapshot = {**run, "steps": summaries}
        try:
            encoded = dump(snapshot)
        except ValueError:
            summaries = {key: {k: v for k, v in item.items() if k in {"name", "status", "kind"}}
                         for key, item in summaries.items()}
            snapshot["steps"] = summaries
            encoded = dump(snapshot)
        for key, item in displays.items():
            summary = summaries[key]
            if "output" not in item:
                continue
            summaries[key] = {**summary, "output": item["output"]}
            try:
                encoded = dump(snapshot)
            except ValueError:
                summaries[key] = summary
    workflow_id = run["workflow_id"]
    with closing(connect()) as db, db:
        if clear_form_wait:
            db.execute(statement("forms.checkpoint_delete"), (workflow_id,))
        inserted = db.execute(statement("workflow_execution.execute_run_insert"), (run["id"], encoded, workflow_id))
        if inserted.rowcount:
            db.execute(statement("workflow_execution.execute_run_delete"), (workflow_id, workflow_id))
