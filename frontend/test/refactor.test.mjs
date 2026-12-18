import assert from 'node:assert/strict'
import { readFileSync, existsSync } from 'node:fs'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { fileURLToPath } from 'node:url'
import { test } from 'node:test'
import { compileScript, parse } from '@vue/compiler-sfc'
import * as Vue from 'vue'

// Run the actual Nuxt modules and Vue components without a browser or new test dependencies.
const appRoot = new URL('../app/', import.meta.url)
registerHooks({
  resolve(specifier, context, next) {
    if (specifier === 'socket.io-client') return { url: 'data:text/javascript,export const io = (...args) => globalThis.createTestSocket(...args)', shortCircuit: true }
    let url = specifier.startsWith('~/') ? new URL(specifier.slice(2), appRoot) : undefined
    if (!url && specifier.startsWith('.') && context.parentURL?.startsWith(appRoot.href)) url = new URL(specifier, context.parentURL)
    if (url && !existsSync(url) && existsSync(new URL(url.href + '.ts'))) url = new URL(url.href + '.ts')
    return next(url?.href ?? specifier, context)
  },
  load(url, context, next) {
    if (!url.endsWith('.vue')) return next(url, context)
    const { descriptor } = parse(readFileSync(fileURLToPath(url), 'utf8'))
    const { content } = compileScript(descriptor, { id: url, inlineTemplate: true })
    return { format: 'module', source: stripTypeScriptTypes(content), shortCircuit: true }
  },
})

let state
let requests
let socket
let route
const fixtures = {
  devices: [{ id: 'sensor', name: 'Sensor', kind: 'sensor', direction: 'source', pin: null, value: 1, mock: true, state_at: 20 }],
  workflows: [{ id: 'workflow', revision: 1, published_revision: null, enabled: false, manual_trigger: true,
    draft: { name: 'Example', pins: {}, steps: [
      { id: 'trigger', name: '', kind: 'trigger', after: null, route: 'next', device_id: null, capability: 'manual', inputs: {}, comparison: 'eq' },
      { id: 'show', name: '', kind: 'show', after: 'trigger', route: 'next', device_id: null, capability: null, inputs: {}, comparison: 'eq' },
    ] } }],
  board: { model: 'mock', name: 'Mock board', gpio_mode: 'mock', devices: [], pins: [], models: [] },
}
function reset() {
  state = undefined
  requests = []
  route = Vue.reactive({ path: '/automations', query: { workflow: 'workflow' }, hash: '' })
}
class Document { activeElement = null }
Object.assign(globalThis, Vue, {
  Document,
  useI18n: () => ({ t: key => key, te: () => false, locale: Vue.ref('en') }),
  useState: (_key, initial) => state ??= Vue.ref(initial()),
  useRoute: () => route,
  useRouter: () => ({ push: async () => {}, replace: async () => {} }),
  useAppConfirm: () => ({ ask: async () => true }),
  navigateTo: async () => {}, onBeforeRouteUpdate: () => {}, onBeforeRouteLeave: () => {},
  window: { location: { origin: 'http://localhost' } }, document: new Document(),
  createTestSocket: (_url, options) => {
    socket = { options, handlers: {}, on(name, callback) { this.handlers[name] = callback; return this }, disconnect() { this.handlers.disconnect?.() } }
    return socket
  },
  $fetch: async (url, options) => {
    requests.push({ url, options })
    if (url === '/api/auth/session') return { authenticated: true, setup_required: false, user: { id: 'admin', username: 'admin' } }
    if (url === '/api/board') return structuredClone(fixtures.board)
    if (url === '/api/devices') return structuredClone(fixtures.devices)
    if (url === '/api/plugins') return { plugins: [], errors: [], retired_timers: [] }
    if (url === '/api/activity?limit=120' || url === '/api/sensors/recordings' || url.endsWith('/runs')) return []
    if (url === '/api/workflows') return structuredClone(fixtures.workflows)
    return {}
  },
})
for (const name of ['usePinpilot', 'usePluginSearch', 'useWorkflowGraph', 'useWorkflowOutputs', 'useWorkflowHistory']) {
  globalThis[name] = (await import(new URL(`composables/${name}.ts`, appRoot)))[name]
}

