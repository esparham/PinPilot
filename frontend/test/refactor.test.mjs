import assert from 'node:assert/strict'
import { readFileSync, existsSync } from 'node:fs'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { fileURLToPath } from 'node:url'
import { test } from 'node:test'
import { compileScript, parse } from '@vue/compiler-sfc'
import * as Vue from 'vue'
import { createI18n } from 'vue-i18n'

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
const nuxtStates = new Map()
let requests
let socket
let route
const testLocale = Vue.ref('en')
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
  testLocale.value = 'en'
  state = undefined
  nuxtStates.clear()
  requests = []
  route = Vue.reactive({ path: '/automations', query: { workflow: 'workflow' }, hash: '' })
}
class Document { activeElement = null }
Object.assign(globalThis, Vue, {
  Document,
  useI18n: () => ({ t: key => key, te: () => false, locale: testLocale }),
  useState: (key, initial) => {
    if (!nuxtStates.has(key)) nuxtStates.set(key, Vue.ref(initial()))
    const value = nuxtStates.get(key)
    if (key === 'pinpilot-state') state = value
    return value
  },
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
    if (url === '/api/state-machines' || url === '/api/forms') return []
    return {}
  },
})
for (const name of ['usePinpilot', 'usePluginSearch', 'usePluginPagination', 'useWorkflowGraph', 'useWorkflowOutputs', 'useWorkflowHistory', 'useWorkflowForms', 'useAutomationDesktop']) {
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

test('plugin status and UI text render package translations in both languages', async () => {
  const { statusText, outputStateLabel } = await import('../app/utils/pinpilot/status.ts')
  const { translatePluginText } = await import('../app/utils/pinpilot/pluginText.ts')
  const texts = {
    axes: { en: 'X {0} · Y {1} · Z {2}', de: 'X {0} · Y {1} · Z {2}' },
    waiting: { en: 'Waiting for a tag', de: 'Warte auf einen Tag' },
    count: { en: '{count} line logged | {count} lines logged', de: '{count} Zeile | {count} Zeilen' },
    enabled: { en: 'Motion detected', de: 'Bewegung erkannt' },
  }
  for (const locale of ['en', 'de']) {
    const messages = JSON.parse(readFileSync(new URL(`../i18n/locales/${locale}.json`, import.meta.url)))
    const { t } = createI18n({ legacy: false, locale, messages: { [locale]: messages } }).global
    const reading = (status, ports, extra = {}) => statusText(t, {
      definition: { status }, ports, ...extra,
    }, null, locale)
    assert.equal(reading({ outputs: ['x', 'y', 'z'], message: texts.axes }, { x: 1, y: 2, z: 3 }), 'X 1 · Y 2 · Z 3')
    assert.equal(reading({ output: 'uid', waiting: texts.waiting }, {}), texts.waiting[locale])
    assert.equal(reading({ output: 'uid', error: texts.waiting }, {}, { error: 'Device error' }), 'Device error')
    assert.equal(reading({ output: 'uid', error: texts.waiting }, {}, { available: false, sensor_error: 'GPIO busy' }), 'GPIO busy')
    for (const count of [1, 3]) {
      assert.equal(reading({ output: 'lines', format: 'count', message: texts.count }, { lines: count }),
        locale === 'en' ? `${count} ${count === 1 ? 'line logged' : 'lines logged'}` : `${count} ${count === 1 ? 'Zeile' : 'Zeilen'}`)
    }
    assert.equal(outputStateLabel(t, { output: 'motion', labels: { true: texts.enabled } }, 'motion', true, locale), texts.enabled[locale])
    assert.equal(translatePluginText(t, 'on', locale), messages.on)
    assert.equal(translatePluginText(t, { en: 'Hello {0}', de: 'Hallo {0}' }, locale, ['Pi']), locale === 'en' ? 'Hello Pi' : 'Hallo Pi')
    assert.equal(translatePluginText(t, { en: 'English', de: 'Deutsch' }, 'de-DE'), 'Deutsch')
    assert.equal(translatePluginText(t, { en: 'English' }, 'fr'), 'English')
    assert.equal(reading({ outputs: ['line_1', 'line_2'], message: '{0}\n{1}' }, { line_1: 'Hello', line_2: 'Pi' }), 'Hello\nPi')
  }
})

function mount(setup) {
  const root = new Element()
  const app = renderer.createApp({ setup })
  app.mount(root)
  return { app, root }
}

test('plugin catalog category updates the URL and preserves unrelated query fields', async () => {
  reset()
  const { usePluginCatalog } = await import('../app/composables/usePluginCatalog.ts')
  route.path = '/plugins'
  route.query = { category: 'data_sources', origin: 'third-party', other: 'keep' }
  route.hash = '#test'
  const useRouter = globalThis.useRouter
  globalThis.useRouter = () => ({ replace: async location => Object.assign(route, location) })
  try {
    const { activeCategory, origin } = usePluginCatalog()
    assert.equal(activeCategory.value, 'data_sources')
    assert.equal(origin.value, 'all')
    origin.value = 'installed'
    assert.equal(route.query.category, 'data_sources')
    activeCategory.value = 'hardware'
    assert.deepEqual(route.query, { category: 'hardware', origin: undefined, other: 'keep' })
    assert.equal(route.hash, '#test')
    route.query = { category: 'unknown' }
    assert.equal(activeCategory.value, 'all')
  } finally { globalThis.useRouter = useRouter }
})

test('plugin details show declarations regardless of configured instances', async () => {
  reset()
  const { default: Details } = await import('../app/components/application/PluginDetailsDialog.vue')
  const { renderToString } = await import('vue/server-renderer')
  const store = usePinpilot()
  await store.load()
  const definition = { kind: 'sensor', name: 'Sensor', outputs: [{ name: 'value', label: 'Value', type: 'number' }] }
  const plugin = { name: 'Test plugin', builtin: true, devices: [definition] }
  const mapped = { ...fixtures.devices[0], name: 'Mapped sensor', definition, configured_outputs: [
    ...definition.outputs, { name: 'temperature', label: 'Temperature', type: 'number' },
  ] }
  async function render(devices, components = plugin.devices) {
    store.devices = devices
    const app = Vue.createSSRApp({ render: () => Vue.h(Details, { plugin: { ...plugin, devices: components }, busy: false }) })
    const messages = JSON.parse(readFileSync(new URL(`../i18n/locales/${testLocale.value}.json`, import.meta.url)))
    app.config.globalProperties.$t = key => messages[key] || key
    app.config.globalProperties.navigateTabs = () => {}
    for (const name of ['AppDrawer', 'AppText', 'AppButton', 'AppLink']) {
      app.component(name, { render() { return Vue.h('div', this.$slots.default?.()) } })
    }
    app.component('AppCheckbox', { render: () => null })
    app.component('PluginDetailsSection', { props: ['section', 'outputs'], render() {
      return this.section.id === 'outputs' ? Vue.h('div', this.outputs.map(output => output.label).join(', ')) : null
    } })
    app.component('AppSelect', { props: ['options'], render() {
      return Vue.h('select', this.options.map(option => Vue.h('option', option.label)))
    } })
    return renderToString(app)
  }
  for (const locale of ['en', 'de']) {
    testLocale.value = locale
    const html = await render([mapped])
    assert.equal(html, await render([]))
    assert.doesNotMatch(html, /<select|Mapped sensor|Temperature/)
    assert.match(html, />Value</)
    const multiple = await render([mapped], [definition, { ...definition, kind: 'relay', name: 'Relay' }])
    assert.match(multiple, /<option>Relay<\/option>/)
    assert.doesNotMatch(multiple, /Mapped sensor|Temperature/)
  }
})

test('plugin metadata changes language without translating identifiers, defaults, or live payloads', async () => {
  const { localizePluginMetadata } = await import('../app/utils/pinpilot/pluginText.ts')
  assert.deepEqual(localizePluginMetadata({ label: 'channel', name: 'channel', default: 'channel' }, 'fr', {
    en: { channel: 'Channel' }, fr: { channel: 'Canal' },
  }), { label: 'Canal', name: 'channel', default: 'channel' })
  reset()
  const store = usePinpilot()
  await store.load()
  const text = { en: 'Channel', de: 'Kanal' }
  const definition = { kind: 'sensor', name: 'Sensor', options_schema: [{ name: 'label', label: text,
    default: { label: 'keep', en: 'user data' }, options: [{ value: { label: 'keep' }, label: text }] }],
    actions: [{ name: 'read', label: text, parameters: [{ name: 'port', label: text }] }],
    translations: { en: { channel: 'Channel' }, de: { channel: 'Kanal' } } }
  state.value.devices[0].definition = definition
  state.value.devices[0].ports = { label: text }
  state.value.board.devices = [definition]
  assert.equal(store.devices[0].definition.options_schema[0].label, 'Channel')
  testLocale.value = 'de-DE'
  const field = store.devices[0].definition.options_schema[0]
  assert.equal(field.label, 'Kanal')
  assert.equal(field.name, 'label')
  assert.deepEqual(field.default, { label: 'keep', en: 'user data' })
  assert.deepEqual(field.options[0].value, { label: 'keep' })
  assert.equal(store.board.devices[0].actions[0].parameters[0].label, 'Kanal')
  assert.deepEqual(store.devices[0].ports.label, text)
  assert.deepEqual(state.value.devices[0].definition.options_schema[0].label, text)
  testLocale.value = 'fr'
  assert.equal(store.devices[0].definition.options_schema[0].label, 'Channel')
})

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
  assert.deepEqual(Object.keys(socket.handlers).sort(), ['activity', 'connect', 'device_event', 'device_removed', 'device_snapshot', 'device_state', 'disconnect', 'state_machine', 'workflow_step_progress', 'workflow_webhook_received'].sort())
  const { onDeviceEvent } = await import('../app/services/pinpilotLive.ts')
  const events = []
  const unsubscribe = onDeviceEvent(message => events.push(message))
  const event = { device: { id: 'sensor' }, event: 'email_received', payload: { uid: '2' } }
  socket.handlers.device_event(event)
  unsubscribe()
  socket.handlers.device_event(event)
  assert.deepEqual(events, [event])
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
    editor.selectCanvasStep('show')
    assert.equal(editor.selectedId.value, 'show')
    assert.equal(editor.stage.value, 'configure')
    assert.equal(editor.inspecting.value, true)
    editor.selectLogStep('trigger')
    assert.equal(editor.selectedId.value, 'show')
    assert.equal(editor.loggedStep.value.id, 'trigger')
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

test('a saved form draft can be attached before publishing the form', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    editor.draft.value.steps[0].capability = null
    const form = {
      id: 'form-draft',
      draft: { title: 'Request', description: '', access: 'link', fields: [
        { key: 'room', kind: 'text', label: 'Room', help: '', required: false, options: [] },
      ] },
      published: null,
    }
    const forms = nuxtStates.get('workflow-forms')
    forms.value = [form]
    editor.openStep('trigger')
    editor.selectTriggerDevice('__form_submission')
    assert.equal(editor.triggerChoiceReady.value, false)
    editor.triggerSettings.value.form_id = form.id
    assert.equal(editor.triggerChoiceReady.value, true)
    editor.applyTrigger()
    assert.equal(editor.triggerReady.value, true)
    assert.equal(editor.draft.value.steps[0].inputs.form_id, form.id)
    assert.equal(editor.formPublicationRequired.value, true)
    assert.equal(editor.draftTestBlocked.value, true)
    forms.value = [{ ...form, published: form.draft }]
    assert.equal(editor.formPublicationRequired.value, false)
  } finally { app.unmount() }
})

