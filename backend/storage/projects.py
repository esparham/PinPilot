"""Versioned configuration export and transactional project import."""

from backend.sql import statement

import json
import secrets
from contextlib import closing
from functools import cache
from typing import Any, Literal
from urllib.parse import unquote_plus, urlsplit, urlunsplit
from uuid import uuid4

from pydantic import BaseModel, Field

from backend.devices.board import validate_pin_use
from backend.storage.db import connect, device_name_keys
from backend.plugins import get_device_definition, plugin_summaries
from backend.plugins.base import PinRole
from backend.plugins.core.contracts import credential_id
from backend.plugins.core.interfaces import InterfaceBinding, connected_definition, interface_order, resolve_binding
from backend.plugins.v2 import KINDS, configuration_options, public_options
from backend.automation.workflows import Draft, SENSITIVE_KEYS, dump
from backend.automation.forms import FORM_TRIGGER, FormDesign
from backend.automation.graph import check_reference_cycles
from backend.automation.models import STATE_MACHINE_EVENT, WEBHOOK_SEND
from backend.automation.state_machines import Machine, StateMachines, calls, sql as machine_sql, validate_definition


class ProjectDevice(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    kind: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=100)
    connection: InterfaceBinding | None = None
    pins: list[int] = Field(default_factory=list, max_length=40)
    options: dict[str, Any] = Field(default_factory=dict)
    omitted_options: list[str] = Field(default_factory=list)
    workflow_only: bool = False


class ProjectWorkflow(BaseModel):
    id: str | None = None
    draft: Draft
    published: Draft | None = None


class ProjectMachine(BaseModel):
    id: str
    draft: Machine
    published: Machine | None = None


class ProjectForm(BaseModel):
    id: str
    draft: FormDesign
    published: FormDesign | None = None


def form_reference(step):
    return step.kind == "wait_form" or (step.kind == "trigger" and step.capability == FORM_TRIGGER)


def require_project_form(form_id, known):
    if not isinstance(form_id, str) or form_id not in known:
        raise ValueError("References a form missing from this project")


class Project(BaseModel):
    version: Literal[1]
    devices: list[ProjectDevice]
    workflows: list[ProjectWorkflow]
    plugins: list[str] = Field(default_factory=list)
    state_machines: list[ProjectMachine] = Field(default_factory=list)
    forms: list[ProjectForm] = Field(default_factory=list)


class ImportRequest(BaseModel):
    project: Project
    mapping: dict[str, str] = Field(default_factory=dict)


def is_webhook_secret(name):
    name = name.lower().replace("-", "_")
    return (
        name in SENSITIVE_KEYS | {"auth", "key", "sig", "signature", "username"}
        or name.endswith(("_api_key", "_password", "_secret", "_signature", "_token"))
    )


def clean_url(value, *, keep_query=False):
    try:
        parsed = urlsplit(value)
    except ValueError:
        return ""
    query = ""
    if keep_query:
        # Keep the original encoding and order of each retained parameter.
        query = "&".join(
            item for item in parsed.query.split("&")
            if not is_webhook_secret(unquote_plus(item.partition("=")[0]))
        )
    return urlunsplit((parsed.scheme, parsed.netloc.rsplit("@", 1)[-1], parsed.path, query, ""))


def clean_configuration(value):
    if isinstance(value, dict):
        return {name: clean_configuration(item) for name, item in value.items()
                if credential_id(item) or name.lower().replace("-", "_") not in SENSITIVE_KEYS | {"headers", "headers_json", "query_json", "username"}}
    if isinstance(value, list):
        return [clean_configuration(item) for item in value]
    if isinstance(value, str) and value.lower().startswith(("http://", "https://")):
        return clean_url(value)
    return value