class Element {
  constructor(tag = 'div') { this.tagName = tag.toUpperCase(); this.children = []; this.events = {}; this.value = ''; this.style = {}; Vue.markRaw(this) }
  addEventListener(name, callback) { (this.events[name] ??= []).push(callback) }
  dispatch(name) { for (const callback of this.events[name] ?? []) callback({ target: this, type: name }) }
  getRootNode() { return document }
  focus() { document.activeElement = this }
  select() { this.selected = true }
  checkValidity() { return this.valid !== false }
  reportValidity() { this.reported = true; return this.checkValidity() }
}
const renderer = Vue.createRenderer({
  createElement: tag => new Element(tag), createText: text => ({ text }), createComment: () => ({}),
  setText(node, text) { node.text = text }, setElementText(node, text) { node.text = text },
  insert(node, parent) { parent.children.push(node); node.parent = parent }, remove(node) { node.parent.children = node.parent.children.filter(item => item !== node) },
  parentNode: node => node.parent, nextSibling: node => node.parent?.children[node.parent.children.indexOf(node) + 1] ?? null,
  patchProp(node, key, _old, value) {
    if (/^on[A-Z]/.test(key) && !key.startsWith('onUpdate:')) node.addEventListener(key.slice(2).toLowerCase(), value)
    else node[key] = value
  },
})
const settle = async () => { for (let i = 0; i < 12; i++) await Vue.nextTick() }
function mount(setup) {
  const root = new Element()
  const app = renderer.createApp({ setup })
  app.mount(root)
  return { app, root }
}

test('UI wrappers preserve controlled values, modifiers, native events, focus, and checked state', async () => {
  const Input = (await import('../app/components/ui/AppInput.vue')).default
  const Checkbox = (await import('../app/components/ui/AppCheckbox.vue')).default
  const value = Vue.ref('initial')
  const inputRef = Vue.ref()
  let inputEvents = 0
  const input = mount(() => () => Vue.h(Input, { ref: inputRef, value: value.value, variant: 'plain', onInput: () => inputEvents++ }))
  const element = input.root.children.find(child => child.tagName === 'INPUT')
  assert.equal(element.value, 'initial')
  element.value = 'edited'
  element.dispatch('input')
  value.value = 'replacement'
  await settle()
  assert.equal(element.value, 'replacement')
  assert.equal(inputEvents, 1)
  inputRef.value.focus()
  inputRef.value.select()
  assert.equal(document.activeElement, element)
  assert.equal(element.selected, true)
  input.app.unmount()

  const model = Vue.ref('')
  const bound = mount(() => () => Vue.h(Input, { modelValue: model.value, modelModifiers: { trim: true }, 'onUpdate:modelValue': next => { model.value = next } }))
  const boundInput = bound.root.children.find(child => child.tagName === 'INPUT')
  boundInput.value = '  topic  '
  boundInput.dispatch('input')
  assert.equal(model.value, 'topic')
  bound.app.unmount()

  const checked = Vue.ref(true)
  const checkbox = mount(() => () => Vue.h(Checkbox, { checked: checked.value }))
  assert.equal(checkbox.root.children[0].checked, true)
  checked.value = false
  await settle()
  assert.equal(checkbox.root.children[0].checked, false)
  checkbox.app.unmount()

  const Form = (await import('../app/components/ui/AppForm.vue')).default
  const formRef = Vue.ref()
  const form = mount(() => () => Vue.h(Form, { ref: formRef }))
  form.root.children[0].valid = false
  assert.equal(formRef.value.checkValidity(), false)
  assert.equal(formRef.value.reportValidity(), false)
  assert.equal(form.root.children[0].reported, true)
  form.app.unmount()
})

