"""Workflow graph connections and logic validation."""

from __future__ import annotations

from sys import float_info

from backend.automation.models import Step, SUBWORKFLOW_TRIGGER
from backend.automation.values import map_values, reference


def ancestors(step, steps, *, bindings=False):
    visiting = set()
    visited = {}

    def walk(node):
        if node.id in visiting:
            raise ValueError("Workflow connections contain a cycle")
        if node.id in visited:
            return visited[node.id]
        visiting.add(node.id)
        paths = []
        for parent, _ in node.connections():
            if parent not in steps:
                raise ValueError(f"Step '{step_name(node)}' has a missing connection")
            paths.append({parent} | walk(steps[parent]))
        visiting.remove(node.id)
        visited[node.id] = (set.intersection(*paths) if bindings else set.union(*paths)) if paths else set()
        return visited[node.id]

    return walk(step)



def check_reference_cycles(drafts, roots):
    visiting, checked = set(), set()

    def walk(ident):
        if ident in visiting:
            raise ValueError("Subworkflow references contain a cycle")
        if ident in checked or ident not in drafts:
            return
        visiting.add(ident)
        for step in drafts[ident].steps:
            if step.kind == "call":
                walk(step.capability)
        visiting.remove(ident)
        checked.add(ident)

    for ident in roots:
        walk(ident)

def iteration_owners(step, steps):
    while step.after is not None:
        if step.route == "each":
            yield step.after
        step = steps[step.after]


def graph(draft, *, check_bindings=True):
    steps = {step.id: step for step in draft.steps}
    if check_bindings and any(step.kind == "gap" for step in draft.steps):
        raise ValueError("Replace or remove empty workflow steps first")
    triggers = [step for step in draft.steps if step.kind == "trigger"]
    if len(steps) != len(draft.steps) or len(triggers) != 1:
        raise ValueError("A workflow needs one trigger and unique step IDs")
    trigger = triggers[0]
    if trigger.after is not None:
        raise ValueError("The trigger must be the first step")
    returns = [step for step in draft.steps if step.kind == "return"]
    if check_bindings and trigger.capability == SUBWORKFLOW_TRIGGER:
        if len(returns) != 1 or trigger.device_id is not None:
            raise ValueError("A subworkflow needs one Return outputs step and a subworkflow trigger")
    elif check_bindings and returns:
        raise ValueError("Return outputs requires a subworkflow trigger")
    for step in draft.steps:
        chain = ancestors(step, steps)
        if check_bindings and step.kind == "wait_form" and trigger.capability == SUBWORKFLOW_TRIGGER:
            raise ValueError("Form waits belong in the calling workflow.")
        if step.kind == "return" and tuple(iteration_owners(step, steps)):
            raise ValueError("Return outputs must be outside loops")
        if step.merge_from and step.kind != "merge":
            raise ValueError("Only Merge branches can connect to additional steps")
        if step.id == trigger.id:
            continue
        if trigger.id not in chain:
            raise ValueError(f"Step '{step.name or step.id}' must connect to the trigger")
        if step.after is None:
            raise ValueError(f"Step '{step_name(step)}' needs a primary connection")
        for parent_id, route in step.connections():
            parent = steps[parent_id]
            if parent.kind != "gap" and route not in parent.routes():
                raise ValueError(f"Connect '{step_name(step)}' to an available branch on '{step_name(parent)}'")
        if step.kind == "merge":
            sources = [parent for parent, _ in step.connections()]
            if len(set(sources)) != len(sources):
                raise ValueError(f"'{step_name(step)}' needs distinct branch connections")
            scope = tuple(iteration_owners(step, steps))
            if any(tuple(iteration_owners(steps[source], steps)) != scope for source in step.merge_from):
                raise ValueError(f"'{step_name(step)}' can only merge outputs within the same loop scope")
        for group in (step.cases, step.rules):
            if len({entry.id for entry in group}) != len(group):
                raise ValueError(f"'{step_name(step)}' has duplicate cases or rules")
        if step.kind == "show" and (set(step.inputs) != {"value"} or not reference(step.inputs["value"])):
            raise ValueError(f"'{step_name(step)}' requires an output from an earlier step")

        def check(source, path):
            if source not in allowed:
                raise ValueError(f"Step '{step.name or step.id}' can only use outputs from earlier steps on its path")
            origin = steps[source]
            while origin.kind == "wait":
                origin = steps[origin.after]
            available = {"trigger": {"payload"}, "action": {"result", "state"},
                         "wait_event": {"payload", "result"}, "wait_form": {"payload", "result"}}.get(origin.kind, {"result"})
            if path and path[0] not in available:
                raise ValueError(f"Step '{step.name or step.id}' references an unknown output section")

        if check_bindings:
            allowed = ancestors(step, steps, bindings=True)
            map_values(step.active_inputs(), check)
    return trigger, steps


def step_name(step: Step):
    if step.kind == "wait_event":
        return step.name or "Wait for event"
    if step.kind == "wait_form":
        return step.name or "Wait for form submission"
    return step.name or step.capability or {"show": "Show result", "foreach": "For each", "wait": "Wait",
                                          "merge": "Merge branches"}.get(step.kind, step.kind)


def validate_logic(step, inputs):
    keys = set(inputs)
    if step.kind == "merge":
        if not step.merge_from or keys:
            raise ValueError("Connect at least two branch outputs")
    elif step.uses_shared_value():
        if not step.cases or keys != {"value", *(case.id for case in step.cases)}:
            raise ValueError("Set a value to match and fill in each case")
    elif step.kind == "if":
        if step.condition_mode == "javascript":
            if not step.condition_js.strip() or keys - {"data"}:
                raise ValueError("Write a JavaScript condition with one optional data input")
        elif step.condition_mode in {"all", "any"}:
            if not step.rules or keys != {f"{rule.id}_{side}" for rule in step.rules for side in ("left", "right")}:
                raise ValueError("Complete both values in each comparison rule")
        elif step.condition_mode == "cases":
            if not step.cases or keys != {f"{case.id}_{side}" for case in step.cases for side in ("left", "right")}:
                raise ValueError("Complete both comparison values in each case")
        elif keys != {"left", "right"}:
            raise ValueError("A condition requires both comparison values")
    elif step.kind == "transform":
        if not step.condition_js.strip() or keys - {"data"}:
            raise ValueError("Write a JavaScript transform with one optional data input")
    elif step.kind == "foreach" and keys != {"items"}:
        raise ValueError("Choose an array for For each")
    elif step.kind == "wait":
        seconds = inputs.get("seconds")
        if keys != {"seconds"} or type(seconds) not in (int, float) or not 0 <= seconds <= 300:
            raise ValueError("Wait duration must be a number from 0 to 300 seconds")
    elif step.kind in {"wait_event", "wait_form"}:
        if step.kind == "wait_form":
            if not isinstance(inputs.get("form_id"), str):
                raise ValueError("Select a published form.")
            keys -= {"form_id"}
        if keys != {"seconds"}:
            raise ValueError("Set a timeout or choose No timeout.")
        seconds = inputs["seconds"]
        if seconds is not None and (type(seconds) not in (int, float) or not 1 <= seconds <= float_info.max):
            raise ValueError("Timeout must be a finite number of at least 1 second, or null for no timeout.")