test('Wait for action switches sources while preserving its graph connections and timeout', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    editor.chooseAdd('trigger')
    editor.openPickerCategory('logic')
    const options = editor.visiblePickerSections.value.flatMap((section) =>
      section.groups.flatMap((group) => group.options))
    assert.ok(options.some((option) => option.kind === 'wait_event'))
    assert.ok(!options.some((option) => option.kind === 'wait_form'))

    editor.insertStep({ kind: 'wait_event' })
    const wait = editor.selected.value
    const next = editor.draft.value.steps.find((step) => step.id === 'show')
    next.after = wait.id
    next.route = 'received'
    const binding = { $ref: { step: wait.id, path: ['payload'] } }
    next.inputs.value = binding
    const timeout = { ...next, id: 'timeout', route: 'timeout' }
    editor.draft.value.steps.push(timeout)

    wait.device_id = 'sensor'
    wait.capability = 'reading'
    wait.inputs.seconds = 90
    editor.eventTestRoutes.value[wait.id] = 'received'
    editor.eventSampleText.value[wait.id] = '{"value":1}'
    editor.draft.value.pins[wait.id] = { payload: { value: 1 } }
    editor.setWaitSource('wait_form')
    assert.equal(wait.kind, 'wait_form')
    assert.equal(wait.after, 'trigger')
    assert.equal(wait.device_id, null)
    assert.equal(wait.capability, null)
    assert.deepEqual(wait.inputs, { seconds: 90 })
    assert.equal(next.after, wait.id)
    assert.equal(next.route, 'received')
    assert.equal(timeout.after, wait.id)
    assert.equal(timeout.route, 'timeout')
    assert.deepEqual(next.inputs.value, binding)
    assert.equal(editor.eventSampleText.value[wait.id], undefined)
    assert.equal(editor.eventTestRoutes.value[wait.id], undefined)
    assert.equal(editor.draft.value.pins[wait.id], undefined)

    editor.updateWaitForm('form-id')
    assert.equal(wait.inputs.form_id, 'form-id')
    editor.setWaitSource('wait_event')
    assert.equal(wait.kind, 'wait_event')
    assert.deepEqual(wait.inputs, { seconds: 90 })
    wait.inputs.seconds = null
    editor.setWaitSource('wait_form')
    assert.deepEqual(wait.inputs, { seconds: null })
  } finally { app.unmount() }
})

