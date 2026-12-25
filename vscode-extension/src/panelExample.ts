type Mode = 'live' | 'source'
type PluginType = 'source' | 'hardware' | 'interface'

// Setup stays native, driven by plugin.json (as in Email Client and SQLite).
// These editable panels demonstrate the runnable message/GPIO Python examples.
export function panelExample(mode: Mode, type: PluginType, name: string) {
  const source = type === 'source'
  const workspace = mode === 'source'
  const translations: Record<string, string> = {
    heading: `${name} · ${workspace ? 'Message board' : 'Live'}`,
    description: source
      ? 'Read messages from this source and review the last ten reads in this session.'
      : type === 'hardware' ? 'Monitor the output and switch it on or off.' : 'Connect a digital output to endpoint Q0 using digital_write.',
    waiting: 'Waiting for device state', unavailable: 'Device unavailable', connected: 'Connected',
    updatedAt: 'Updated at {0}', working: 'Working…', requestFailed: 'Request failed',
    ...(source ? {
      latestMessage: 'Latest message', noMessage: 'No message read yet', reading: 'Reading…',
      readMessage: 'Read message', recentReads: 'Recent reads',
      noReads: 'No reads yet. Select Read message to fetch the configured value.',
    } : type === 'hardware' ? {
      outputStatus: 'Output status', output: 'Output', waitingForState: 'Waiting for state',
      on: 'On', off: 'Off', turnOn: 'Turn on', turnOff: 'Turn off',
    } : { outputStatus: 'Output status', endpoint: 'Endpoint', capability: 'Capability',
      endpointDescription: 'Q0 · digital_write — connect a digital output to this endpoint.' }),
  }
  const presentation = source
    ? "<blockquote>{{ value ?? t('noMessage') }}</blockquote>"
    : type === 'hardware' ? "<p>{{ t('output') }}: <strong>{{ t(value === undefined ? 'waitingForState' : value ? 'on' : 'off') }}</strong></p>"
      : "<dl><dt>{{ t('endpoint') }}</dt><dd>Q0</dd><dt>{{ t('capability') }}</dt><dd>digital_write</dd></dl>"
  const controls = source
    ? `<AppButton :disabled="busy" @click="run('read')">{{ t(busy ? 'reading' : 'readMessage') }}</AppButton>`
    : type === 'hardware' ? `<div class="app-flex"><AppButton :disabled="busy" @click="run('set', { enabled: true })">{{ t('turnOn') }}</AppButton><AppButton :disabled="busy" @click="run('set', { enabled: false })">{{ t('turnOff') }}</AppButton></div>` : ''
  return {
    translations,
    vue: `<script setup lang="ts">
import { ref, onBeforeUnmount } from 'vue'
const { AppButton, AppText, onPanelMessage, sendPanelMessage, usePluginI18n } = globalThis.PinPilotUI
const { t } = usePluginI18n()
const value = ref<string | boolean>()
const status = ref('waiting')
const updatedAt = ref('')
const error = ref('')
const busy = ref(false)
${workspace ? "const history = ref<Array<{ time: string; message: string | boolean | undefined }>>([])\n" : ''}let request = 0
let pending: number | undefined

function run(action: string, parameters = {}) {
  error.value = ''
  busy.value = true
  pending = ++request
  sendPanelMessage('action', { id: pending, action, parameters })
}
const stop = onPanelMessage(message => {
  if (message.type === 'state') {
    const state = message.state || {}
    value.value = state.ports?.${source ? 'message' : 'enabled'}
    error.value = state.error || ''
    status.value = state.available === false ? 'unavailable' : 'connected'
  }
  if (message.id !== pending || pending === undefined) return
  if (message.type === 'actionResult' || message.type === 'error') {
    busy.value = false
    pending = undefined
    if (message.type === 'error') { error.value = String(message.message); return }
    value.value = message.result?.${source ? 'message' : 'enabled'}
    status.value = 'updatedAt'
    updatedAt.value = new Date().toLocaleTimeString()
${workspace ? "    history.value.unshift({ time: new Date().toLocaleTimeString(), message: value.value })\n    history.value = history.value.slice(0, 10)\n" : ''}  }
})
onBeforeUnmount(stop)
</script>

<template>
  <section class="app-stack">
    <AppText as="h1" variant="heading">{{ t('heading') }}</AppText>
    <p>{{ t('description') }}</p>
    ${presentation}
    ${controls}
    <p role="status">{{ t(status, [updatedAt]) }}</p>
    <p v-if="error" role="alert">{{ error }}</p>${workspace ? `
    <h2>{{ t('recentReads') }}</h2>
    <p v-if="!history.length">{{ t('noReads') }}</p>
    <ol><li v-for="(entry, index) in history" :key="index"><time>{{ entry.time }}</time> — {{ entry.message }}</li></ol>` : ''}
  </section>
</template>

<style scoped>
blockquote { margin: 0; padding: 1rem; border-inline-start: 3px solid var(--pp-accent); font-size: 1.4rem; white-space: pre-wrap; overflow-wrap: anywhere; }
</style>
`,
    html: `<section class="app-stack">
  <h1 data-i18n="heading"></h1><p data-i18n="description"></p>
  <h2 data-i18n="${source ? 'latestMessage' : 'outputStatus'}"></h2>
  <p id="value" style="white-space:pre-wrap;overflow-wrap:anywhere"></p>
${source ? '  <button id="read" class="app-button" type="button" data-i18n="readMessage"></button>' : type === 'hardware' ? '  <button id="on" class="app-button" type="button" data-i18n="turnOn"></button><button id="off" class="app-button" type="button" data-i18n="turnOff"></button>' : ''}
  <p id="status" role="status"></p><p id="error" role="alert"></p>
${workspace ? '  <h2 data-i18n="recentReads"></h2><p id="empty" data-i18n="noReads"></p><ol id="history"></ol>' : ''}
</section>`,
    js: `const { t } = PinPilotUI.usePluginI18n()
const text = (id, value) => { document.getElementById(id).textContent = value }
const send = (type, payload) => window.parent.postMessage({ ...payload, protocol: 2, type }, '*')
let request = 0
let pending
let currentValue
let status = 'waiting'
let updatedAt = ''
function present(value) {
  currentValue = value
  text('value', ${source ? "value ?? t('noMessage')" : type === 'hardware' ? "t(value === undefined ? 'waitingForState' : value ? 'on' : 'off')" : "t('endpointDescription')"})
}
function updateStatus(key) {
  status = key
  text('status', t(status, [updatedAt]))
}
function run(action, parameters = {}) {
  pending = ++request
  document.querySelectorAll('button').forEach(button => { button.disabled = true })
  text('error', '')
  updateStatus('working')
  send('action', { id: pending, action, parameters })
}
${source ? "document.getElementById('read').onclick = () => run('read')" : type === 'hardware' ? "document.getElementById('on').onclick = () => run('set', { enabled: true })\ndocument.getElementById('off').onclick = () => run('set', { enabled: false })" : ''}
window.addEventListener('message', ({ source, data }) => {
  if (source !== window.parent || data?.protocol !== 2) return
  if (data.type === 'init' || data.type === 'theme') {
    const root = document.documentElement
    root.style.colorScheme = data.theme?.colorScheme || ''
    for (const [name, color] of Object.entries(data.theme?.colors || {})) {
      if (color) root.style.setProperty('--pp-' + name, color)
    }
    if (data.theme?.font?.family) root.style.setProperty('--pp-font', data.theme.font.family)
  }
  if (data.locale) document.documentElement.lang = data.locale
  if (data.type === 'init' || data.type === 'locale') {
    document.querySelectorAll('[data-i18n]').forEach(element => { element.textContent = t(element.dataset.i18n) })
    present(currentValue)
    updateStatus(status)
  }
  if (data.type === 'state') {
    present(data.state?.ports?.${source ? 'message' : 'enabled'})
    text('error', data.state?.error || '')
    updateStatus(data.state?.available === false ? 'unavailable' : 'connected')
  }
  if (data.id !== pending || pending === undefined) return
  if (data.type === 'actionResult' || data.type === 'error') {
    pending = undefined
    document.querySelectorAll('button').forEach(button => { button.disabled = false })
    if (data.type === 'error') { text('error', data.message); updateStatus('requestFailed'); return }
    const value = data.result?.${source ? 'message' : 'enabled'}
    present(value)
    updatedAt = new Date().toLocaleTimeString()
    updateStatus('updatedAt')
${workspace ? `    document.getElementById('empty').hidden = true
    const list = document.getElementById('history')
    const entry = document.createElement('li')
    entry.textContent = new Date().toLocaleTimeString() + ' — ' + value
    list.prepend(entry)
    while (list.children.length > 10) list.lastChild.remove()
` : ''}  }
})
`,
  }
}