def export_draft(raw):
    draft = Draft.model_validate_json(raw)
    draft.pins = {}
    for step in draft.steps:
        inputs = step.inputs
        step.inputs = clean_configuration(inputs)
        if step.kind == "action" and step.capability == WEBHOOK_SEND and step.device_id is None:
            url = inputs.get("url")
            if isinstance(url, str) and url.lower().startswith(("http://", "https://")):
                step.inputs["url"] = clean_url(url, keep_query=True)
            headers = inputs.get("headers")
            if isinstance(headers, dict):
                step.inputs["headers"] = {
                    name: value for name, value in headers.items() if not is_webhook_secret(name)
                }
    return draft


def export_machine(raw):
    machine = Machine.model_validate_json(raw)
    for call in calls(machine):
        call.inputs = clean_configuration(call.inputs)
    return machine


def export_project():
    devices, workflows, machines, forms = [], [], [], []
    with closing(connect()) as db, db:
        for row in db.execute(statement("projects.export_project_select")):
            config = json.loads(row["config_json"])
            original = configuration_options(row["kind"], config.get("options", {}))
            try:
                schema = get_device_definition(row["kind"]).options_schema
                options = clean_configuration(public_options(schema, original))
            except ValueError:
                options = {}
            devices.append(ProjectDevice(id=row["id"], kind=row["kind"], name=row["name"],
                                         pins=config.get("pins") or ([config["pin"]] if config.get("pin") is not None else []),
                                         connection=config.get("connection"), options=options, workflow_only=config.get("workflow_only", False),
                                         omitted_options=sorted(key for key, value in original.items()
                                                                               if value not in (None, "", [], {}, "{}")
                                                                               and value != options.get(key))))
        for row in db.execute(statement("projects.export_project_select_2")):
            workflows.append(ProjectWorkflow(id=row["id"], draft=export_draft(row["draft_json"]),
                                             published=export_draft(row["published_json"]) if row["published_json"] else None))
        for row in db.execute(machine_sql('list')):
            machines.append(ProjectMachine(id=row['id'], draft=export_machine(row['draft_json']),
                                           published=export_machine(row['published_json']) if row['published_json'] else None))
        for row in db.execute(statement("forms.list")):
            forms.append(ProjectForm(id=row["id"], draft=FormDesign.model_validate_json(row["draft_json"]),
                                     published=FormDesign.model_validate_json(row["published_json"])
                                     if row["published_json"] else None))
    kinds = {item.kind for item in devices}
    dependencies = [f"{plugin['plugin_id']}@{plugin['version']}" for plugin in plugin_summaries()
                    if any(device["kind"] in kinds for device in plugin["devices"])]
    return Project(version=1, devices=devices, workflows=workflows, plugins=sorted(set(dependencies)), state_machines=machines, forms=forms)