test('threshold picker supports configuring an analog interface before choosing its port', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  const { useHardwareEditor } = await import('../app/composables/useHardwareEditor.ts')
  const definition = { kind: 'pico_interface', name: 'Raspberry Pi Pico', direction: 'bus', pins: 0,
    hardware_interface: { pins: [], endpoints: [{ id: 'GP26', pin: 'GP26', capabilities: ['analog_read'] }] },
    options_schema: [{ name: 'monitor_analog', type: 'array', default: [] }] }
  const pico = { id: 'pico', name: 'Pico', kind: definition.kind, pin: null, pins: [], mock: true,
    definition, options: { monitor_analog: [] }, configured_outputs: [] }
  let editor, hardware
  const { app } = mount(() => {
    editor = useWorkflowEditor()
    hardware = useHardwareEditor({ followRoute: false })
    return () => null
  })
  const fetch = globalThis.$fetch
  try {
    await settle()
    state.value.board.devices = [definition]
    state.value.devices = [pico]
    editor.openStep('trigger')
    editor.selectTriggerDevice('__threshold')
    assert.deepEqual(editor.thresholdDevices.value.map(device => device.id), ['pico'])
    editor.thresholdDevice.value = 'pico'
    assert.equal(editor.thresholdInterface.value.id, 'pico')
    assert.deepEqual(editor.thresholdPorts.value, [])
    assert.equal(editor.selectedThresholdPort.value, undefined)
    assert.equal(editor.triggerChoiceReady.value, false)
    assert.equal(editor.triggerSettings.value.value, '')
    assert.equal(editor.triggerSettings.value.reset, '')
    assert.equal(editor.triggerSettings.value.seconds, 0)

    const port = { name: 'GP26', label: 'GP26', type: 'number', min: 0, max: 1 }
    const configured = { ...pico, options: { monitor_analog: ['GP26'] }, configured_outputs: [port] }
    globalThis.$fetch = async (url, options) => {
      if (url === '/api/devices/pico') {
        assert.deepEqual(options.body.options.monitor_analog, ['GP26'])
        return configured
      }
      if (url === '/api/devices') return [configured]
      if (url === '/api/board') return { ...fixtures.board, devices: [definition] }
      return fetch(url, options)
    }
    hardware.openEdit(editor.thresholdInterface.value)
    assert.equal(hardware.deviceModalOpen.value, true)
    hardware.pluginOptions.value.monitor_analog = ['GP26']
    await hardware.submitDevice({ submitter: null })
    assert.equal(hardware.saveError.value, '')
    assert.equal(hardware.deviceModalOpen.value, false)
    assert.equal(editor.thresholdDevice.value, 'pico')
    assert.deepEqual(editor.thresholdPorts.value, [port])
    editor.triggerSettings.value.port = 'GP26'
    assert.deepEqual(editor.selectedThresholdPort.value, port)
    assert.equal(editor.triggerChoiceReady.value, false)
    Object.assign(editor.triggerSettings.value, { value: 0.6, reset: 0.5 })
    assert.equal(editor.triggerChoiceReady.value, true)
  } finally {
    globalThis.$fetch = fetch
    app.unmount()
  }
})

