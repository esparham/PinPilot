"""State machines keep their current state, deadlines and transition attempts across restarts."""
import asyncio
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from fastapi import BackgroundTasks

from backend.automation.models import Draft, Publish
from backend.automation.state_machines import Event, Machine, Preview, PublishMachine, StateMachines, sql
from backend.automation.workflows import Workflows
from backend.storage.db import connect, initialize_database


class StateMachineTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = patch.dict('os.environ', {'PINPILOT_DB_PATH': str(Path(directory.name) / 'state.db')})
        env.start()
        self.addCleanup(env.stop)
        initialize_database()
        self.workflows = Workflows(None, None, Mock())
        self.machines = StateMachines(self.workflows, AsyncMock())

    def row(self, ident):
        return next(item for item in self.machines.list() if item['id'] == ident)

    async def drain(self):
        await asyncio.gather(*tuple(self.machines.tasks))

    async def test_event_priority_timeout_and_persistence(self):
        machine = Machine.model_validate({
            'name': 'Controller', 'initial': 'idle',
            'states': [{'id': 'idle', 'name': 'Idle'}, {'id': 'active', 'name': 'Active'}],
            'transitions': [
                {'id': 'guard', 'source': 'idle', 'target': 'idle', 'event': 'go', 'condition': {
                    'rules': [{'left': {'$ref': {'step': 'event', 'path': ['payload', 'value']}}, 'right': False}]}},
                {'id': 'go', 'source': 'idle', 'target': 'active', 'event': 'go'},
                {'id': 'after', 'source': 'active', 'target': 'idle', 'kind': 'timeout', 'seconds': 1},
            ],
        })
        ident = self.machines.create(machine)['id']
        await self.machines.publish(ident, PublishMachine(revision=1))
        preview = await self.machines.preview(Preview(name='go', payload={'value': True}, draft=machine, state='idle'))
        self.assertEqual(preview['transition'], 'go')
        self.assertEqual(self.row(ident)['current_state'], 'idle')
        await self.machines.event(ident, Event(name='go', payload={'value': True}))
        await self.drain()
        self.assertEqual(self.row(ident)['current_state'], 'active')
        await self.machines.pause(ident)
        with connect() as db:
            db.execute("UPDATE state_machines SET entered_at = ? WHERE id = ?", (time.time() - 10, ident))
        self.machines = StateMachines(self.workflows, AsyncMock())
        self.machines.recover()
        self.machines.deadlines()
        self.assertEqual(self.row(ident)['current_state'], 'active')
        await self.machines.resume(ident)
        self.machines.deadlines()
        await self.drain()
        self.assertEqual(self.row(ident)['current_state'], 'idle')
        self.assertEqual([attempt['event'] for attempt in self.machines.history(ident)], ['timeout', 'go', 'initialize'])
        self.machines.deadlines()
        self.assertFalse(self.machines.tasks)

    async def test_subworkflow_actions_and_interrupted_attempt(self):
        child = Draft.model_validate({'name': 'Action', 'steps': [
            {'id': 'start', 'kind': 'trigger', 'capability': '__subworkflow', 'inputs': {'value': 1}},
            {'id': 'output', 'kind': 'return', 'after': 'start', 'inputs': {}},
        ]})
        workflow = self.workflows.create(child)['id']
        self.workflows.publish(workflow, Publish(revision=1), BackgroundTasks())
        action = {'workflow_id': workflow, 'inputs': {'value': 7}}
        machine = Machine.model_validate({'name': 'Machine', 'initial': 'a', 'states': [
            {'id': 'a', 'name': 'A', 'exit': action}, {'id': 'b', 'name': 'B', 'entry': action}],
            'transitions': [{'id': 'go', 'source': 'a', 'target': 'b', 'event': 'go', 'action': action}]})
        ident = self.machines.create(machine)['id']
        await self.machines.publish(ident, PublishMachine(revision=1))
        await self.machines.event(ident, Event(name='go'))
        await self.drain()
        attempt = self.machines.history(ident)[0]
        self.assertEqual(attempt['status'], 'succeeded')
        self.assertEqual([phase['name'] for phase in attempt['phases']], ['exit', 'transition', 'entry'])
        self.assertEqual(len({phase['run_id'] for phase in attempt['phases']}), 3)
        self.assertEqual(len(self.workflows.runs(workflow, 30)), 3)
        with connect() as db:
            row = db.execute(sql('row'), (ident,)).fetchone()
            self.machines.begin(db, row, machine, None, 'a', 'reset', {}, [])
        self.machines.recover()
        self.assertEqual(self.row(ident)['status'], 'faulted')
        self.assertEqual(self.row(ident)['current_state'], 'b')
        self.assertEqual(self.machines.history(ident)[0]['status'], 'interrupted')
        self.assertEqual(len(self.workflows.runs(workflow, 30)), 3)

    async def test_project_transfer_remaps_workflows_and_machine_events(self):
        from backend.storage.projects import ImportRequest, export_project, import_project
        machine = Machine.model_validate({'name': 'Target', 'initial': 'a', 'states': [{'id': 'a', 'name': 'A'}]})
        ident = self.machines.create(machine)['id']
        await self.machines.publish(ident, PublishMachine(revision=1))
        draft = Draft.model_validate({'name': 'Forward', 'steps': [
            {'id': 'start', 'kind': 'trigger', 'capability': 'manual'},
            {'id': 'send', 'kind': 'action', 'after': 'start', 'capability': '__state_machine_event',
             'inputs': {'machine_id': ident, 'event': 'go'}},
        ]})
        workflow = self.workflows.create(draft)['id']
        self.workflows.publish(workflow, Publish(revision=1), BackgroundTasks())
        project = export_project()
        manager = Mock()
        manager.list_devices.return_value = []
        result = import_project(ImportRequest(project=project), manager, self.workflows, None)
        self.assertEqual(result['state_machines'], 1)
        imported = next(item for item in self.machines.list() if item['id'] != ident)
        self.assertEqual(imported['status'], 'paused')
        self.assertIsNone(imported['current_state'])
        forward = next(item for item in self.workflows.list() if item['id'] != workflow)
        self.assertEqual(forward['draft']['steps'][1]['inputs']['machine_id'], imported['id'])
        await self.machines.resume(imported['id'])
        self.assertEqual(self.row(imported['id'])['current_state'], 'a')