def preview_project(request, manager, workflows):
    devices = request.project.devices
    existing = {item["id"]: item for item in manager.list_devices()}
    occupied = {pin for item in existing.values() for pin in item.get("pins", [])}
    with closing(connect()) as db:
        names = device_name_keys(db)
    missing, errors, versions = set(), [], []
    installed = {plugin["plugin_id"]: plugin["version"] for plugin in plugin_summaries()}
    for dependency in request.project.plugins:
        name, _, version = dependency.rpartition("@")
        if name in installed and installed[name] != version:
            versions.append({"plugin": name, "source": version, "destination": installed[name]})
    by_id = {item.id: item for item in devices}
    exported_ids = set(by_id)
    if len(exported_ids) != len(devices):
        errors.append("Project device IDs must be unique")
    if request.mapping.keys() - exported_ids:
        errors.append("Mappings must refer to devices in this project")
    form_ids = {item.id for item in request.project.forms}
    if len(form_ids) != len(request.project.forms):
        errors.append("Duplicate form IDs")
    for item in request.project.forms:
        if item.published:
            try:
                item.published.validate_publication()
            except ValueError as exc:
                errors.append(f"{item.draft.title}: {exc}")
    workflow_ids = [item.id for item in request.project.workflows if item.id]
    if len(set(workflow_ids)) != len(workflow_ids):
        errors.append("Project workflow IDs must be unique")
    machine_ids = {item.id for item in request.project.state_machines}
    if len(machine_ids) != len(request.project.state_machines):
        errors.append("Project state machine IDs must be unique")
    for item in request.project.state_machines:
        for machine in (item.draft, item.published):
            if machine:
                try:
                    validate_definition(machine)
                    if any(call.workflow_id not in workflow_ids for call in calls(machine)):
                        raise ValueError("References a subworkflow missing from this project")
                    if any(edge.kind == "device" and edge.device_id not in exported_ids for edge in machine.transitions):
                        raise ValueError("References a device missing from this project")
                except ValueError as exc:
                    errors.append(f"{machine.name}: {exc}")
    published_workflows = {item.id: item.published for item in request.project.workflows if item.id and item.published}

    @cache
    def resolved_definition(device_id):
        if device_id in request.mapping:
            return manager.definition(request.mapping[device_id])
        item = by_id[device_id]
        _, definition, _ = KINDS[item.kind].resolve(item.kind, item.options)
        return definition

    @cache
    def workflow_definition(device_id):
        definition = resolved_definition(device_id)
        if device_id in request.mapping:
            return definition
        connection = by_id[device_id].connection
        if connection is None:
            return connected_definition(definition)
        provider = resolved_definition(connection.interface_id)
        interface = provider.hardware_interface
        if not interface:
            raise ValueError("Provider is not a hardware interface")
        capabilities, _ = resolve_binding(definition, interface, connection.terminals, provider.kind)
        return connected_definition(definition, capabilities)

    for snapshots in ({item.id: item.draft for item in request.project.workflows if item.id}, published_workflows):
        try:
            check_reference_cycles(snapshots, snapshots)
        except ValueError as exc:
            errors.append(str(exc))
    for item in request.project.workflows:
        for draft in (item.draft, item.published):
            if draft:
                for step in draft.steps:
                    if form_reference(step) and "form_id" in step.inputs:
                        try:
                            require_project_form(step.inputs["form_id"], form_ids)
                        except ValueError as exc:
                            errors.append(f"{draft.name}: {exc}")
            if draft and any(step.capability == STATE_MACHINE_EVENT and (not isinstance(step.inputs.get("machine_id"), str) or step.inputs["machine_id"] not in machine_ids)
                             for step in draft.steps):
                errors.append(f"{draft.name}: References a state machine missing from this project")
            if draft and any(step.kind == "call" and step.capability not in workflow_ids for step in draft.steps):
                errors.append(f"{draft.name}: References a subworkflow missing from this project")
        if item.published:
            try:
                if any(step.device_id and step.device_id not in exported_ids for step in item.published.steps):
                    raise ValueError("References a device that is missing from this project")
                workflows.validate(item.published, item.id, published_workflows, check_callers=False,
                                   definition_for=workflow_definition,
                                   form_available=lambda ident: require_project_form(ident, form_ids))
            except (ValueError, OSError, ImportError, RuntimeError, KeyError, TypeError) as exc:
                errors.append(f"{item.published.name}: {exc}")
    try:
        interface_order(devices, lambda item: item.id, lambda item: item.connection and item.connection.interface_id)
    except ValueError as exc:
        errors.append(str(exc))
    endpoint_owners = set()
    for active in existing.values():
        if connection := active.get("connection"):
            parent = existing.get(connection["interface_id"])
            if parent:
                interface = parent["definition"].get("hardware_interface")
                if interface:
                    pins = {endpoint["pin"] for endpoint in interface["endpoints"]
                            if endpoint["id"] in connection["terminals"].values()}
                    endpoint_owners.update((parent["id"], pin) for pin in pins)
    for item in devices:
        if item.id in request.mapping:
            match = request.mapping[item.id]
            if match not in existing or existing[match]["kind"] != item.kind:
                errors.append(f"{item.name}: select an available device of kind {item.kind}")
            continue
        name = item.name.strip().lower()
        if not name:
            errors.append("Enter a device or data source name.")
        elif name in names:
            errors.append(f"{item.name}: a device or data source already uses this name")
        names.add(name)
        try:
            definition = get_device_definition(item.kind)
        except ValueError:
            missing.add(item.kind)
            continue
        if len(item.pins) != (0 if item.connection else definition.pins) or len(set(item.pins)) != len(item.pins):
            errors.append(f"{item.name}: requires {definition.pins} distinct pins")
        roles = definition.pin_roles or (PinRole.DIGITAL,) * definition.pins
        if item.connection:
            parent = by_id.get(item.connection.interface_id)
            if not parent or parent.id == item.id:
                errors.append(f"{item.name}: select an interface included in the project")
            else:
                try:
                    mapped = existing.get(request.mapping.get(parent.id))
                    if mapped:
                        interface = mapped["definition"].get("hardware_interface")
                    else:
                        package = KINDS.get(parent.kind)
                        if package is None or not package.contract(parent.kind).hardware_interface:
                            raise ValueError("Provider is not an installed hardware interface")
                        interface = resolved_definition(parent.id).hardware_interface
                    if not interface:
                        raise ValueError("Provider is not a hardware interface")
                    _, pins = resolve_binding(definition, interface, item.connection.terminals, mapped["kind"] if mapped else parent.kind)
                    claims = {(request.mapping.get(parent.id, parent.id), pin) for pin in pins}
                    if claims.intersection(endpoint_owners):
                        raise ValueError("An interface pin is already assigned")
                    endpoint_owners.update(claims)
                except (ValueError, RuntimeError) as exc:
                    errors.append(f"{item.name}: {exc}")
        if (fixed := definition.pin_constraints.get("fixed_bcm")) and not item.connection and item.pins != fixed:
            errors.append(f"{item.name}: requires BCM pins {', '.join(map(str, fixed))} in this order")
        for pin, role in zip(item.pins, roles):
            try:
                validate_pin_use(manager.board, pin, role)
            except ValueError as exc:
                errors.append(f"{item.name}: {exc}")
            # The hardware manager allows shared bus pins and validates the full bus resource.
            if role in (PinRole.DIGITAL, PinRole.SOFTWARE_PWM):
                if pin in occupied:
                    errors.append(f"{item.name}: BCM {pin} is in use")
                occupied.add(pin)
        for field in definition.options_schema:
            if field.get("type") == "secret" and field.get("required") and not item.options.get(field["name"]):
                errors.append(f"{item.name}: enter {field.get('label', field['name'])}")
        if definition.setup_editor == "http":
            required = {"basic": ("username", "password"), "bearer": ("token",), "api_key": ("api_key_value",)}
            keys = required.get(str(item.options.get("auth_type")), ())
            for key in keys:
                if key != "username" and item.options.get("credential_id"):
                    continue
                if not item.options.get(key):
                    errors.append(f"{item.name}: enter {key}")
    return {"missing_plugins": sorted(missing), "errors": errors, "version_changes": versions}