test('threshold picker renders analog setup before it renders threshold fields', async () => {
  const { useWorkflowEditor, useWorkflowEditorContext } = await import('../app/composables/useWorkflowEditor.ts')
  const { useHardwareEditor } = await import('../app/composables/useHardwareEditor.ts')
  const Picker = (await import('../app/components/application/WorkflowStepPicker.vue')).default
  const AppModal = (await import('../app/components/application/AppModal.vue')).default
  const { renderToString } = await import('vue/server-renderer')
  const definition = { kind: 'pico_interface', name: 'Raspberry Pi Pico', direction: 'bus', pins: 0,
    hardware_interface: { pins: [], endpoints: [{ id: 'GP26', pin: 'GP26', capabilities: ['analog_read'] }] },
    actions: [{ name: 'check_connection', always_sample: true, sample_interval_ms: 500 }] }
  Object.assign(globalThis, { useWorkflowEditorContext, useHardwareEditor })
  try {
    async function render(configured, locale) {
      reset()
      testLocale.value = locale
      const app = Vue.createSSRApp({
        setup() {
          const editor = useWorkflowEditor()
          state.value.board = { ...fixtures.board, devices: [definition] }
          state.value.devices = [{ id: 'pico', name: 'Pico', kind: definition.kind, pin: null, mock: true,
            configured_outputs: configured ? [{ name: 'GP26', type: 'number', min: 0, max: 1 }] : [] }]
          editor.current.value = fixtures.workflows[0]
          editor.draft.value = structuredClone(fixtures.workflows[0].draft)
          editor.openStep('trigger')
          editor.selectTriggerDevice('__threshold')
          editor.thresholdDevice.value = 'pico'
          if (configured) editor.triggerSettings.value.port = 'GP26'
          return () => Vue.h(Picker)
        },
      })
      const messages = JSON.parse(readFileSync(new URL(`../i18n/locales/${locale}.json`, import.meta.url)))
      app.config.globalProperties.$t = (key, values = {}) => (messages[key] || key).replace(/\{(\w+)\}/g, (_, name) => values[name])
      app.config.globalProperties.$n = value => new Intl.NumberFormat(locale).format(value)
      app.config.warnHandler = message => { throw new Error(message) }
      for (const [component, tag] of [['AppText', 'span'], ['AppButton', 'button']]) {
        app.component(component, { render() { return Vue.h(tag, this.$slots.default?.()) } })
      }
      app.component('AppInput', { props: ['modelValue', 'value'], render() {
        return Vue.h('input', { value: this.value ?? this.modelValue })
      } })
      for (const component of ['HardwareDeviceDialog', 'WorkflowTriggerGroup', 'WorkflowStepPickerGroup', 'AutomationResizeButton', 'WorkflowTriggerSample', 'WorkflowFormPicker', 'WorkflowFormLink', 'AppCheckbox', 'AppTextarea', 'NuxtLink']) {
        app.component(component, { render: () => null })
      }
      app.component('AppSelect', { props: ['options', 'label'], render() {
        return Vue.h('select', { 'aria-label': this.label }, this.options.map(option => Vue.h('option', option.label)))
      } })
      app.component('AppModal', AppModal)
      const context = {}
      await renderToString(app, context)
      return context.teleports['#teleports']
    }
    const pending = await render(false, 'en')
    assert.match(pending, /<option>Pico<\/option>/)
    assert.match(pending, /Configure analog inputs/)
    assert.doesNotMatch(pending, /aria-label="Numeric port"|Reset threshold/)
    const ready = await render(true, 'de')
    assert.match(ready, /<option>GP26<\/option>/)
    assert.match(ready, /Messbereich 0–1/)
    assert.match(ready, /fortlaufend alle 0,5 Sekunden/)
    assert.doesNotMatch(ready, /value="(?:30|28|120)"/)
  } finally {
    delete globalThis.useWorkflowEditorContext
    delete globalThis.useHardwareEditor
  }
})

test('subworkflow editor exposes callable inputs, return fields, and output bindings', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    editor.workflows.value.push({ id: 'reusable', published_revision: 3, enabled: true,
      draft: { name: 'Reusable', steps: [], pins: {} },
      subworkflow: { name: 'Reusable', inputs: { message: 'default' }, outputs: ['reply'] },
    })
    editor.draft.value.steps.splice(1)
    editor.openStep('trigger')
    editor.selectTriggerDevice('__subworkflow')
    editor.subworkflowDefaultsText.value = '{"text":"hello"}'
    editor.applyTrigger()
    assert.equal(editor.triggerReady.value, true)
    assert.deepEqual(editor.trigger.value.inputs, { text: 'hello' })
    editor.chooseAdd('trigger')
    editor.openPickerCategory('subworkflows')
    editor.insertStep(editor.pickerCategory.value.groups[0].options[0])
    assert.equal(editor.selected.value.kind, 'call')
    assert.deepEqual(editor.inputFields.value.map(field => [field.name, field.default]), [['message', 'default']])
    const binding = editor.bindingChoices.value.find(choice => choice.binding.$ref.path.join('.') === 'payload.text').binding
    editor.setInput('message', binding)
    const call = editor.selected.value
    editor.chooseAdd(call.id)
    editor.openPickerCategory('logic')
    editor.insertStep(editor.pickerCategory.value.groups[0].options.find(option => option.id === 'return'))
    editor.fieldName.value = 'response'
    editor.addField()
    const output = editor.bindingChoices.value.find(choice => choice.binding.$ref.step === call.id && choice.binding.$ref.path.join('.') === 'result.reply').binding
    editor.setInput('response', output)
    assert.deepEqual(editor.selected.value.inputs, { response: output })
    editor.removeField('response')
    assert.deepEqual(editor.selected.value.inputs, {})
    assert.equal(editor.invalidBindings.value.size, 0)
  } finally { app.unmount() }
})

