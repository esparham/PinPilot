import assert from 'node:assert/strict'
import { test } from 'node:test'

test('automation tab URLs keep deep links compatible and switch editor identities', async () => {
  const { automationQuery, automationTabFor } = await import('../app/utils/automationLocation.ts')
  const legacyWorkflow = { workflow: 'flow-1', tab: 'machines', extra: 'preserved' }
  assert.equal(automationTabFor(legacyWorkflow), 'workflows')
  assert.equal(automationTabFor({ machine: 'machine-1' }), 'machines')
  assert.deepEqual(automationQuery(legacyWorkflow, 'machines'), { tab: 'machines', extra: 'preserved' })
  const machine = automationQuery(legacyWorkflow, 'machines', 'machine-1')
  assert.deepEqual(machine, { tab: 'machines', extra: 'preserved', machine: 'machine-1' })
  assert.equal(automationTabFor(machine), 'machines')
  assert.deepEqual(automationQuery(machine, 'workflows', 'flow-2'), { tab: 'workflows', extra: 'preserved', workflow: 'flow-2' })
  assert.equal(automationTabFor({}), 'workflows')
})

test('router history restores the selected automation tab and selected machine', async () => {
  const { createMemoryHistory, createRouter } = await import('vue-router')
  const { automationQuery, automationTabFor } = await import('../app/utils/automationLocation.ts')
  const router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/automations', component: {} }] })
  await router.push('/automations?tab=workflows&workflow=flow-1')
  await router.push({ path: '/automations', query: automationQuery(router.currentRoute.value.query, 'machines') })
  await router.push({ path: '/automations', query: automationQuery(router.currentRoute.value.query, 'machines', 'machine-1') })
  assert.equal(automationTabFor(router.currentRoute.value.query), 'machines')
  assert.equal(router.currentRoute.value.query.machine, 'machine-1')
  const travel = (direction) => new Promise(resolve => {
    const remove = router.afterEach(() => { remove(); resolve() })
    router[direction]()
  })
  await travel('back')
  assert.equal(automationTabFor(router.currentRoute.value.query), 'machines')
  assert.equal(router.currentRoute.value.query.machine, undefined)
  await travel('back')
  assert.equal(automationTabFor(router.currentRoute.value.query), 'workflows')
  assert.equal(router.currentRoute.value.query.workflow, 'flow-1')
  await travel('forward')
  assert.equal(automationTabFor(router.currentRoute.value.query), 'machines')
})
