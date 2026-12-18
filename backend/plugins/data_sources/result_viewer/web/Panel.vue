<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import messages from './messages.json'

const { AppAlert, AppToast, AppBadge, AppButton, AppCard, AppEmptyState, AppSelect, AppText, AppTextarea, onPanelMessage, sendPanelMessage } = window.PinPilotUI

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
    document.title = t('viewerTitle')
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

function json(text) {
  try {
    return JSON.parse(text, (_key, value) => {
      if (typeof value === 'number' && !Number.isFinite(value)) throw new TypeError()
      return value
    })
  } catch {
    throw new Error(t('invalidJson'))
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

const mode = ref('json')
const value = ref('null')
const modes = computed(() => ['json', 'text'].map(value => ({ value, label: t(value) })))

function publish() {
  try { run('show_result', { value: mode.value === 'json' ? json(value.value) : value.value }) }
  catch (failure) { error.value = failure.message }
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
        <AppText as="h1" variant="heading">{{ t('viewerTitle') }}</AppText>
        <AppText variant="muted">{{ t('viewerDescription') }}</AppText>
      </div>
      <AppBadge :label="t(!ready || busy ? 'working' : available ? 'ready' : 'unavailable')" />
    </header>
    <AppAlert v-if="error || sourceError || ports.error" :key="error || sourceError || ports.error" urgent :message="error || sourceError || ports.error" :dismiss-label="t('dismiss')" @dismiss="error = ''; sourceError = ''" />
    <AppAlert v-else-if="!available" urgent :message="t('sourceUnavailable')" />
    <AppToast v-if="completed && !error && !sourceError && !ports.error" :message="t('success')" :duration="3500" @dismiss="completed = false" />
    <AppCard>
      <AppCard :title="t('result')">
        <AppEmptyState v-if="(reading.value) === undefined" :description="t('noResult')" />
        <pre v-else tabindex="0" :aria-label="t('result')">{{ formatValue(reading.value) }}</pre>
      </AppCard>
      <form @submit.prevent @keydown.enter="submitPanelForm($event, publish)">
        <fieldset :disabled="disabled">
          <div><span class="field-label">{{ t('mode') }}</span><AppSelect v-model="mode" :label="t('mode')" :options="modes" :disabled="disabled" /></div>
          <div><AppTextarea v-model="value" :label="t('value')" rows="6" maxlength="256000" class="pp-source-code" spellcheck="false" /></div>
          <div><AppButton variant="primary" @click="submitPanelForm($event, publish)">{{ t('showResult') }}</AppButton></div>
        </fieldset>
      </form>
    </AppCard>
  </main>
</template>

<style>
.pp-source-header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .75rem; }
.pp-source { display: grid; align-content: start; gap: 1rem; padding: 1rem; max-width: 90rem; margin-inline: auto; }
.pp-source h1, .pp-source h2, .pp-source p { margin: 0; }
.pp-source-header > div { min-width: 0; display: grid; gap: .35rem; }
.pp-source :is(.app-card, .app-stat, form, fieldset) { min-width: 0; }
.pp-source fieldset { display: grid; gap: 1rem; margin: 0; padding: 0; border: 0; }
.pp-source pre { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 28rem; overflow: auto; font: .9rem/1.6 ui-monospace, monospace; }
.pp-source :is(p, dd, .app-stat dd) { overflow-wrap: anywhere; }
.pp-source-code { font-family: ui-monospace, monospace; }
.pp-source textarea { resize: vertical; }
@media (max-width: 30rem) { .pp-source { padding: .65rem; } }
</style>