test('workflow inputs can bind the trigger and preceding action independently', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  const { workflowOutputDragType } = await import('../app/utils/workflow.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    state.value.devices.push({ id: 'messages', kind: 'fixture_message_source', name: 'Message source', direction: 'source', pin: null,
      definition: { kind: 'fixture_message_source', outputs: [], events: [{ name: 'message_received', label: 'Message received',
        payload: [{ name: 'channel_id', type: 'text' }] }], actions: [{ name: 'send_message', label: 'Send message', parameters: [
          { name: 'channel_id', type: 'text' }, { name: 'text', type: 'text', required: true },
        ] }] } })
    state.value.devices.push({ id: 'cpu', kind: 'cpu_temperature', name: 'CPU temperature', direction: 'source', pin: null,
      definition: { kind: 'cpu_temperature', outputs: [], actions: [{ name: 'read', label: 'Read temperature',
        result: [{ name: 'temperature_c', type: 'number' }] }] } })
    const start = editor.draft.value.steps[0]
    Object.assign(start, { device_id: 'messages', capability: 'message_received' })
    editor.draft.value.steps.splice(1, 1,
      { id: 'cpu', kind: 'action', after: 'trigger', route: 'next', device_id: 'cpu', capability: 'read', inputs: {} },
      { id: 'send', kind: 'action', after: 'cpu', route: 'next', device_id: 'messages', capability: 'send_message', inputs: {} },
      { id: 'sibling', kind: 'fields', after: 'trigger', route: 'next', inputs: { value: 'unavailable' } },
      { id: 'show', kind: 'show', after: 'send', route: 'next', inputs: {} },
    )
    editor.openStep('send')
    assert.deepEqual(editor.inputSources.value.map(({ step }) => step.id), ['cpu', 'trigger'])
    assert.equal(editor.canEditTriggerSample.value, true)
    const channel = { $ref: { step: 'trigger', path: ['payload', 'channel_id'] } }
    const temp = { $ref: { step: 'cpu', path: ['result', 'temperature_c'] } }
    assert.equal(editor.inputSourceLabel(editor.inputSources.value[1].step), 'Message source · Message received')
    assert.equal(editor.bindingChoices.value.find(choice => choice.value === JSON.stringify(['trigger', 'payload', 'channel_id']))?.label,
      'Message source · Message received · payload.channel_id')
    assert.equal(editor.bindingChoices.value.find(choice => choice.value === JSON.stringify(['cpu', 'result', 'temperature_c']))?.label,
      'CPU temperature · Read temperature · result.temperature_c')
    editor.pickOutput(channel)
    assert.deepEqual(editor.picked.value, channel)
    editor.setInput('channel_id', channel)
    editor.setInput('text', temp)
    assert.deepEqual(editor.invalidFields.value, [])
    assert(!editor.bindingChoices.value.some(choice => ['sibling', 'send', 'show'].includes(choice.binding.$ref.step)))
    editor.openStep('show')
    editor.dropShownOutput({ preventDefault() {}, dataTransfer: { types: [workflowOutputDragType],
      getData: () => JSON.stringify(channel) } })
    assert.deepEqual(editor.selected.value.inputs.value, channel)
    editor.pickOutput({ $ref: { step: 'sibling', path: ['result', 'value'] } })
    assert.deepEqual(editor.selected.value.inputs.value, channel)
  } finally { app.unmount() }
})

test('loop bindings use the current scope and block invalid saved selections before running', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  const ref = (step, ...path) => ({ $ref: { step, path: ['result', ...path] } })
  const fetch = globalThis.$fetch
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    editor.draft.value.steps.splice(1, 1,
      { id: 'loop', kind: 'foreach', after: 'trigger', route: 'next', inputs: { items: [{ id: 1 }, { id: 2 }] } },
      { id: 'show', kind: 'show', after: 'loop', route: 'each', inputs: { value: ref('loop', 'iterations') } },
      { id: 'later', kind: 'fields', after: 'show', route: 'next', inputs: { ok: true } },
      { id: 'done', kind: 'show', after: 'loop', route: 'next', inputs: { value: ref('loop', 'iterations') } },
    )
    editor.openStep('show')
    assert.deepEqual(editor.invalidFields.value, ['value'])
    assert.equal(editor.canTestStep.value, false)
    assert.equal(editor.stepInputErrors.value.value, 'chooseAFieldFromPreviousStep')
    assert.equal(editor.bindingLabel(ref('loop', 'iterations')), undefined)
    assert.deepEqual(editor.inputSources.value[0].output, { result: { item: { id: 1 }, index: 0 } })
    const count = requests.length
    await editor.runSelectedStep()
    assert.equal(requests.length, count)
    editor.openStep('loop')
    assert.equal(editor.canTestStep.value, false)
    editor.openStep('trigger')
    assert.equal(editor.canTestStep.value, true)

    // Recorded history must never replace the current item's fields in the picker.
    globalThis.$fetch = async (url, options) => url.endsWith('/runs')
      ? [{ id: 'live', status: 'succeeded', steps: { loop: { status: 'succeeded', output: {
        result: { count: 2, iterations: [{ index: 0, steps: {} }, { index: 1, steps: {} }] },
      } } } }]
      : fetch(url, options)
    editor.current.value.published_revision = 1
    const store = usePinpilot()
    store.activity.unshift({ id: 'completed', kind: 'workflow', detail: { workflow_id: 'workflow', run_id: 'live' } })
    await settle()
    assert.equal(editor.showingLiveRun.value, true)
    editor.openStep('later')
    assert.equal(editor.canTestStep.value, false)
    editor.openStep('show')
    assert.deepEqual(editor.bindingChoices.value.map(choice => choice.binding.$ref.path),
      [[], ['result'], ['result', 'item'], ['result', 'index'], ['result', 'item', 'id']])
    assert.deepEqual(editor.inputSources.value[0].output, { result: { item: { id: 2 }, index: 1 } })
    assert.equal(editor.pluginInputSample(ref('loop', 'item', 'id')), 2)
    for (const field of ['item', 'index']) {
      editor.setInput('value', ref('loop', field))
      assert.equal(editor.canTestStep.value, true)
    }
    editor.setInput('value', { nested: [ref('loop', 'count')] })
    assert.deepEqual(editor.invalidFields.value, ['value'])

    // Wait passes the loop output through and must preserve the same restrictions.
    editor.draft.value.steps.push({ id: 'wait', kind: 'wait', after: 'loop', route: 'each', inputs: { seconds: 0 } })
    editor.selected.value.after = 'wait'
    editor.selected.value.route = 'next'
    editor.setInput('value', ref('wait', 'iterations'))
    assert.equal(editor.canTestStep.value, false)
    editor.setInput('value', ref('wait', 'item'))
    assert.equal(editor.canTestStep.value, true)
    assert.deepEqual(editor.inputSources.value[0].output, { result: { item: { id: 2 }, index: 1 } })

    editor.openStep('done')
    assert.equal(editor.canTestStep.value, true)
    editor.setInput('value', ref('loop', 'item'))
    assert.equal(editor.canTestStep.value, false)
    editor.setInput('value', ref('loop', 'iterations', 0, 'steps'))
    assert.equal(editor.canTestStep.value, true)
    editor.setInput('value', ref('loop'))
    assert.equal(editor.canTestStep.value, true)
  } finally { globalThis.$fetch = fetch; app.unmount() }
})

