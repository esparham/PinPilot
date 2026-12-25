<script setup>
import { computed, onBeforeUnmount, ref, reactive } from 'vue'

const { AppAccordion, AppAlert, AppToast, AppBadge, AppButton, AppCard, AppEmptyState, AppInput, AppSelect, AppStat, AppText, AppTextarea, onPanelMessage, sendPanelMessage, usePluginI18n } = window.PinPilotUI

const { locale, t } = usePluginI18n()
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
const bearerCredential = ref('')
const disabled = computed(() => !ready.value || busy.value)
let sequence = 0
let pending

const stop = onPanelMessage(message => {
  if (message.type === 'init' || message.type === 'locale') {
    document.title = t('httpTitle')
    if (message.type === 'init') {
      options.value = message.options || {}
      ready.value = true
    }
  } else if (message.type === 'credentialSelection' && message.id === 1 && message.accepted) {
    bearerCredential.value = message.credentialId || ''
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

const overrides = reactive({ method: '', url: '', bearer_token: '', query: '', headers: '', body: '', bodyMode: 'json' })
const methods = computed(() => [{ value: '', label: t('savedRequest') }, ...['GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE'].map(value => ({ value, label: value }))])
const formats = computed(() => ['json', 'text'].map(value => ({ value, label: t(value) })))

function request() {
  try {
    const parameters = Object.fromEntries(['method', 'url', 'bearer_token']
      .filter(key => overrides[key]).map(key => [key, overrides[key]]))
    if (bearerCredential.value) parameters.bearer_token = { credential_id: bearerCredential.value }
    for (const key of ['query', 'headers']) {
      if (!overrides[key].trim()) continue
      const value = json(overrides[key])
      if (!value || Array.isArray(value) || typeof value !== 'object') throw new Error(t('invalidObject'))
      parameters[key] = value
    }
    if (overrides.body.trim()) parameters.body = overrides.bodyMode === 'json' ? json(overrides.body) : overrides.body
    run('request', parameters)
  } catch (failure) { error.value = failure.message }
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
        <AppText as="h1" variant="heading">{{ t('httpTitle') }}</AppText>
        <AppText variant="muted">{{ t('httpDescription') }}</AppText>
      </div>
      <AppBadge :label="t(!ready || busy ? 'working' : available ? 'ready' : 'unavailable')" />
    </header>
    <AppAlert v-if="error || sourceError || ports.error" :key="error || sourceError || ports.error" urgent :message="error || sourceError || ports.error" :dismiss-label="t('dismiss')" @dismiss="error = ''; sourceError = ''" />
    <AppAlert v-else-if="!available" urgent :message="t('sourceUnavailable')" />
    <AppToast v-if="completed && !error && !sourceError && !ports.error" :message="t('success')" :duration="3500" @dismiss="completed = false" />
    <AppCard>
      <div class="pp-source-grid">
        <AppStat :label="t('method')" :value="options.method || 'GET'" />
        <AppStat :label="t('status')" :value="reading.status_code ?? '—'" />
      </div>
      <AppStat :label="t('url')" :value="options.url || '—'" />
      <form @submit.prevent @keydown.enter="submitPanelForm($event, request)">
        <fieldset :disabled="disabled">
          <AppAccordion :label="t('requestOverrides')">
            <div class="pp-source-stack">
              <div class="pp-source-grid">
                <div><span class="field-label">{{ t('method') }}</span><AppSelect v-model="overrides.method" :label="t('method')" :options="methods" :disabled="disabled" /></div>
                <div><AppInput v-model="overrides.url" :label="t('url')" :placeholder="t('savedRequest')" /></div>
              </div>
              <div class="space-y-2">
                <AppInput v-if="!bearerCredential" v-model="overrides.bearer_token" :label="t('bearerToken')" type="password" autocomplete="off" />
                <AppButton @click="sendPanelMessage('selectCredential', { id: 1, action: 'request', field: 'bearer_token' })">
                  {{ t(bearerCredential ? 'credentialSelected' : 'selectCredential') }}
                </AppButton>
                <AppButton v-if="bearerCredential" @click="bearerCredential = ''">{{ t('clearCredential') }}</AppButton>
              </div>
              <div class="pp-source-grid">
                <div><AppTextarea v-model="overrides.query" :label="t('query')" rows="3" placeholder="{}" class="pp-source-code" /></div>
                <div><AppTextarea v-model="overrides.headers" :label="t('headers')" rows="3" placeholder="{}" class="pp-source-code" /></div>
              </div>
              <div><span class="field-label">{{ t('bodyFormat') }}</span><AppSelect v-model="overrides.bodyMode" :label="t('bodyFormat')" :options="formats" :disabled="disabled" /></div>
              <div><AppTextarea v-model="overrides.body" :label="t('requestBody')" rows="5" :placeholder="t('savedRequest')" class="pp-source-code" /></div>
            </div>
          </AppAccordion>
          <div><AppButton variant="primary" @click="submitPanelForm($event, request)">{{ t('sendRequest') }}</AppButton></div>
        </fieldset>
      </form>
    </AppCard>
    <AppCard :title="t('response')">
      <AppEmptyState v-if="(result?.response_body) === undefined" :description="t('noResult')" />
      <pre v-else tabindex="0" :aria-label="t('response')">{{ formatValue(result?.response_body) }}</pre>
    </AppCard>
    <AppCard :title="t('outputs')">
      <AppEmptyState v-if="(Object.keys(ports).length ? ports : undefined) === undefined" :description="t('noResult')" />
      <pre v-else tabindex="0" :aria-label="t('outputs')">{{ formatValue(Object.keys(ports).length ? ports : undefined) }}</pre>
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
.pp-source-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr)); gap: 1rem; }
.pp-source-stack { display: grid; gap: .75rem; min-width: 0; }
.pp-source pre { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 28rem; overflow: auto; font: .9rem/1.6 ui-monospace, monospace; }
.pp-source :is(p, dd, .app-stat dd) { overflow-wrap: anywhere; }
.pp-source-code { font-family: ui-monospace, monospace; }
.pp-source textarea { resize: vertical; }
@media (max-width: 30rem) { .pp-source { padding: .65rem; } }
</style>
