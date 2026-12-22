"""Persistent finite state machines and serialized event delivery."""
from __future__ import annotations

import asyncio
import json
import time
from collections import defaultdict
from contextlib import closing
from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.automation.models import COMPARISONS, Comparison, Draft, Step, StepPosition, STATE_MACHINE_EVENT
from backend.plugins.base import SAMPLED_READING
from backend.automation.values import dump, lookup, map_values, recorded
from backend.automation.workflows import subworkflow_signature
from backend.runtime.diagnostics import scrub
from backend.runtime.javascript import JS_MAX_SOURCE_CHARS, run_js_function
from backend.security.auth import require_user
from backend.sql import statement
from backend.storage.db import connect


class Action(BaseModel):
    workflow_id: str
    inputs: dict[str, Any] = Field(default_factory=dict)


class State(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=100)
    position: StepPosition | None = None
    entry: Action | None = None
    exit: Action | None = None


class ConditionRule(BaseModel):
    left: Any = None
    comparison: Comparison = 'eq'
    right: Any = None


class Condition(BaseModel):
    mode: Literal['all', 'any', 'javascript'] = 'all'
    rules: list[ConditionRule] = Field(default_factory=list, max_length=20)
    javascript: str = Field(default='', max_length=JS_MAX_SOURCE_CHARS)