test('a draft loop run populates the input tree and nested item choices from its HTTP response', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  const fetch = globalThis.$fetch
  const ref = (step, ...path) => ({ $ref: { step, path: ['result', ...path] } })
  const items = [{ id: 1, title: 'First' }, { id: 2, title: 'Last' }]
  const iteration = { result: { item: items[1], index: 1 } }
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    editor.draft.value.steps.splice(1, 1,
      { id: 'http', kind: 'fields', after: 'trigger', route: 'next', inputs: { response_body: items } },
      { id: 'loop', kind: 'foreach', after: 'http', route: 'next', inputs: { items: ref('http', 'response_body') } },
      { id: 'show', kind: 'show', after: 'loop', route: 'each', inputs: { value: { $ref: { step: 'loop', path: [] } } } },
    )
    globalThis.$fetch = async (url, options) => url === '/api/workflows/test'
      ? { status: 'succeeded', steps: {
        trigger: { status: 'succeeded', output: { payload: {} } },
        http: { status: 'succeeded', output: { result: { response_body: items } } },
        loop: { status: 'succeeded', output: { result: { count: 2, iterations: [{ index: 0 }, { index: 1 }] } } },
        show: { status: 'succeeded', output: { result: iteration } },
      } }
      : fetch(url, options)
    editor.openStep('show')
    await editor.runSelectedStep()
    assert.deepEqual(editor.inputSources.value[0].output, iteration)
    assert.deepEqual(editor.inspectionResult.value, iteration)
    assert.equal(editor.pluginInputSample(ref('loop', 'item', 'title')), 'Last')
    const title = editor.bindingChoices.value.find(choice => choice.binding.$ref.path.join('.') === 'result.item.title')
    assert(title)
    editor.setInput('value', title.binding)
    assert.equal(editor.canTestStep.value, true)
    assert.equal(editor.inspectionResult.value, 'Last')
    assert(!editor.bindingChoices.value.some(choice => choice.binding.$ref.path.includes('iterations')))
  } finally { globalThis.$fetch = fetch; app.unmount() }
})

test('an edited pinned sensor output updates downstream bindings and draft execution until unpinned', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  const fetch = globalThis.$fetch
  const binding = { $ref: { step: 'read', path: ['result', 'temperature_c'] } }
  const original = { result: { temperature_c: 28 }, state: { ports: { temperature_c: 28 } } }
  const override = { result: { temperature_c: 35 }, state: { ports: { temperature_c: 35 } } }
  let editor
  let request
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    state.value.devices.push({ id: 'cpu', kind: 'cpu_temperature', name: 'CPU temperature', direction: 'source', pin: null,
      definition: { kind: 'cpu_temperature', outputs: [{ name: 'temperature_c', type: 'number' }],
        actions: [{ name: 'read', label: 'Read temperature', result: [{ name: 'temperature_c', type: 'number' }] }] } })
    editor.draft.value.steps.splice(1, 1,
      { id: 'read', kind: 'action', after: 'trigger', route: 'next', device_id: 'cpu', capability: 'read', inputs: {} },
      { id: 'show', kind: 'show', after: 'read', route: 'next', inputs: { value: binding } },
    )
    globalThis.$fetch = async (url, options) => {
      if (url !== '/api/workflows/test') return fetch(url, options)
      request = options.body
      const pin = request.draft.pins.read
      const output = pin ?? original
      return { status: 'succeeded', steps: {
        trigger: { status: 'succeeded', output: { payload: {} } },
        read: { status: pin ? 'pinned' : 'succeeded', output },
        show: { status: 'succeeded', output: { result: output.result.temperature_c } },
      } }
    }
    editor.openStep('show')
    await editor.runSelectedStep()
    assert.equal(editor.inspectionResult.value, 28)
    editor.pinOutput('read', override, true)
    assert.deepEqual(editor.draft.value.pins.read, override)
    assert.equal(editor.results.value.show, undefined)
    assert.equal(editor.pluginInputSample(binding), 35)
    assert.equal(editor.inputSources.value.find(source => source.step.id === 'read').output.result.temperature_c, 35)
    await editor.runSelectedStep()
    assert.deepEqual(request.draft.pins.read, override)
    assert.equal(editor.results.value.read.status, 'pinned')
    assert.equal(editor.inspectionResult.value, 35)
    editor.unpinOutput('read')
    assert.equal(editor.draft.value.pins.read, undefined)
    assert.equal(editor.results.value.show, undefined)
    await editor.runSelectedStep()
    assert.equal(editor.inspectionResult.value, 28)

    editor.pinOutput('trigger', { payload: { temperature_c: 35 } }, true)
    editor.sampleText.value = 'invalid old sample'
    await editor.runSelectedStep()
    assert.deepEqual(request.draft.pins.trigger, { payload: { temperature_c: 35 } })
    assert.equal(request.sample, undefined)
  } finally { globalThis.$fetch = fetch; app.unmount() }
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

test('edit output is visible before a configured device has produced a reading', async () => {
  reset()
  const { useWorkflowEditor, useWorkflowEditorContext } = await import('../app/composables/useWorkflowEditor.ts')
  const { default: OutputPin } = await import('../app/components/application/WorkflowOutputPin.vue')
  const { renderToString } = await import('vue/server-renderer')
  globalThis.useWorkflowEditorContext = useWorkflowEditorContext
  try {
    const app = Vue.createSSRApp({
      setup() {
        const editor = useWorkflowEditor()
        editor.draft.value = structuredClone(fixtures.workflows[0].draft)
        editor.draft.value.steps.splice(1, 1, {
          id: 'read', kind: 'action', after: 'trigger', device_id: 'sensor',
          capability: 'read', route: 'next', inputs: {},
        })
        return () => Vue.h(OutputPin, { stepId: 'read' })
      },
    })
    app.config.globalProperties.$t = key => key
    app.config.warnHandler = message => { throw new Error(message) }
    app.component('AppModalTransition', { render: () => null })
    app.component('AppModal', { render: () => null })
    app.component('JsCodeEditor', { render: () => null })
    app.component('AppText', { template: '<span><slot /></span>' })
    app.component('AppButton', { template: '<button><slot /></button>' })
    const html = (await renderToString(app)).replace(/<!--.*?-->/g, '')
    assert.match(html, /<button[^>]*>\s*editOutput\s*<\/button>/)
    assert.doesNotMatch(html, /<button[^>]*disabled[^>]*>\s*editOutput/)
    assert.doesNotMatch(html, />\s*pinOutput\s*</)
  } finally { delete globalThis.useWorkflowEditorContext }
})

