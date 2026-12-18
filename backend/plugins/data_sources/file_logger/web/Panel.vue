<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import messages from './messages.json'

const { AppAlert, AppToast, AppBadge, AppButton, AppCard, AppDialog, AppEmptyState, AppInput, AppSelect, AppStat, AppText, AppTextarea, onPanelMessage, sendPanelMessage } = window.PinPilotUI

const locale = ref('en')
const options = ref({})
const ports = ref({})
const reading = ref({})
const ready = ref(false)
const available = ref(true)
const busy = ref(false)
const error = ref('')
const sourceError = ref('')
const result = ref()
const completed = ref(false)
const disabled = computed(() => !ready.value || busy.value)
let sequence = 0
let pending

function t(key) {
  return (messages[locale.value] || messages.en)[key]
}

const stop = onPanelMessage(message => {
  if (message.type === 'init' || message.type === 'locale') {
    locale.value = message.locale?.split('-')[0] || 'en'
    document.title = t('loggerTitle')
    if (message.type === 'init') {
      options.value = message.options || {}
      ready.value = true
    }
  } else if (message.type === 'state') {
    ports.value = message.state?.ports || {}
    reading.value = ports.value
    available.value = message.state?.available !== false
    sourceError.value = message.state?.error || ''
  } else if (pending && message.id === pending.id && ['actionResult', 'error'].includes(message.type)) {
    const request = pending
    pending = undefined
    clearTimeout(request.timeout)
    if (message.type === 'error') request.reject(new Error(message.message || t('operationFailed')))
    else request.resolve(message.result)
  }
})

async function run(action, parameters = {}) {
  if (disabled.value) return
  busy.value = true
  completed.value = false
  error.value = ''
  try {
    result.value = await new Promise((resolve, reject) => {
      const id = ++sequence
      const timeout = setTimeout(() => {
        pending = undefined
        reject(new Error(t('operationFailed')))
      }, 75_000)
      pending = { id, resolve, reject, timeout }
      sendPanelMessage('action', { id, action, parameters })
    })
    if (result.value && typeof result.value === 'object' && !Array.isArray(result.value)) {
      reading.value = { ...ports.value, ...result.value }
    }
    completed.value = true
    return result.value
  } catch (failure) {
    error.value = failure instanceof Error ? failure.message : t('operationFailed')
  } finally {
    busy.value = false
  }
}

onBeforeUnmount(() => {
  stop()
  if (pending) {
    clearTimeout(pending.timeout)
    pending.reject(new Error(t('operationFailed')))
    pending = undefined
  }
})

const mode = ref('text')
const level = ref('info')
const message = ref('')
const confirming = ref(false)
const modes = computed(() => ['text', 'json'].map(value => ({ value, label: t(value) })))

function write() {
  run(mode.value === 'json' ? 'log_record' : 'log', {
    [mode.value === 'json' ? 'data' : 'message']: message.value,
    level: level.value,
  })
}

async function clear() {
  await run('clear')
  confirming.value = false
}

// Native form submission is blocked by the plugin sandbox.
function submitPanelForm(event, task) {
  if (event instanceof KeyboardEvent && (!(event.target instanceof HTMLInputElement) || event.isComposing)) return
  event.preventDefault()
  if (event.currentTarget.closest('form')?.reportValidity()) task()
}

function formatValue(value) {
  return typeof value === 'string' ? value : JSON.stringify(value, null, 2)
}
</script>

<template>
  <main class="pp-source" :aria-busy="busy">
    <header class="pp-source-header">
      <div>
        <AppText as="h1" variant="heading">{{ t('loggerTitle') }}</AppText>
        <AppText variant="muted">{{ t('loggerDescription') }}</AppText>
      </div>
      <AppBadge :label="t(!ready || busy ? 'working' : available ? 'ready' : 'unavailable')" />
    </header>
    <AppAlert v-if="error || sourceError || ports.error" :key="error || sourceError || ports.error" urgent :message="error || sourceError || ports.error" :dismiss-label="t('dismiss')" @dismiss="error = ''; sourceError = ''" />
    <AppAlert v-else-if="!available" urgent :message="t('sourceUnavailable')" />
    <AppToast v-if="completed && !error && !sourceError && !ports.error" :message="t('success')" :duration="3500" @dismiss="completed = false" />
    <AppCard>
      <AppStat :label="t('path')" :value="ports.path || options.path || 'logs/pinpilot.log'" />
      <div class="pp-source-grid">
        <AppStat :label="t('lineCount')" :value="ports.line_count ?? '—'" />
        <AppStat :label="t('bytesWritten')" :value="ports.bytes_written ?? '—'" />
      </div>
      <form @submit.prevent @keydown.enter="submitPanelForm($event, write)">
        <fieldset :disabled="disabled">
          <div class="pp-source-grid">
            <div><span class="field-label">{{ t('mode') }}</span><AppSelect v-model="mode" :label="t('mode')" :options="modes" :disabled="disabled" /></div>
            <div><AppInput v-model="level" :label="t('level')" required maxlength="80" /></div>
          </div>
          <div><AppTextarea v-model="message" :label="t(mode === 'json' ? 'record' : 'message')" rows="5" :maxlength="mode === 'json' ? 256000 : 8000" /></div>
          <div class="pp-source-actions">
            <AppButton variant="primary" @click="submitPanelForm($event, write)">{{ t('writeLog') }}</AppButton>
            <AppButton variant="danger" @click="confirming = true">{{ t('clearLog') }}</AppButton>
          </div>
        </fieldset>
      </form>
    </AppCard>
    <AppCard :title="t('lastLine')">
      <AppEmptyState v-if="(ports.last_line ?? undefined) === undefined" :description="t('noResult')" />
      <pre v-else tabindex="0" :aria-label="t('lastLine')">{{ formatValue(ports.last_line ?? undefined) }}</pre>
    </AppCard>
  </main>
  <AppDialog v-model:open="confirming" :label="t('clearLog')">
    <div class="pp-source-stack">
      <p>{{ t('clearLogPrompt') }}</p>
      <div class="pp-source-actions">
        <AppButton :disabled="disabled" @click="confirming = false">{{ t('cancel') }}</AppButton>
        <AppButton variant="danger" :disabled="disabled" @click="clear">{{ t('confirmClear') }}</AppButton>
      </div>
    </div>
  </AppDialog>
</template>

<style>
.pp-source { display: grid; align-content: start; gap: 1rem; padding: 1rem; max-width: 90rem; margin-inline: auto; }
.pp-source-header, .pp-source-actions { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .75rem; }
.pp-source h1, .pp-source h2, .pp-source p { margin: 0; }
.pp-source-header > div { min-width: 0; display: grid; gap: .35rem; }
.pp-source :is(.app-card, .app-stat, form, fieldset) { min-width: 0; }
.pp-source fieldset { display: grid; gap: 1rem; margin: 0; padding: 0; border: 0; }
.pp-source-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr)); gap: 1rem; }
.pp-source-stack { display: grid; gap: .75rem; min-width: 0; }
.pp-source pre { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 28rem; overflow: auto; font: .9rem/1.6 ui-monospace, monospace; }
.pp-source :is(p, dd, .app-stat dd) { overflow-wrap: anywhere; }
.pp-source textarea { resize: vertical; }
@media (max-width: 30rem) { .pp-source { padding: .65rem; } }
</style>