class Transition(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    source: str
    target: str
    kind: Literal['event', 'device', 'timeout'] = 'event'
    event: str = Field(default='', max_length=100)
    device_id: str | None = None
    seconds: float = Field(default=60, gt=0, le=31536000)
    condition: Condition | None = None
    action: Action | None = None


class Machine(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    initial: str
    states: list[State] = Field(min_length=1, max_length=50)
    transitions: list[Transition] = Field(default_factory=list, max_length=200)


class SaveMachine(Machine):
    revision: int = Field(ge=1)


class PublishMachine(BaseModel):
    revision: int
    reset: bool = False


class Event(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    payload: dict[str, Any] = Field(default_factory=dict)


class Preview(Event):
    draft: Machine
    state: str
    device_id: str | None = None
    timeout: str | None = None


def sql(name):
    return statement('state_machines.' + name)


def row_for(db, ident):
    row = db.execute(sql('row'), (ident,)).fetchone()
    if row is None:
        raise HTTPException(404, 'State machine not found')
    return row


def public(row):
    return {**{key: row[key] for key in ('id', 'revision', 'published_revision', 'status', 'current_state', 'entered_at', 'generation')},
            'draft': json.loads(row['draft_json']), 'published': json.loads(row['published_json']) if row['published_json'] else None}


def calls(machine):
    for state in machine.states:
        yield from (call for call in (state.entry, state.exit) if call)
    yield from (edge.action for edge in machine.transitions if edge.action)


def referenced_workflow(db, ident, signature=None):
    for row in db.execute(sql('list')):
        for snapshot in (row['draft_json'], row['published_json']):
            if snapshot:
                for call in calls(Machine.model_validate_json(snapshot)):
                    if call.workflow_id == ident and (signature is None or set(call.inputs) - signature['inputs'].keys()):
                        return True
    return False


def machine_device_ids(db):
    snapshots = [snapshot for row in db.execute(sql('list')) for snapshot in (row['draft_json'], row['published_json']) if snapshot]
    snapshots.extend(row['draft_json'] for row in db.execute(sql('archived')))
    return {edge.device_id for snapshot in snapshots for edge in Machine.model_validate_json(snapshot).transitions if edge.kind == 'device'}


def history_payload(payload):
    value = recorded(payload)
    if len(dump(value).encode()) > 64_000:
        return {'notice': 'Event payload exceeds the history limit'}
    return value


def validate_binding(value):
    def binding(source, path):
        if source != 'event' or not path or path[0] not in {'name', 'payload', 'state', 'target', 'entered_at', 'elapsed_seconds', 'attempt_id'}:
            raise ValueError('State machine bindings use the event context')
    map_values(value, binding)


def validate_definition(machine):
    dump(machine.model_dump())
    ids = {state.id for state in machine.states}
    if len(ids) != len(machine.states) or len({state.name.strip().casefold() for state in machine.states}) != len(ids):
        raise ValueError('State names and IDs must be unique')
    if not machine.name.strip() or any(not state.name.strip() for state in machine.states):
        raise ValueError('Machine and state names are required')
    if machine.initial not in ids or len({edge.id for edge in machine.transitions}) != len(machine.transitions) or any(edge.id in ids for edge in machine.transitions):
        raise ValueError('Select an initial state and unique transition IDs')
    for edge in machine.transitions:
        if edge.source not in ids or edge.target not in ids:
            raise ValueError('Transition endpoints must refer to existing states')
        if edge.condition:
            for rule in edge.condition.rules:
                validate_binding(rule.left)
                validate_binding(rule.right)
    for call in calls(machine):
        validate_binding(call.inputs)


def resolve(value, context):
    def binding(source, path):
        if source != 'event':
            raise ValueError('State machine bindings use the event context')
        return lookup(context, path)
    return map_values(value, binding)


class StateMachines:
    def __init__(self, workflows, notify):
        self.workflows = workflows
        self.notify = notify
        self.locks = defaultdict(asyncio.Lock)
        self.pending = defaultdict(int)
        self.tasks = set()
        self.queued_timeouts = set()
        self.epochs = defaultdict(int)
        self.closing = False
        self.router = APIRouter(prefix='/api/state-machines', dependencies=[Depends(require_user)])
        for path, handler, method in (
            ('', self.list, 'GET'), ('', self.create, 'POST'), ('/preview', self.preview, 'POST'),
            ('/{ident}', self.save, 'PUT'), ('/{ident}', self.delete, 'DELETE'),
            ('/{ident}/publish', self.publish, 'POST'), ('/{ident}/pause', self.pause, 'POST'),
            ('/{ident}/resume', self.resume, 'POST'), ('/{ident}/reset', self.reset, 'POST'),
            ('/{ident}/events', self.event, 'POST'), ('/{ident}/history', self.history, 'GET'),
            ('/{ident}/revisions', self.revisions, 'GET'), ('/{ident}/revisions/{revision}/restore', self.restore, 'POST'),
        ):
            self.router.add_api_route(path, handler, methods=[method])

    def list(self):
        with closing(connect()) as db:
            return [public(row) for row in db.execute(sql('list'))]

    def validate(self, machine, db, *, live=False):
        validate_definition(machine)
        for edge in machine.transitions:
            if live and edge.kind != 'timeout' and not edge.event.strip():
                raise ValueError('Select an event for each transition')
            if live and edge.kind == 'device':
                self.workflows.capability(Step(id='trigger', kind='trigger', device_id=edge.device_id, capability=edge.event))
        if live:
            for call in calls(machine):
                row = db.execute(statement('workflows.row_select'), (call.workflow_id,)).fetchone()
                signature = subworkflow_signature(Draft.model_validate_json(row['published_json'])) if row and row['published_json'] else None
                if not signature or set(call.inputs) - signature['inputs'].keys():
                    raise ValueError('Select a published subworkflow and valid inputs')

    def checked(self, machine, db, *, live=False):
        try:
            self.validate(machine, db, live=live)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    def create(self, machine: Machine):
        ident = uuid4().hex
        with closing(connect()) as db, db:
            self.checked(machine, db)
            db.execute(sql('create'), (ident, dump(machine.model_dump())))
            return public(row_for(db, ident))

    async def save(self, ident: str, machine: SaveMachine):
        async with self.locks[ident]:
            with closing(connect()) as db, db:
                self.checked(machine, db)
                saved = db.execute(sql('save'), (dump(machine.model_dump(exclude={'revision'})), ident, machine.revision))
                if not saved.rowcount:
                    raise HTTPException(409, 'Reload the latest draft before saving')
                return public(row_for(db, ident))

    async def delete(self, ident: str):
        async with self.locks[ident]:
            with closing(connect()) as db, db:
                db.execute(sql('begin_write'))
                row_for(db, ident)
                candidates = machine_device_ids(db)
                for row in db.execute(statement('workflows.list_select')):
                    for snapshot in (row['draft_json'], row['published_json']):
                        if snapshot and any(step.capability == STATE_MACHINE_EVENT and step.inputs.get('machine_id') == ident
                                            for step in Draft.model_validate_json(snapshot).steps):
                            raise HTTPException(409, 'This state machine is used by a workflow')
                db.execute(sql('delete'), (ident,))
                candidates.difference_update(machine_device_ids(db))
        if candidates:
            await self.workflows.cleanup_devices(candidates)
        await self.notify(ident)
        return {'deleted': ident}

    async def publish(self, ident: str, request: PublishMachine):
        async with self.locks[ident]:
            with closing(connect()) as db, db:
                db.execute(sql('begin_write'))
                row = row_for(db, ident)
                if row['revision'] != request.revision:
                    raise HTTPException(409, 'Save the latest draft before publishing')
                machine = Machine.model_validate_json(row['draft_json'])
                self.checked(machine, db, live=True)
                if row['current_state'] and row['current_state'] not in {state.id for state in machine.states} and not request.reset:
                    raise HTTPException(409, 'Publishing removes the current state; reset is required')
                initialize = not row['current_state'] or request.reset
                if row['status'] == 'faulted' and not initialize:
                    raise HTTPException(409, 'Resolve the fault before publishing')
                status = 'running' if initialize else row['status']
                revision = row['published_revision']
                if row['published_json'] != row['draft_json'] or revision is None:
                    revision = max(row['revision'], (revision or 0) + 1)
                    db.execute(sql('revision'), (ident, revision, time.time(), row['draft_json']))
                db.execute(sql('expire_revisions'), (ident, ident))
                if row['published_json'] and not initialize:
                    self.refresh_consumed(db, row, machine)
                db.execute(sql('publish'), (row['draft_json'], revision, status, ident))
                if initialize:
                    self.epochs[ident] += 1
                    attempt = self.begin(db, row_for(db, ident), machine, None, machine.initial, 'initialize' if not row['current_state'] else 'reset', {}, [])
            if initialize:
                await self.perform(ident, machine, attempt, None, {}, uuid4().hex, ())
            await self.notify(ident)
            with closing(connect()) as db:
                return public(row_for(db, ident))

    async def pause(self, ident: str):
        return await self.change_status(ident, 'paused')

    async def resume(self, ident: str):
        return await self.change_status(ident, 'running')

    async def change_status(self, ident, status):
        async with self.locks[ident]:
            with closing(connect()) as db, db:
                row = row_for(db, ident)
                if not row['published_json']:
                    raise HTTPException(409, 'Publish the machine first')
                machine = Machine.model_validate_json(row['published_json'])
                if status == 'running' and not row['current_state'] and row['status'] == 'paused':
                    attempt = self.begin(db, row, machine, None, machine.initial, 'initialize', {}, [])
                else:
                    attempt = None
                    if row['current_state'] not in {state.id for state in machine.states}:
                        raise HTTPException(409, 'Initialize the published machine first')
                if status == 'paused' and row['status'] == 'faulted':
                    raise HTTPException(409, 'Resolve the fault before pausing')
                db.execute(sql('status'), (status, ident))
            if attempt:
                await self.perform(ident, machine, attempt, None, {}, uuid4().hex, ())
            await self.notify(ident)
            with closing(connect()) as db:
                return public(row_for(db, ident))

    async def reset(self, ident: str):
        async with self.locks[ident]:
            self.epochs[ident] += 1
            with closing(connect()) as db, db:
                row = row_for(db, ident)
                if not row['published_json']:
                    raise HTTPException(409, 'Publish the machine first')
                machine = Machine.model_validate_json(row['published_json'])
                attempt = self.begin(db, row, machine, None, machine.initial, 'reset', {}, [])
            await self.perform(ident, machine, attempt, None, {}, uuid4().hex, ())
            await self.notify(ident)
            with closing(connect()) as db:
                return public(row_for(db, ident))

    def history(self, ident: str):
        with closing(connect()) as db:
            row_for(db, ident)
            return [json.loads(row[0]) for row in db.execute(sql('history'), (ident,))]

    def revisions(self, ident: str):
        with closing(connect()) as db:
            row_for(db, ident)
            return [{'revision': row['revision'], 'published_at': row['published_at'], 'draft': json.loads(row['draft_json'])}
                    for row in db.execute(sql('revisions'), (ident,))]

    async def restore(self, ident: str, revision: int):
        async with self.locks[ident]:
            with closing(connect()) as db, db:
                db.execute(sql('begin_write'))
                row = row_for(db, ident)
                previous = next((item for item in db.execute(sql('revisions'), (ident,)) if item['revision'] == revision), None)
                if previous is None:
                    raise HTTPException(404, 'Revision not found')
                machine = Machine.model_validate_json(previous['draft_json'])
                self.checked(machine, db, live=True)
                if row['current_state'] not in {state.id for state in machine.states}:
                    raise HTTPException(409, 'Revision does not contain the current state')
                new_revision = max(row['revision'], row['published_revision'] or 0) + 1
                self.refresh_consumed(db, row, machine)
                db.execute(sql('publish'), (previous['draft_json'], new_revision, row['status'], ident))
                db.execute(sql('revision'), (ident, new_revision, time.time(), previous['draft_json']))
                db.execute(sql('expire_revisions'), (ident, ident))
                result = public(row_for(db, ident))
            await self.notify(ident)
            return result

    @staticmethod
    def refresh_consumed(db, row, machine):
        previous = Machine.model_validate_json(row['published_json'])
        old = {edge.id: edge for edge in previous.transitions}
        consumed = {edge.id for edge in machine.transitions if edge == old.get(edge.id)}
        db.execute(sql('consume'), (dump([ident for ident in json.loads(row['consumed_json']) if ident in consumed]), row['id']))

    @staticmethod
    def context(row, event, payload, target=None):
        entered = row['entered_at']
        return {'name': event, 'payload': payload, 'state': row['current_state'], 'target': target,
                'entered_at': entered, 'elapsed_seconds': max(0, time.time() - entered) if entered else 0}

    async def choose(self, machine, row, event, payload, device=None, timeout=None):
        results = []
        for edge in machine.transitions:
            if edge.source != row['current_state']:
                continue
            if timeout is not None:
                matches = edge.kind == 'timeout' and edge.id == timeout
            else:
                matches = edge.kind == ('device' if device else 'event') and edge.event == event and (not device or edge.device_id == device)
            if not matches:
                continue
            condition = edge.condition
            context = self.context(row, event, payload, edge.target)
            if condition is None:
                passed = True
            elif condition.mode == 'javascript':
                passed = await asyncio.to_thread(run_js_function, condition.javascript, context, 'condition')
            else:
                checks = (COMPARISONS[rule.comparison](resolve(rule.left, context), resolve(rule.right, context)) for rule in condition.rules)
                passed = (all if condition.mode == 'all' else any)(checks)
            results.append({'id': edge.id, 'passed': bool(passed)})
            if passed:
                return edge, results
        return None, results

    async def preview(self, request: Preview):
        try:
            dump(request.model_dump())
            validate_definition(request.draft)
            if request.state not in {state.id for state in request.draft.states}:
                raise ValueError("Select a preview state")
            edge, results = await self.choose(request.draft, {'current_state': request.state, 'entered_at': None},
                                                request.name, request.payload, request.device_id, request.timeout)
            return {'transition': edge.id if edge else None, 'target': edge.target if edge else request.state, 'conditions': results}
        except Exception as exc:
            raise HTTPException(422, str(exc)) from exc

    def begin(self, db, row, machine, edge, target, event, payload, consumed, *, device=None, chain=None):
        states = {state.id: state.name for state in machine.states}
        attempt = {'id': uuid4().hex, 'revision': row['published_revision'], 'transition': edge.id if edge else None,
                   'source': row['current_state'], 'target': target, 'source_name': states.get(row['current_state']),
                   'target_name': states.get(target), 'event': event, 'payload': history_payload(payload), 'started_at': time.time(),
                   'status': 'running', 'phases': [], 'entered_at': row['entered_at'], 'device_id': device, 'chain_id': chain}
        db.execute(sql('attempt'), (attempt['id'], row['id'], attempt['started_at'], 'running', dump(attempt)))
        db.execute(sql('consume'), (dump(consumed), row['id']))
        return attempt

    def update_attempt(self, db, attempt):
        db.execute(sql('update_attempt'), (attempt['status'], dump(attempt), attempt['id']))

    async def perform(self, ident, machine, attempt, edge, payload, chain, path):
        states = {state.id: state for state in machine.states}
        actions = [('entry', states[attempt['target']].entry)]
        if edge:
            actions = [('exit', states[edge.source].exit), ('transition', edge.action), *actions]
        context = self.context({'current_state': attempt['source'], 'entered_at': attempt['entered_at']}, attempt['event'], payload, attempt['target'])
        context['attempt_id'] = attempt['id']
        budget = [0]
        try:
            # Load all three published call definitions before starting any external action.
            snapshots = {call.workflow_id: self.workflows.machine_action_snapshot(call.workflow_id) for _, call in actions if call}
            for name, call in actions:
                if not call:
                    continue
                phase = {'name': name, 'workflow_id': call.workflow_id, 'status': 'running'}
                attempt['phases'].append(phase)
                with closing(connect()) as db, db:
                    self.update_attempt(db, attempt)
                run = await self.workflows.call_machine_action(snapshots[call.workflow_id], resolve(call.inputs, context), chain, (*path, ident), budget)
                phase.update(status=run['status'], run_id=run['id'], revision=run['revision'])
                if run['status'] != 'succeeded':
                    raise ValueError(f'{name} subworkflow failed')
                with closing(connect()) as db, db:
                    self.update_attempt(db, attempt)
            attempt['status'] = 'succeeded'
            with closing(connect()) as db, db:
                db.execute(sql('commit'), (attempt['target'], time.time(), ident))
                self.finish(db, ident, attempt)
        except Exception as exc:
            attempt.update(status='failed', error=scrub(str(exc))[:1000])
            with closing(connect()) as db, db:
                db.execute(sql('status'), ('faulted', ident))
                self.finish(db, ident, attempt)
            self.workflows.activity('state_machine', f"State machine '{machine.name}' failed", level='error', detail={'machine_id': ident})

    def finish(self, db, ident, attempt):
        attempt['finished_at'] = time.time()
        self.update_attempt(db, attempt)
        db.execute(sql('prune'), (ident, ident))

    def recover(self):
        self.closing = False
        with closing(connect()) as db, db:
            for row in db.execute(sql('unfinished')).fetchall():
                attempt = json.loads(row['history_json'])
                attempt.update(status='interrupted', error='Service stopped during transition')
                db.execute(sql('status'), ('faulted', row['machine_id']))
                self.finish(db, row['machine_id'], attempt)

    async def stop(self):
        self.closing = True
        if self.tasks:
            await asyncio.gather(*tuple(self.tasks), return_exceptions=True)

    def enqueue(self, ident, event, payload, chain, path, *, device=None, timeout=None, generation=None):
        if self.closing or ident in path or len(path) >= 16 or self.pending[ident] >= 64:
            return False
        self.pending[ident] += 1
        epoch = self.epochs[ident]
        timer = (ident, generation, timeout) if timeout else None
        if timer:
            self.queued_timeouts.add(timer)
        async def deliver():
            try:
                await self.deliver(ident, event, payload, chain, path, device, timeout, generation, epoch)
            except Exception:
                self.workflows.activity('state_machine', 'State machine event delivery failed', level='error', detail={'machine_id': ident})
            finally:
                self.pending[ident] -= 1
                self.queued_timeouts.discard(timer)
        task = asyncio.create_task(deliver())
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)
        return True

    def send_named(self, ident, name, payload, chain, path, *, draft=False):
        event = Event(name=name, payload=payload)
        dump(event.model_dump())
        with closing(connect()) as db:
            row = row_for(db, ident)
            if draft:
                return False
            if row["status"] != "running":
                raise ValueError("Start the machine before sending events")
        if not self.enqueue(ident, name, payload, chain or uuid4().hex, path):
            raise ValueError("State machine event queue is full or the chain has repeated")
        return True

    async def event(self, ident: str, event: Event):
        try:
            dump(event.model_dump())
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        with closing(connect()) as db:
            row = row_for(db, ident)
            if row['status'] != 'running':
                raise HTTPException(409, 'Start the machine before sending events')
        if not self.enqueue(ident, event.name, event.payload, uuid4().hex, ()):
            raise HTTPException(429, 'State machine event queue is full')
        return {'accepted': True}

    def device_event(self, device, event, payload, chain, path):
        with closing(connect()) as db:
            for row in db.execute(sql('running')):
                machine = Machine.model_validate_json(row['published_json'])
                if any(edge.kind == 'device' and edge.device_id == device and edge.event == event for edge in machine.transitions):
                    if not self.enqueue(row['id'], event, payload, chain, path, device=device):
                        self.workflows.activity('state_machine', 'State machine event dropped', level='warn', detail={'machine_id': row['id']})

    def sampled_devices(self):
        with closing(connect()) as db:
            return {edge.device_id for row in db.execute(sql('running'))
                    for edge in Machine.model_validate_json(row['published_json']).transitions
                    if edge.kind == 'device' and edge.event == SAMPLED_READING}

    def deadlines(self):
        with closing(connect()) as db:
            for row in db.execute(sql('running')):
                if not row['current_state']:
                    continue
                machine = Machine.model_validate_json(row['published_json'])
                consumed = set(json.loads(row['consumed_json']))
                due = [edge for edge in machine.transitions if edge.kind == 'timeout' and edge.source == row['current_state']
                       and edge.id not in consumed and (row['id'], row['generation'], edge.id) not in self.queued_timeouts
                       and row['entered_at'] + edge.seconds <= time.time()]
                for edge in sorted(due, key=lambda edge: edge.seconds):
                    self.enqueue(row['id'], 'timeout', {'seconds': edge.seconds}, uuid4().hex, (), timeout=edge.id, generation=row['generation'])

    async def deliver(self, ident, event, payload, chain, path, device, timeout, generation, epoch):
        async with self.locks[ident]:
            with closing(connect()) as db:
                row = row_for(db, ident)
            if epoch != self.epochs[ident] or row['status'] != 'running' or not row['current_state']:
                return
            machine = Machine.model_validate_json(row['published_json'])
            consumed = json.loads(row['consumed_json'])
            if timeout:
                timer = next((edge for edge in machine.transitions if edge.id == timeout and edge.kind == 'timeout' and edge.source == row['current_state']), None)
                if generation != row['generation'] or timeout in consumed or not timer or row['entered_at'] + timer.seconds > time.time():
                    return
                consumed.append(timeout)
            try:
                edge, _ = await self.choose(machine, row, event, payload, device, timeout)
            except Exception as exc:
                with closing(connect()) as db, db:
                    attempt = self.begin(db, row, machine, None, row['current_state'], event, payload, consumed, device=device, chain=chain)
                    attempt.update(status='failed', error=scrub(str(exc))[:1000])
                    db.execute(sql('status'), ('faulted', ident))
                    self.finish(db, ident, attempt)
                await self.notify(ident)
                return
            with closing(connect()) as db, db:
                if not edge:
                    if timeout:
                        db.execute(sql('consume'), (dump(consumed), ident))
                    return
                attempt = self.begin(db, row, machine, edge, edge.target, event, payload, consumed, device=device, chain=chain)
            await self.perform(ident, machine, attempt, edge, payload, chain, path)
            await self.notify(ident)