test('store keeps serializable state, live event names, and newer readings during reloads and actions', async () => {
  reset()
  const store = usePinpilot()
  await store.load()
  store.connectLive()
  store.connectLive()
  assert.equal(socket.options.path, '/socket.io')
  assert.equal(socket.options.withCredentials, true)
  assert.deepEqual(Object.keys(socket.handlers).sort(), ['activity', 'connect', 'device_removed', 'device_snapshot', 'device_state', 'disconnect', 'workflow_step_progress', 'workflow_webhook_received'].sort())
  socket.handlers.device_state({ device: { ...fixtures.devices[0], value: 3, state_at: 30 } })
  await store.load()
  assert.equal(store.devices[0].value, 3)
  socket.handlers.device_snapshot({ devices: [{ ...fixtures.devices[0], value: 2, state_at: 25 }] })
  assert.equal(store.devices[0].value, 3)
  const fetch = globalThis.$fetch
  globalThis.$fetch = async (url, options) => url.endsWith('/actions') ? { ...fixtures.devices[0], value: 2, state_at: 25 } : fetch(url, options)
  try { await store.executeAction(store.devices[0], 'read') } finally { globalThis.$fetch = fetch }
  assert.equal(store.devices[0].value, 3)
  assert.equal(Object.values(state.value).some(value => typeof value === 'function'), false)
  store.recordings = [{ device_id: 'sensor', port: 'value' }]
  socket.handlers.device_removed({ id: 'sensor' })
  assert.deepEqual(store.recordings, [])
  await store.logout()
  assert.equal(store.authenticated, false)
  assert.equal(store.connected, false)
})

test('extracted editor modules initialize together and retain workflow selection and validation', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    assert.equal(editor.current.value.id, 'workflow')
    assert.equal(editor.draft.value.steps.length, 2)
    assert.equal(editor.triggerReady.value, true)
    assert.equal(editor.invalidBindings.value.size, 0)
    editor.openStep('show')
    assert.equal(editor.selectedId.value, 'show')
    assert.equal(editor.stage.value, 'configure')
    assert.equal(editor.inspecting.value, true)
    editor.draft.value.steps[1].inputs.value = { $ref: { step: 'missing', path: [] } }
    await settle()
    assert.equal(editor.invalidBindings.value.has('show'), true)
  } finally { app.unmount() }

  reset()
  const { useHardwareEditor } = await import('../app/composables/useHardwareEditor.ts')
  const hardware = mount(() => { editor = useHardwareEditor(); return () => null })
  try {
    editor.openCreate()
    assert.equal(editor.deviceModalOpen.value, true)
    assert.equal(editor.canSave.value, false)
    editor.closeDeviceModal()
    assert.equal(editor.deviceModalOpen.value, false)
  } finally { hardware.app.unmount() }
})


test('source builder retains native form validation before saving', async () => {
  reset()
  const { useSourceBuilder } = await import('../app/composables/useSourceBuilder.ts')
  let builder
  let saved = false
  const view = mount(() => {
    builder = useSourceBuilder({ kind: 'source', kindName: 'Example source', kindDescription: '',
      definition: { kind: 'source', name: 'Source', description: '', direction: 'source', interface: 'virtual', pins: 0, outputs: [], options_schema: [] } },
    { close() {}, saved() { saved = true }, settingsPending() {}, input() {}, run() {} })
    return () => null
  })
  try {
    await settle()
    assert.equal(builder.canSave.value, true)
    builder.configurationForm.value = { checkValidity: () => false, reportValidity: () => false }
    const count = requests.length
    assert.equal(await builder.save(), false)
    assert.equal(requests.length, count)
    assert.equal(saved, false)
    assert.equal(builder.busy.value, false)
  } finally { view.app.unmount() }
})