test('workflow configuration renders settings for the selected step', async () => {
  reset()
  const { useWorkflowEditor, useWorkflowEditorContext } = await import('../app/composables/useWorkflowEditor.ts')
  const Configuration = (await import('../app/components/application/WorkflowStepConfiguration.vue')).default
  const Settings = (await import('../app/components/application/WorkflowStepSettings.vue')).default
  const { renderToString } = await import('vue/server-renderer')
  globalThis.useWorkflowEditorContext = useWorkflowEditorContext
  try {
    const app = Vue.createSSRApp({
      setup() {
        const editor = useWorkflowEditor()
        editor.draft.value = structuredClone(fixtures.workflows[0].draft)
        editor.draft.value.steps[1].name = 'Selected step'
        editor.selectedId.value = 'show'
        return () => Vue.h(Configuration)
      },
    })
    app.config.globalProperties.$t = key => key
    app.config.warnHandler = message => { throw new Error(message) }
    app.component('WorkflowStepSettings', Settings)
    app.component('AppText', { template: '<span><slot /></span>' })
    app.component('AppInput', { template: '<input />' })
    app.component('AppSelect', { template: '<select />' })
    app.component('AppButton', { template: '<button><slot /></button>' })
    for (const name of ['SourceBuilder', 'WorkflowFormPicker', 'WorkflowFormLink', 'WorkflowValue', 'WorkflowComparisonRow', 'WorkflowInputRow', 'JsCodeEditor', 'AppCheckbox', 'i18n-t']) {
      app.component(name, { render: () => null })
    }
    const html = await renderToString(app)
    assert.match(html, /stepSettings/)
    assert.match(html, /<input[^>]*value="Selected step"/)
  } finally {
    delete globalThis.useWorkflowEditorContext
  }
})

test('workflow wires leave distinct branch ports and highlight the completed route', async () => {
  const Canvas = (await import('../app/components/application/WorkflowCanvas.vue')).default
  const { renderToString } = await import('vue/server-renderer')
  for (const route of ['true', 'false']) {
    const steps = [
      { id: 'trigger', kind: 'trigger', after: null, route: 'next' },
      { id: 'condition', kind: 'if', after: 'trigger', route: 'next' },
      { id: 'yes', kind: 'action', after: 'condition', route: 'true' },
      { id: 'no', kind: 'action', after: 'condition', route: 'false' },
    ]
    const results = Object.fromEntries(steps.map(step => [step.id, {
      status: step.kind !== 'action' || step.route === route ? 'succeeded' : 'skipped',
    }]))
    const stepProgress = new Map(steps.filter(step => results[step.id].status === 'succeeded').map(step => [step.id, 'finished']))
    const app = Vue.createSSRApp(Canvas, { name: 'Branching', steps, results, selected: '', pins: {}, triggerReady: true, canReconnect: () => false,
      invalidBindings: new Map(), stepProgress,
      label: step => step.id, icon: () => '' })
    app.config.globalProperties.$t = key => key
    app.component('AppButton', { template: '<button><slot /></button>' })
    const html = await renderToString(app)
    const paths = [...html.matchAll(/<path[^>]+class="([^"]+)"[^>]+d="([^"]+)"/g)]
    assert.equal(paths.length, 3)
    assert(!paths[0][1].includes('workflow-edge-complete'))
    assert(paths.slice(1).every(path => path[1].includes('workflow-edge-complete')))
    const branches = [...html.matchAll(/<path[^>]+class="([^"]*)"[^>]+data-route="(true|false)"[^>]+d="M ([^C]+) C/g)]
    assert.equal(branches.length, 2)
    assert.notEqual(branches[0][3], branches[1][3])
    assert.equal(branches.at(-1)[2], route)
    assert.match(html, /class="port-label"[^>]*>whenFalse</)
    // Retaining the run results must not retain highlights after progress expires.
    stepProgress.clear()
    const cleared = await renderToString(app)
    assert(!cleared.includes('workflow-edge-complete'))
  }
})


test('reconnecting a workflow input respects cycles, routes and merge scopes', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    const steps = [
      { id: 'start', kind: 'trigger', after: null },
      { id: 'loop', kind: 'foreach', after: 'start' },
      { id: 'item', kind: 'fields', after: 'loop', route: 'each' },
      { id: 'one', kind: 'fields', after: 'start' },
      { id: 'two', kind: 'fields', after: 'start' },
      { id: 'join', kind: 'merge', after: 'one', merge_from: ['two'] },
    ].map(step => ({ route: 'next', ...step }))
    editor.draft.value = { steps, pins: { one: {}, join: {}, start: {} } }
    assert.equal(editor.canReconnect('join', 'next', 'two'), false)
    assert.equal(editor.canReconnect('item', 'next', 'two'), false)
    assert.equal(editor.canReconnect('loop', 'false', 'one'), false)
    assert.equal(editor.canReconnect('two', 'next', 'join'), false)
    assert.equal(editor.canReconnect('two', 'next', 'start'), false)
    assert.equal(editor.canReconnect('loop', 'next', 'one'), true)
    editor.reconnect('loop', 'next', 'one')
    assert.equal(editor.draft.value.steps.find(step => step.id === 'one').after, 'loop')
    assert.deepEqual(editor.draft.value.pins, { start: {} })
  } finally { app.unmount() }
})

test('a dropped output adds a routed step at the drop point only after picking a step', async () => {
  reset()
  const { useWorkflowEditor } = await import('../app/composables/useWorkflowEditor.ts')
  let editor
  const { app } = mount(() => { editor = useWorkflowEditor(); return () => null })
  try {
    await settle()
    const steps = editor.draft.value.steps
    steps[1].kind = 'if'
    const position = { x: -180, y: 210 }
    editor.chooseAddOnBranch('show', 'false', position)
    editor.review()
    assert.equal(steps.length, 2)
    assert.ok(steps.every(step => !step.position))
    editor.chooseAddOnBranch('show', 'false', position)
    editor.insertStep({ kind: 'wait' })
    assert.deepEqual(steps.at(-1).position, position)
    assert.equal(steps.at(-1).route, 'false')
    assert.equal(steps.at(-1).after, 'show')
    assert.ok(steps.every(step => step.position))
  } finally { app.unmount() }
})