def import_project(request, manager, workflows, callback):
    preview = preview_project(request, manager, workflows)
    if preview["errors"] or preview["missing_plugins"]:
        raise ValueError("; ".join(preview["errors"] + [f"Missing plugin: {kind}" for kind in preview["missing_plugins"]]))
    mapping = dict(request.mapping)
    allocated = []
    committed = False
    try:
        # Open devices before taking the SQLite write lock. Events from these
        # instances are held until their rows and workflows have been saved.
        for item in interface_order(request.project.devices, lambda item: item.id,
                                    lambda item: item.connection and item.connection.interface_id):
            if item.id in mapping:
                continue
            ident = str(uuid4())
            options = configuration_options(item.kind, item.options)
            config = {"pins": item.pins, "options": options}
            if item.connection:
                config["connection"] = item.connection.model_dump()
                config["connection"]["interface_id"] = mapping[item.connection.interface_id]
            if item.workflow_only:
                config["workflow_only"] = True
            allocated.append((ident, item, config, {}))
            state = manager.add_device(ident, item.kind, config,
                                       lambda event, ident=ident: lambda *args, **kwargs:
                                       callback(ident, event)(*args, **kwargs) if committed else None)
            allocated[-1] = (ident, item, config, state)
            mapping[item.id] = ident

        workflow_mapping = {item.id: uuid4().hex for item in request.project.workflows if item.id}
        machine_mapping = {item.id: uuid4().hex for item in request.project.state_machines}
        form_mapping = {item.id: uuid4().hex for item in request.project.forms}

        def remap_machine(machine):
            machine = machine.model_copy(deep=True)
            for edge in machine.transitions:
                if edge.kind == "device":
                    edge.device_id = mapping.get(edge.device_id)
            for call in calls(machine):
                call.workflow_id = workflow_mapping[call.workflow_id]
            return machine

        def remap(draft, strict):
            draft = draft.model_copy(deep=True)
            for step in draft.steps:
                if step.kind == "call":
                    step.capability = workflow_mapping[step.capability]
                if form_reference(step) and "form_id" in step.inputs:
                    step.inputs["form_id"] = form_mapping[step.inputs["form_id"]]
                if step.capability == STATE_MACHINE_EVENT:
                    step.inputs["machine_id"] = machine_mapping[step.inputs["machine_id"]]
                if step.device_id:
                    mapped = mapping.get(step.device_id)
                    if mapped is None and strict:
                        raise ValueError(f"Workflow references an unmapped device: {step.device_id}")
                    step.device_id = mapped
            return draft

        prepared = []
        for item in request.project.workflows:
            draft = remap(item.draft, False)
            published = remap(item.published, True) if item.published else None
            ident = workflow_mapping[item.id] if item.id else str(uuid4())
            prepared.append((ident, draft, published))
        snapshots = {ident: published for ident, _, published in prepared if published}
        imported_forms = set(form_mapping.values())
        validated = [(ident, draft, published, workflows.validate(
            published, ident, snapshots, form_available=lambda form_id: require_project_form(form_id, imported_forms)
        )[0] if published else None) for ident, draft, published in prepared]
        with closing(connect()) as db, db:
            for item in request.project.forms:
                db.execute(statement("forms.import"), (
                    form_mapping[item.id], item.draft.model_dump_json(),
                    item.published.model_dump_json() if item.published else None,
                    secrets.token_urlsafe(24) if item.published else None,
                ))
            for ident, item, config, state in allocated:
                db.execute(statement("projects.import_project_insert"),
                           (ident, item.name.strip(), item.kind, json.dumps(config), json.dumps(state)))
            for ident, draft, published, trigger in validated:
                db.execute(statement("projects.import_project_insert_2"),
                           (ident, dump(draft.model_dump()), 2 if published and draft != published else 1))
                if published:
                    workflows.store_published(db, ident, published, trigger, 1, False)
            machine_runtime = StateMachines(workflows, None)
            for item in request.project.state_machines:
                ident = machine_mapping[item.id]
                draft = remap_machine(item.draft)
                published = remap_machine(item.published) if item.published else None
                machine_runtime.validate(draft, db)
                db.execute(machine_sql("create"), (ident, dump(draft.model_dump())))
                if published:
                    machine_runtime.validate(published, db, live=True)
                    snapshot = dump(published.model_dump())
                    db.execute(machine_sql("publish"), (snapshot, 1, "paused", ident))
                    db.execute(machine_sql("revision"), (ident, 1, 0, snapshot))
        committed = True
    finally:
        if not committed:
            for ident, *_ in reversed(allocated):
                manager.remove(ident)
    result = {"devices": len(allocated), "workflows": len(prepared)}
    if request.project.state_machines:
        result["state_machines"] = len(request.project.state_machines)
    return result
