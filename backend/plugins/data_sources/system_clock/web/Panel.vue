<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import messages from './messages.json'

const { AppAlert, AppToast, AppBadge, AppButton, AppCard, AppEmptyState, AppStat, AppText, onPanelMessage, sendPanelMessage } = window.PinPilotUI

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
    document.title = t('clockTitle')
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

function formatValue(value) {
  return typeof value === 'string' ? value : JSON.stringify(value, null, 2)
}
</script>

<template>
  <main class="pp-source" :aria-busy="busy">
    <header class="pp-source-header">
      <div>
        <AppText as="h1" variant="heading">{{ t('clockTitle') }}</AppText>
        <AppText variant="muted">{{ t('clockDescription') }}</AppText>
      </div>
      <AppBadge :label="t(!ready || busy ? 'working' : available ? 'ready' : 'unavailable')" />
    </header>
    <AppAlert v-if="error || sourceError || ports.error" :key="error || sourceError || ports.error" urgent :message="error || sourceError || ports.error" :dismiss-label="t('dismiss')" @dismiss="error = ''; sourceError = ''" />
    <AppAlert v-else-if="!available" urgent :message="t('sourceUnavailable')" />
    <AppToast v-if="completed && !error && !sourceError && !ports.error" :message="t('success')" :duration="3500" @dismiss="completed = false" />
    <AppCard>
      <div class="pp-source-actions">
        <AppStat :label="t('timezone')" :value="t(options.timezone === 'utc' ? 'utc' : 'local')" />
        <AppButton variant="primary" :disabled="disabled" @click="run('read')">{{ t('read') }}</AppButton>
      </div>
      <div class="pp-source-grid pp-source-time">
        <AppStat class="pp-source-clock" :label="t('time')" :value="reading.time ?? '—'" />
        <AppStat :label="t('date')" :value="reading.date ?? '—'" />
        <AppStat :label="t('weekday')" :value="reading.weekday ?? '—'" />
        <AppStat :label="t('timestamp')" :value="reading.timestamp ?? '—'" />
      </div>
    </AppCard>
    <AppCard :title="t('isoTime')">
      <AppEmptyState v-if="(reading.iso_time ?? undefined) === undefined" :description="t('noReading')" />
      <pre v-else tabindex="0" :aria-label="t('isoTime')">{{ formatValue(reading.iso_time ?? undefined) }}</pre>
    </AppCard>
  </main>
</template>

<style>
.pp-source { display: grid; align-content: start; gap: 1rem; padding: 1rem; max-width: 90rem; margin-inline: auto; }
.pp-source-header, .pp-source-actions { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .75rem; }
.pp-source h1, .pp-source h2, .pp-source p { margin: 0; }
.pp-source-header > div { min-width: 0; display: grid; gap: .35rem; }
.pp-source :is(.app-card, .app-stat, form, fieldset) { min-width: 0; }
.pp-source fieldset { display: grid; gap: 1rem; margin: 0; padding: 0; border: 0; }
.pp-source-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr)); gap: 1rem; }
.pp-source pre { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 28rem; overflow: auto; font: .9rem/1.6 ui-monospace, monospace; }
.pp-source :is(p, dd, .app-stat dd) { overflow-wrap: anywhere; }
.pp-source-time { font-variant-numeric: tabular-nums; }
.pp-source-clock dd { font-size: clamp(2rem, 6vw, 3.5rem); }
.pp-source textarea { resize: vertical; }
@media (max-width: 30rem) { .pp-source { padding: .65rem; } }
</style>