test('failed mutations remain visible even without a local error handler', async () => {
  reset()
  const store = usePinpilot()
  const fetch = globalThis.$fetch
  try {
    globalThis.$fetch = async () => { throw { data: { detail: 'GPIO busy' } } }
    await assert.rejects(() => store.deleteDevice('sensor'))
    assert.equal(store.actionError, 'GPIO busy')
    // A routine refresh must not erase the action failure before it is read.
    globalThis.$fetch = fetch
    await store.load()
    assert.equal(store.actionError, 'GPIO busy')
  } finally { globalThis.$fetch = fetch }
})

test('troubleshooting renders the original error and setup guidance in English and German', async () => {
  const { renderToString } = await import('@vue/server-renderer')
  const Notice = (await import('../app/components/application/ErrorNotice.vue')).default
  for (const locale of ['en', 'de']) {
    const messages = JSON.parse(readFileSync(new URL(`../i18n/locales/${locale}.json`, import.meta.url)))
    const i18n = createI18n({ legacy: false, locale, messages: { [locale]: messages } })
    const app = Vue.createSSRApp({ render: () => Vue.h(Notice, { message: "No such file or directory: /dev/i2c-1" }) })
    app.use(i18n)
    app.component('NuxtLink', { props: ['to'], render() { return Vue.h('a', { href: this.to }, this.$slots.default?.()) } })
    const html = await renderToString(app)
    assert.match(html, /role="alert"/)
    assert.match(html, /<details/)
    assert.match(html, /No such file or directory: \/dev\/i2c-1/)
    assert.match(html, /sudo raspi-config/)
    assert.ok(html.includes(messages.errorHelp.title))
    assert.match(html, /href="\/diagnostics"/)
  }
})

test('state machine canvas shows workflow-style controls, current state, and selectable transitions', async () => {
  const Canvas = (await import('../app/components/application/StateMachineCanvas.vue')).default
  const { renderToString } = await import('vue/server-renderer')
  const draft = {
    name: 'Door', initial: 'closed',
    states: [{ id: 'closed', name: 'Closed', position: { x: 60, y: 60 } },
      { id: 'open', name: 'Open', position: { x: 300, y: 60 } }],
    transitions: [{ id: 'opening', source: 'closed', target: 'open', kind: 'event', event: 'pressed' },
      { id: 'closing', source: 'open', target: 'closed', kind: 'event', event: 'released' }],
  }
  const app = Vue.createSSRApp(Canvas, { draft, current: 'open', selected: 'opening' })
  app.config.globalProperties.$t = key => key
  app.component('AppButton', { template: '<button><slot /></button>' })
  const html = await renderToString(app)
  assert.match(html, /designer-tools/)
  assert.match(html, /expandWorkflowDesigner/)
  assert.match(html, /workflowPanHint/)
  assert.match(html, /100%/)
  assert.match(html, /data-current="true"/)
  assert.match(html, /smInitial/)
  assert.match(html, /pressed/)
  assert.match(html, /released/)
  assert.match(html, /edge-selected/)
  assert.match(html, /class="output-port"[^>]*aria-label="smAddTransition"/)
  const marker = html.match(/<marker id="([^"]+)"/)?.[1]
  assert.ok(marker)
  assert.deepEqual([...html.matchAll(/marker-end="url\(#([^"]+)\)"/g)].map(match => match[1]), [marker, marker])
})

test('workflow Results lists captured loop items and renders false and null in both locales', async () => {
  const RunResults = (await import('../app/components/application/WorkflowRunResults.vue')).default
  const ResultValue = (await import('../app/components/application/ResultValue.vue')).default
  const { renderToString } = await import('vue/server-renderer')
  const steps = {
    hidden: { name: 'Ordinary step', status: 'succeeded', output: { result: 'ordinary' } },
    skipped: { name: 'Skipped viewer', status: 'skipped', kind: 'show' },
    loop: {
      name: 'Readings', kind: 'foreach', status: 'succeeded', output: { result: { iterations: [
        { index: 0, steps: { show: { name: 'Reading', status: 'succeeded', kind: 'show', output: { result: false } } } },
        { index: 1, steps: { show: { name: 'Reading', status: 'succeeded', kind: 'show', output: { result: null } } } },
      ] } },
    },
  }
  const useI18n = globalThis.useI18n
  try {
    for (const [locale, heading, item] of [['en', 'Results', 'Loop item'], ['de', 'Ergebnisse', 'Schleifenelement']]) {
      const messages = JSON.parse(readFileSync(new URL(`../i18n/locales/${locale}.json`, import.meta.url)))
      const i18n = createI18n({ legacy: false, locale, messages: { [locale]: messages } })
      globalThis.useI18n = () => i18n.global
      const app = Vue.createSSRApp({ render: () => Vue.h(RunResults, { steps }) })
      app.use(i18n)
      app.component('ResultValue', ResultValue)
      app.component('AppSelect', {
        props: ['options'],
        render() { return Vue.h('select', this.options.map(option => Vue.h('option', option.label))) },
      })
      const html = await renderToString(app)
      assert.match(html, new RegExp(`<h3[^>]*>${heading}</h3>`))
      for (const index of [1, 2]) assert.ok(html.includes(`<option>Readings · ${item} ${index} · Reading</option>`))
      assert.match(html, /<pre[^>]*>false<\/pre>/)
      assert.doesNotMatch(html, /Ordinary step|Skipped viewer/)

      const onlyNull = { show: steps.loop.output.result.iterations[1].steps.show }
      const nullApp = Vue.createSSRApp({ render: () => Vue.h(RunResults, { steps: onlyNull }) })
      nullApp.use(i18n)
      nullApp.component('ResultValue', ResultValue)
      assert.match(await renderToString(nullApp), /<pre[^>]*>null<\/pre>/)
    }
  } finally {
    globalThis.useI18n = useI18n
  }
})
