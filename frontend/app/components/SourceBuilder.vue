<script setup lang="ts">
import { deviceNameTaken, usePinpilot, type FieldMapping, type PreviewResult } from '~/composables/usePinpilot'

const { t } = useI18n()

/**
 * Configures any data source plugin.
 *
 * Sources are plugins, not just HTTP. A clock, a CPU sensor and a third-party
 * plugin each declare their own ``options_schema`` and ``outputs``, so this
 * builder renders their real configuration form and previews their real ports.
 * The HTTP source keeps its three-step request/response/publish flow because it
 * genuinely has those three concerns; every other source gets the simple
 * configure-and-preview flow it actually needs.
 */
const props = defineProps<{
  device?: any
  kind: string
  kindName: string
  kindDescription: string
  definition?: any
  inWorkflow?: boolean
  workflowSource?: boolean
  testDisabled?: boolean
  scriptPreviewInput?: { value: unknown } | null
}>()
const emit = defineEmits<{ close: []; saved: [deviceId: string]; test: [] }>()

const store = usePinpilot()
const { ask } = useAppConfirm()

const validPanel = ref(true)
const workflowOnly = computed(() => props.workflowSource || props.device?.workflow_only)
const isHttp = computed(() => props.definition?.setup_editor === 'http')
const isAi = computed(() => props.kind === 'ai_source')
const schema = computed(() => {
  const fields = props.definition?.options_schema || []
  if (!isAi.value) return fields
  return fields.map((field: any) => {
    if (field.name === 'system_prompt') return { ...field, label: t('aiSystemInstructions'), help: t('aiSystemInstructionsHelp') }
    if (field.name === 'prompt') return { ...field, label: t('aiDefaultPrompt'), help: t('aiDefaultPromptHelp') }
    return field
  })
})
const hasSetupFields = computed(() => schema.value.some((field: { hidden?: boolean }) => !field.hidden))
const hasScriptEditor = computed(() => schema.value.some((option: { editor?: string }) => option.editor === 'javascript'))
const runtimeStatus = ref<Record<string, string>>({})
onMounted(async () => {
  if (!hasScriptEditor.value) return
  try { runtimeStatus.value = await $fetch<Record<string, string>>('/api/diagnostics/runtimes') }
  catch { runtimeStatus.value = {} }
})
const declaredOutputs = computed(() => props.definition?.outputs || [])

const step = ref(1)
const scriptSettings = ref(false)
const busy = ref(false)
const message = ref('')
const messageLevel = ref<'ok' | 'error'>('ok')

const name = ref(props.device?.name || props.kindName || '')
const options = ref<Record<string, any>>({ ...defaultsFromSchema(),
  ...(props.workflowSource && isHttp.value ? { url: '', interval_seconds: 0 } : {}),
  ...(props.device?.options || {}) })
const fields = ref<FieldMapping[]>(normaliseFields(props.device?.options?.fields))

const preview = ref<PreviewResult | null>(null)
const genericPreview = ref<Record<string, any> | null>(null)
const previewError = ref('')
const previewLoading = ref(false)
const configurationForm = ref<HTMLFormElement | null>(null)

const dirty = ref(false)
const initialSnapshot = ref('')

function defaultsFromSchema(): Record<string, any> {
  const options = props.definition?.options_schema || []
  return Object.fromEntries(options.filter((option: { default?: unknown }) => option.default !== undefined)
    .map((option: { name: string; default: unknown }) => [option.name, option.default]))
}

function setHttpCredential(id: string | undefined) {
  options.value.credential_id = id || ''
  if (id) Object.assign(options.value, { token: '', password: '', api_key_value: '' })
}

function mappingType(type: string) {
  if (type === 'string') return 'text'
  if (type === 'null') return 'json'
  return type || 'json'
}

function normaliseFields(raw: any): FieldMapping[] {
  let list = raw
  if (typeof list === 'string') {
    try { list = JSON.parse(list) } catch { list = [] }
  }
  if (!Array.isArray(list)) return []
  return list.map((field: any) => ({
    name: field.name || '', path: field.path || '', type: mappingType(field.type),
    reduce: field.reduce || '', map: field.map || '', label: field.label || '', unit: field.unit || '',
  }))
}

const mappedPaths = computed(() => fields.value.map(field => field.path).filter(Boolean))
const livePorts = computed(() => preview.value?.ports || {})
const fieldErrors = computed(() => preview.value?.field_errors || {})

/** Ports produced by the custom JavaScript transform, reported by the editor. */
const transformPorts = ref<Record<string, any>>({})
const transformPending = ref(false)
const invalidTransformNames = ref(false)

/**
 * The full port list the source will actually publish.
 *
 * Mapped fields first, then transform ports on top, because a transform key
 * with the same name overrides the mapping. Showing only the mapped fields in
 * the Publish step understated the real contract.
 */
const publishedPorts = computed(() => ({ ...livePorts.value, ...transformPorts.value }))
const publishedCount = computed(() => Object.keys(publishedPorts.value).length)

/** Ports the non-HTTP preview actually returned. */
const genericPorts = computed(() => genericPreview.value || {})

const canTest = computed(() => (isHttp.value ? Boolean(options.value.url?.trim()) : true))
const hasRequestUrl = computed(() => canTest.value || (workflowOnly.value && options.value.interval_seconds === 0))
const duplicateName = computed(() => deviceNameTaken(store.devices, name.value, props.device?.id))
const canSave = computed(() => validPanel.value && !duplicateName.value && Boolean(name.value.trim())
  && (!isHttp.value || (hasRequestUrl.value && !transformPending.value && !invalidTransformNames.value)))

/* ------------------------------------------------------------ step navigation */

/** The HTTP flow has three steps; every other plugin is configured in one. */
const lastStep = computed(() => (isHttp.value ? 3 : 1))
const isLastStep = computed(() => step.value >= lastStep.value)

/**
 * Whether the current step is complete enough to move on.
 *
 * Step 1 needs somewhere to call. Step 2 needs something to publish, because a
 * source with no ports and no transform would save and then do nothing.
 */
const canAdvance = computed(() => {
  if (!isHttp.value) return canSave.value
  if (step.value === 1) return !duplicateName.value && Boolean(name.value.trim()) && hasRequestUrl.value
  if (step.value === 2) {
    return !transformPending.value && !invalidTransformNames.value
      && Boolean(workflowOnly.value || props.inWorkflow || options.value._reference_response || options.value.method === 'HEAD' || fields.value.length || options.value.js_transform?.trim())
  }
  return canSave.value
})

const nextLabel = computed(() => {
  if (step.value === 1) return t('nextResponse')
  if (step.value === 2) return t('nextReview')
  return t('save')
})

/** Why the current step cannot advance, so the button is never a dead end. */
const advanceHint = computed(() => {
  if (!isHttp.value || canAdvance.value) return ''
  if (step.value === 1) {
    if (!name.value.trim()) return t('giveTheSourceANameToContinue')
    return t('addARequestUrlToContinue')
  }
  if (step.value === 2) {
    if (transformPending.value) return t('checkingJavascriptOutputs')
    if (invalidTransformNames.value) return t('giveEachJavascriptOutputAUniqueName')
    return t('mapAtLeastOneFieldOrWrite')
  }
  return ''
})

async function nextStep() {
  if (props.inWorkflow && isLastStep.value && !dirty.value) {
    if (configurationForm.value?.reportValidity() !== false) emit('test')
    return
  }
  if (!canAdvance.value) return
  // A non-HTTP plugin has a single step, so the primary button saves directly.
  // Without this guard it fell into the HTTP branch below and ran an HTTP
  // request against a source that has no URL.
  if (!isHttp.value) {
    await save()
    return
  }
  if (step.value === 1) {
    if (!workflowOnly.value) {
      if (!preview.value) await testRequest()
      if (!preview.value) return
    }
    step.value = 2
    return
  }
  if (step.value === 2) {
    step.value = 3
    return
  }
  await save()
}

function previousStep() {
  if (step.value > 1) step.value -= 1
}

function snapshot() {
  return JSON.stringify({ name: name.value, options: options.value, fields: fields.value })
}

watch([name, options, fields], () => {
  dirty.value = snapshot() !== initialSnapshot.value
}, { deep: true })

onMounted(() => { initialSnapshot.value = snapshot() })

/**
 * Reset every piece of state when the builder is pointed at a different plugin
 * or device.
 *
 * Vue reuses this component instance across openings, so without this a CPU
 * temperature dialog inherited the previous HTTP attempt's error message, step
 * number and preview. Keying the reset on kind+device is what makes the dialog
 * always describe the thing it is actually configuring.
 */
function resetFor(device: any) {
  step.value = 1
  busy.value = false
  message.value = ''
  messageLevel.value = 'ok'
  name.value = device?.name || props.kindName || ''
  validPanel.value = true
  options.value = { ...defaultsFromSchema(), ...(device?.options || {}) }
  fields.value = normaliseFields(device?.options?.fields)
  preview.value = null
  genericPreview.value = null
  transformPorts.value = {}
  transformPending.value = false
  invalidTransformNames.value = false
  previewError.value = ''
  previewLoading.value = false
  dirty.value = false
  initialSnapshot.value = snapshot()
}

watch(() => [props.kind, props.device?.id] as const, () => resetFor(props.device))

function addFieldFromTree(path: string, value: any, type: string) {
  // Strip wildcard and index markers before deriving a name, so
  // "slideshow.slides[*]" becomes "slides" rather than "_".
  const base = (path.replace(/\[\*\]/g, '').replace(/\[\d+\]/g, '').split(/[.[\]]+/).filter(Boolean).pop() || 'value')
    .replace(/[^A-Za-z0-9_]/g, '_')
    .replace(/^(\d)/, 'f_$1')
    .toLowerCase()
  let portName = base || 'value'
  let suffix = 2
  while (fields.value.some(field => field.name === portName)) portName = `${base}_${suffix++}`
  fields.value = [...fields.value, {
    name: portName,
    path,
    type: mappingType(type === 'object' ? 'json' : type),
    reduce: '',
    map: '',
    label: portName,
    unit: '',
  }]
}

async function testRequest() {
  previewLoading.value = true
  previewError.value = ''
  message.value = ''
  try {
    preview.value = await store.previewHttpSource({ ...options.value, js_transform: '', fields: fields.value }, props.device?.id)
    if (preview.value.ok) {
      if (step.value === 1) step.value = 2
    }
  } catch (error: any) {
    previewError.value = error?.data?.detail || error?.message || t('couldNotRunThisRequest')
    preview.value = null
  } finally {
    previewLoading.value = false
  }
}

/**
 * Re-resolve the mapped ports against the response already in hand.
 *
 * Step 3 shows the values a source will publish, so it must follow the field
 * list. Without this, adding a field in step 2 left step 3 claiming "No ports
 * mapped yet" until the request was run again.
 */
let resolveTimer: ReturnType<typeof setTimeout> | null = null
function scheduleResolve() {
  if (!preview.value) return
  if (resolveTimer) clearTimeout(resolveTimer)
  resolveTimer = setTimeout(async () => {
    const response = preview.value
    const mappings = fields.value
    if (!response) return
    try {
      const result = await store.resolveHttpFields({ ...options.value, js_transform: '', fields: mappings }, response.data)
      // Keep the response body we already have; only the resolved ports change.
      if (preview.value === response && fields.value === mappings) {
        preview.value = { ...response, ports: result.ports || {}, field_errors: result.field_errors || {} }
      }
    } catch {
      // A half-typed path must not blank the panel; the mapper shows the error.
    }
  }, 350)
}

watch(fields, scheduleResolve, { deep: true })
onBeforeUnmount(() => { if (resolveTimer) clearTimeout(resolveTimer) })
watch(() => props.scriptPreviewInput, () => {
  genericPreview.value = null
  previewError.value = ''
})

/** Read one live sample from any non-HTTP source plugin. */
async function testSource() {
  if (!await validateConfiguration()) return
  const scriptInput = props.scriptPreviewInput
  if (scriptInput === null) return
  previewLoading.value = true
  previewError.value = ''
  if (hasScriptEditor.value) genericPreview.value = null
  try {
    const result = await $fetch<{ preview: Record<string, any> }>('/api/plugin-packages/preview/' + props.kind, {
      method: 'POST', body: { options: options.value, instance_id: props.device?.id, input: scriptInput?.value },
    })
    if (scriptInput !== props.scriptPreviewInput) return
    genericPreview.value = result.preview || {}
    if (!hasScriptEditor.value) {
      const count = Object.keys(genericPreview.value).length
      message.value = t('portsRead', { source: props.kindName }, count)
      messageLevel.value = 'ok'
    }
  } catch (error: any) {
    if (scriptInput !== props.scriptPreviewInput) return
    previewError.value = error?.data?.detail || error?.message || t('couldNotReadThisSource')
    genericPreview.value = null
  } finally {
    previewLoading.value = false
  }
}

async function validateConfiguration() {
  const form = configurationForm.value
  if (!form || form.checkValidity()) return true
  scriptSettings.value = false
  await nextTick()
  return form.reportValidity()
}

async function save(continueToTest = true) {
  if (!canSave.value || !await validateConfiguration()) return false
  busy.value = true
  try {
    const payload = {
      name: name.value.trim(),
      kind: props.kind,
      workflow_only: props.workflowSource,
      options: isHttp.value ? { ...options.value, fields: fields.value } : options.value,
    }
    let deviceId: string
    if (props.device) {
      deviceId = props.device.id
      await store.updateDevice(deviceId, payload)
    } else {
      const created = await store.createDevice(payload)
      deviceId = created.id
    }
    dirty.value = false
    initialSnapshot.value = snapshot()
    emit('saved', deviceId)
    if (!props.inWorkflow) emit('close')
    else if (continueToTest) emit('test')
    return true
  } catch (error: any) {
    message.value = error?.data?.detail || error?.message || t('couldNotSaveThisSource')
    messageLevel.value = 'error'
    return false
  } finally {
    busy.value = false
  }
}

function saveForDraft() {
  return !dirty.value || save(false)
}

async function confirmDiscard() {
  return !busy.value && (!dirty.value || await ask({ title: t('discardSourceChanges'), description: t('changesSinceTheLastSaveWillBe'), action: t('discardChanges') }))
}

async function requestClose() {
  if (await confirmDiscard()) emit('close')
}

const httpSteps = computed(() => [
  { id: 1, label: t('request'), hint: t('whereToCall') },
  { id: 2, label: t('response2'), hint: t('mapFieldsAndShapeTheData') },
  { id: 3, label: t('review'), hint: t('confirmWhatItPublishes') },
])

function portPreview(value: any): string {
  if (value === null || value === undefined) return 'null'
  if (Array.isArray(value)) {
    // Summarise object arrays: dumping whole records here is unreadable.
    if (value.some(item => item !== null && typeof item === 'object')) {
      return `[${t('itemCount', value.length)}]`
    }
    return `[${value.slice(0, 4).map(item => JSON.stringify(item)).join(', ')}${value.length > 4 ? ', …' : ''}]`
  }
  if (typeof value === 'object') {
    const keys = Object.keys(value)
    return `{${t('fieldCount', keys.length)}: ${keys.slice(0, 4).join(', ')}${keys.length > 4 ? ', …' : ''}}`
  }
  const text = String(value)
  return text.length > 90 ? `${text.slice(0, 90)}…` : text
}

/**
 * Type badge for a published port. The plugin's declared output type wins,
 * because a null reading still has a real type ("number", not "json").
 */
function portType(name: string, value: any): string {
  const declared = declaredOutputs.value.find((port: any) => port.name === name)?.type
  if (declared) return declared === 'integer' ? 'number' : declared
  if (value === null || value === undefined) return '—'
  if (Array.isArray(value)) return 'array'
  if (typeof value === 'number') return 'number'
  if (typeof value === 'boolean') return 'bool'
  if (typeof value === 'string') return 'text'
  return 'json'
}
</script>

<template>
  <AppModal aria-labelledby="source-builder-title" dismiss-on-backdrop @dismiss="requestClose"
    class="flex w-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl"
    :class="hasScriptEditor ? 'h-[calc(100dvh-1.5rem)] max-w-[96rem]' : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-5xl'">
      <header class="flex shrink-0 items-start justify-between gap-4 border-b border-white/[.08] p-4 sm:p-5">
        <div class="min-w-0">
          <p class="eyebrow">{{ inWorkflow ? $t('workflowStep') : device ? $t('editDataSource') : $t('newDataSource') }}</p>
          <h2 id="source-builder-title" data-modal-focus tabindex="-1" class="mt-1 break-words text-xl font-semibold focus:outline-none">{{ kindName }}</h2>
          <p class="mt-1 max-w-2xl text-xs leading-relaxed text-slate-400">
            {{ inWorkflow ? $t('sourceSettingsApplyToEveryWorkflowUsing') : kindDescription }}
          </p>
        </div>
        <div class="flex shrink-0 items-center gap-2">
          <button class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5" :aria-label="$t('close')" @click="requestClose">×</button>
        </div>
      </header>

      <!-- HTTP: the three-step flow, because it has three real concerns -->
      <div v-if="isHttp" class="flex shrink-0 flex-wrap items-center gap-2 border-b border-white/[.08] px-5 py-3">
        <button
          v-for="item in httpSteps" :key="item.id"
          class="flex items-center gap-2 rounded-xl px-3 py-2 text-left text-xs transition disabled:cursor-not-allowed disabled:opacity-40"
          :class="step === item.id ? 'bg-emerald-300/10 font-semibold text-emerald-200 ring-1 ring-inset ring-emerald-300/20' : 'text-slate-400 hover:bg-white/[.04]'"
          :disabled="item.id > step && !canAdvance"
          :title="item.id > step && !canAdvance ? advanceHint : item.hint"
          @click="step = item.id"
        >
          <span class="grid size-5 place-items-center rounded-md text-[10px]" :class="step === item.id ? 'bg-emerald-300 text-slate-950' : 'bg-white/10'">{{ item.id }}</span>
          <span>{{ item.label }}</span>
        </button>
      </div>

      <div class="min-h-0 min-w-0 flex-1 space-y-5 overflow-y-auto overscroll-contain p-3 sm:p-5">
        <p v-if="message" class="rounded-xl border px-4 py-3 text-xs" :class="messageLevel === 'ok' ? 'border-emerald-300/20 bg-emerald-300/[.05] text-emerald-200' : 'border-rose-400/20 bg-rose-400/[.05] text-rose-200'">
          {{ message }}
        </p>
        <p v-if="previewError && !hasScriptEditor" class="rounded-xl border border-rose-400/20 bg-rose-400/[.05] px-4 py-3 text-xs text-rose-200">{{ previewError }}</p>

        <!-- ================= HTTP flow ================= -->
        <template v-if="isHttp">
          <div v-if="step === 1" class="space-y-4">
            <HttpRequestLayout v-model:method="options.method" v-model:auth="options.auth_type">
              <template #source>
                <div class="grid gap-1.5">
                  <label class="field-label" for="src-name">{{ $t('sourceName') }}</label>
                  <input id="src-name" v-model="name" maxlength="100" :aria-invalid="duplicateName || undefined" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40" :placeholder="kindName">
                  <span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span>
                </div>
              </template>
              <template #url>
                <div class="grid gap-1.5">
                  <label class="field-label" for="src-url">{{ $t('requestUrl') }}</label>
                  <input id="src-url" v-model="options.url" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 font-mono text-xs text-slate-200 outline-none focus:border-emerald-300/40" placeholder="https://api.example.com/data">
                  <p v-if="workflowOnly" class="text-xs text-slate-400">{{ $t('workflowRequestUrlHint') }}</p>
                </div>
              </template>
              <template #request-setting>
                <div class="grid gap-1.5">
                  <label class="field-label" for="src-interval">{{ $t('pollIntervalSeconds0ToDisable') }}</label>
                  <input id="src-interval" v-model.number="options.interval_seconds" type="number" min="0" step="0.001" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40">
                </div>
              </template>
              <template #credentials>
                <CredentialPicker v-if="['bearer', 'basic', 'api_key'].includes(options.auth_type)"
                  :model-value="options.credential_id" :empty-label="$t('enterSecretForThisSource')"
                  @update:model-value="setHttpCredential" />
                <div v-if="options.auth_type === 'bearer' && !options.credential_id" class="grid gap-1.5">
                  <label class="field-label" for="src-token">{{ $t('bearerToken') }}</label>
                  <input id="src-token" v-model="options.token" type="password" autocomplete="off" class="field-control" :placeholder="$t('token')">
                </div>
                <div v-else-if="options.auth_type === 'basic'" class="grid gap-3 sm:grid-cols-2">
                  <label class="field-label" for="src-user">{{ $t('username') }}<input id="src-user" v-model="options.username" autocomplete="off" class="field-control"></label>
                  <label v-if="!options.credential_id" class="field-label" for="src-password">{{ $t('password') }}<input id="src-password" v-model="options.password" type="password" autocomplete="off" class="field-control"></label>
                </div>
                <div v-else-if="options.auth_type === 'api_key'" class="grid gap-3 sm:grid-cols-2">
                  <label class="field-label" for="src-key-name">{{ $t('headerName') }}<input id="src-key-name" v-model="options.api_key_name" class="field-control" placeholder="X-API-Key"></label>
                  <label v-if="!options.credential_id" class="field-label" for="src-key-value">{{ $t('apiKey') }}<input id="src-key-value" v-model="options.api_key_value" type="password" autocomplete="off" class="field-control"></label>
                </div>
              </template>
              <template #advanced>
                <details class="rounded-xl border border-white/[.08] bg-inset/10 p-3">
                  <summary class="cursor-pointer text-xs font-medium text-slate-300">{{ $t('headersQueryBodyAndTimeout') }}</summary>
                  <div class="mt-3 grid gap-3 sm:grid-cols-2">
                    <label class="field-label">{{ $t('timeoutSeconds') }}<input v-model.number="options.timeout_seconds" type="number" min="1" max="60" class="field-control"></label>
                    <label class="field-label">{{ $t('headersJson') }}<textarea v-model="options.headers_json" rows="3" spellcheck="false" class="field-control font-mono text-xs" /></label>
                    <label class="field-label">{{ $t('queryParametersJson') }}<textarea v-model="options.query_json" rows="3" spellcheck="false" class="field-control font-mono text-xs" /></label>
                    <div class="space-y-2">
                      <label class="field-label">{{ $t('bodyFormat') }}
                        <AppSelect :model-value="options.body_format || 'json'"
                          :options="[{ value: 'json', label: 'JSON' }, { value: 'text', label: 'Plain text' }]"
                          @change="options.body_format = $event" />
                      </label>
                      <label v-if="options.body_format === 'text' || !['GET', 'HEAD'].includes(options.method || 'GET')" class="field-label">
                        {{ $t('requestBody') }}<textarea v-model="options.body_json" rows="3" spellcheck="false" class="field-control font-mono text-xs" />
                      </label>
                    </div>
                  </div>
                </details>
              </template>
            </HttpRequestLayout>
            <slot name="workflow-inputs" />
            <slot name="workflow-settings" :confirm-discard="confirmDiscard" />
            <div class="flex flex-wrap items-center gap-3 pt-1">
              <button class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40" :disabled="!canTest || previewLoading" @click="testRequest">
                {{ previewLoading ? $t('calling') : $t('testRequest') }}
              </button>
              <p v-if="preview && !preview.ok" role="status" class="text-xs text-rose-200">HTTP {{ preview.status_code }}</p>
              <span class="text-[11px] text-slate-500">{{ inWorkflow ? $t('runsTheSourceRequestToPreviewIts') : $t('runsTheRealRequestSoYouCan') }}</span>
            </div>
          </div>

          <div v-if="step === 2" class="space-y-4">
            <div v-if="!preview" class="empty-state">
              <div class="empty-glyph">⇄</div>
              <p class="font-medium">{{ $t('noResponseYet') }}</p>
              <p class="mt-1 text-xs text-slate-500">{{ $t('runTheRequestOnStep1To') }}</p>
              <button class="mt-4 text-xs font-semibold text-emerald-300" @click="step = 1">{{ $t('backToTheRequest') }}</button>
            </div>
            <div v-else class="space-y-4">
              <div class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/[.08] bg-well px-4 py-3">
                <div class="flex min-w-0 items-center gap-2">
                  <span class="size-2 shrink-0 rounded-full" :class="preview.ok ? 'bg-emerald-300' : 'bg-amber-300'" />
                  <span class="break-all text-sm font-semibold">HTTP {{ preview.status_code }} · {{ preview.content_type || $t('response2') }}</span>
                </div>
                <button class="text-xs font-semibold text-emerald-300 hover:text-emerald-200" :disabled="previewLoading" @click="testRequest">{{ $t('refresh') }}</button>
              </div>

              <div class="grid items-start gap-4 lg:grid-cols-[minmax(0,.9fr)_minmax(0,1.1fr)]">
                <section class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3">
                  <p class="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('responseTreeClickAValueToMap') }}</p>
                  <div class="max-h-[26rem] overflow-auto pr-1">
                    <JsonTree :data="preview.data" :mapped="mappedPaths" @pick="addFieldFromTree" />
                  </div>
                </section>

                <section class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3">
                  <p class="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('fieldsThisSourcePublishes') }}</p>
                  <FieldMapper v-model="fields" :samples="livePorts" :errors="fieldErrors" />
                </section>
              </div>

              <details class="rounded-xl border border-white/[.08] bg-inset/10 p-3">
                <summary class="cursor-pointer text-xs font-medium text-slate-300">{{ $t('rawResponseBody') }}</summary>
                <pre class="mt-2 max-h-72 overflow-auto rounded-lg bg-inset/30 p-3 text-[10px] leading-5 text-slate-300">{{ JSON.stringify(preview.data, null, 2) }}</pre>
              </details>

              <section class="rounded-xl border border-white/[.08] bg-well p-4">
                <JsTransformEditor
                  v-model="options.js_transform"
                  v-model:output-names="options.js_output_names"
                  :data="preview?.data"
                  :mapped-ports="livePorts"
                  @result="transformPorts = $event"
                  @pending="transformPending = $event"
                  @invalid-names="invalidTransformNames = $event"
                />
              </section>
            </div>
          </div>

          <div v-if="step === 3" class="space-y-4">
            <section class="rounded-xl border border-emerald-300/20 bg-emerald-300/[.04] p-4">
              <p class="text-[10px] font-semibold uppercase tracking-wider text-emerald-200/70">{{ $t('portsThisSourceWillPublish') }}</p>
              <div class="mt-3 grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
                <div v-for="(value, key) in publishedPorts" :key="key" class="rounded-lg border border-white/[.07] bg-inset/25 px-3 py-2">
                  <p class="font-mono text-[11px] font-semibold text-emerald-100">{{ key }}</p>
                  <p class="mt-0.5 break-all font-mono text-[10px] text-slate-400">{{ portPreview(value) }}</p>
                  <p v-if="transformPorts[key] !== undefined" class="mt-1 text-[9px] uppercase tracking-wider text-violet-300/70">{{ $t('fromJavascript') }}</p>
                </div>
              </div>
              <p v-if="!publishedCount" class="mt-2 text-xs text-amber-200/80">{{ $t('noPortsMappedYetGoBackTo') }}</p>
            </section>

            <section class="rounded-xl border border-white/[.08] bg-well p-4">
              <p class="text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('summary') }}</p>
              <dl class="mt-3 grid gap-2 text-xs sm:grid-cols-2">
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('name2') }}</dt><dd class="text-slate-200">{{ name || '—' }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">URL</dt><dd class="break-all font-mono text-[11px] text-slate-200">{{ options.url || '—' }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('method') }}</dt><dd class="text-slate-200">{{ (options.method || 'GET').toUpperCase() }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('every') }}</dt><dd class="text-slate-200">{{ options.interval_seconds === 0 ? $t('onlyWhenTriggered') : `${options.interval_seconds ?? 10}s` }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('mapped2') }}</dt><dd class="text-slate-200">{{ $t('fieldCount', fields.length) }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('transform') }}</dt><dd class="text-slate-200">{{ options.js_transform?.trim() ? $t('yes') : $t('none') }}</dd></div>
              </dl>
              <p class="mt-3 text-[11px] leading-relaxed text-slate-500">
                {{ $t('sourceReviewHint', [device ? $t('saveChanges') : $t('createSource'), $t('back')]) }}
              </p>
            </section>
          </div>
        </template>

        <!-- ================= Generic plugin flow ================= -->
        <template v-else>
          <div class="grid min-w-0 items-start gap-4"
            :class="hasScriptEditor ? 'lg:min-h-full lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)_minmax(0,1fr)] lg:items-stretch' : inWorkflow ? 'xl:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]' : 'xl:grid-cols-2'">
            <section v-if="hasScriptEditor" class="min-w-0 space-y-3 rounded-xl border border-white/10 bg-well p-4" :aria-label="$t('inputs')">
              <h3 class="text-sm font-semibold">{{ $t('inputs') }}</h3>
              <ResultValue v-if="scriptPreviewInput" :value="scriptPreviewInput.value" />
              <p v-else class="text-xs text-slate-400">{{ scriptPreviewInput === null ? $t('scriptPreviewInputUnavailable') : $t('scriptPreviewPassesNull') }}</p>
              <slot name="workflow-inputs" />
            </section>

            <section class="min-w-0 space-y-4">
              <div v-if="hasScriptEditor" class="flex flex-wrap items-center gap-2 border-b border-white/10 pb-3">
                <button type="button" class="rounded-md px-3 py-1.5 text-xs font-semibold hover:bg-white/5" :aria-pressed="!scriptSettings"
                  :class="{ 'bg-emerald-300/10 text-emerald-200': !scriptSettings }" @click="scriptSettings = false">{{ $t('stepParameters') }}</button>
                <button type="button" class="rounded-md px-3 py-1.5 text-xs font-semibold hover:bg-white/5" :aria-pressed="scriptSettings"
                  :class="{ 'bg-emerald-300/10 text-emerald-200': scriptSettings }" @click="scriptSettings = true">{{ $t('settings') }}</button>
                <button v-if="definition?.preview" type="button" class="ml-auto rounded-lg bg-emerald-300 px-3 py-1.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
                  :disabled="busy || previewLoading || scriptPreviewInput === null" @click="testSource">{{ previewLoading ? $t('running2') : $t('runPreview') }}</button>
              </div>

              <div v-show="!hasScriptEditor || scriptSettings" class="grid gap-1.5">
                <label class="field-label" for="gen-name">{{ $t('sourceName') }}</label>
                <input id="gen-name" v-model="name" maxlength="100" :aria-invalid="duplicateName || undefined" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40" :placeholder="kindName">
                <span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span>
              </div>
              <div v-if="hasScriptEditor && inWorkflow" v-show="scriptSettings">
                <slot name="workflow-settings" :confirm-discard="confirmDiscard" />
              </div>

              <form v-show="!hasScriptEditor || !scriptSettings" ref="configurationForm" class="rounded-xl border border-white/[.08] bg-well p-4" @submit.prevent>
                <p v-if="!hasScriptEditor" class="mb-3 text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('configuration') }}</p>
                <PluginPanel v-if="definition?.panels?.setup" :key="kind + (device?.id || '')" :url="definition.panels.setup"
                  :kind="kind" mode="setup" :device="device" :options="options" @draft="options = $event" @valid="validPanel = $event" />
                <PluginFields v-else-if="hasSetupFields" v-model="options" :schema="schema" :editor-rows="hasScriptEditor ? 20 : undefined">
                  <template v-if="isAi" #credential_id="{ value, setValue }">
                    <CredentialPicker :label="$t('apiKey')" :model-value="value"
                      :placeholder="$t(options.provider === 'local' ? 'aiNoApiKey' : 'aiSelectApiKey')"
                      :empty-label="$t('aiClearApiKey')" @update:model-value="setValue($event)" />
                  </template>
                  <template v-if="isAi" #model="{ value, setValue }">
                    <AiModelPicker :model-value="value" :provider="options.provider" :credential-id="options.credential_id || ''"
                      :base-url="options.base_url || ''" @update:model-value="setValue($event)" />
                  </template>
                </PluginFields>
                <p v-else class="text-sm text-slate-400">{{ $t('pluginNoSettings') }}</p>
                <p v-if="hasScriptEditor && runtimeStatus[options.runtime]" class="text-xs text-slate-400">
                  {{ $t('runtimeStatus.' + runtimeStatus[options.runtime]) }}
                  <NuxtLink to="/diagnostics" class="ml-2 underline">{{ $t('diagnostics') }}</NuxtLink>
                </p>
              </form>

              <div v-if="!hasScriptEditor && !(isAi && inWorkflow) && !definition?.panels?.setup && definition?.preview" class="flex flex-wrap items-center gap-3">
                <button class="rounded-xl border border-white/10 px-4 py-2.5 text-xs font-semibold text-slate-200 hover:border-emerald-300/30 hover:text-emerald-200 disabled:opacity-40" :disabled="previewLoading" @click="testSource">
                  {{ previewLoading ? $t('reading') : $t(isAi ? 'runPreview' : 'readASample') }}
                </button>
                <span class="text-[11px] text-slate-500">{{ $t(isAi ? 'aiPreviewHint' : 'readsTheRealValueNowWithoutSaving') }}</span>
              </div>
            </section>

            <section v-if="hasScriptEditor" :aria-label="$t('output')" :aria-busy="previewLoading"
              class="min-w-0 space-y-3 rounded-xl border border-white/10 bg-well p-4">
              <h3 class="text-sm font-semibold">{{ $t('output') }}</h3>
              <p v-if="previewLoading" class="text-xs text-slate-400">{{ $t('running2') }}</p>
              <p v-else-if="previewError" role="alert" class="wrap-anywhere text-xs text-rose-200">{{ previewError }}</p>
              <ResultValue v-else-if="genericPreview" :value="genericPorts" />
              <p v-else class="text-xs text-slate-400">{{ $t('noPreviewOutput') }}</p>
            </section>
            <div v-else-if="inWorkflow" class="min-w-0 space-y-3">
              <slot name="workflow-inputs" />
              <slot name="workflow-settings" :confirm-discard="confirmDiscard" />
            </div>
            <section v-else-if="!hasScriptEditor" class="rounded-xl border border-white/[.08] bg-well p-4">
              <p class="text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('portsThisSourcePublishes') }}</p>

              <div v-if="Object.keys(genericPorts).length" class="mt-3 grid gap-2">
                <div v-for="(value, key) in genericPorts" :key="key" class="min-w-0 rounded-lg border border-white/[.07] bg-inset/25 px-3 py-2">
                  <div class="flex items-start justify-between gap-3">
                    <p class="min-w-0 wrap-anywhere font-mono text-[11px] font-semibold text-emerald-100">{{ key }}</p>
                    <span class="shrink-0 rounded bg-white/[.06] px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-slate-400">
                      {{ portType(String(key), value) }}
                    </span>
                  </div>
                  <ResultValue v-if="isAi" class="mt-2" :value="value" />
                  <p v-else class="mt-0.5 break-all font-mono text-[10px] text-slate-400">{{ portPreview(value) }}</p>
                </div>
              </div>

              <div v-else-if="declaredOutputs.length" class="mt-3 grid gap-2">
                <div v-for="port in declaredOutputs" :key="port.name" class="flex items-center justify-between gap-3 rounded-lg border border-white/[.06] bg-inset/15 px-3 py-2">
                  <p class="font-mono text-[11px] text-slate-300">{{ port.name }}</p>
                  <span class="text-[9px] uppercase tracking-wider text-slate-500">{{ port.type }}{{ port.unit ? ` · ${port.unit}` : '' }}</span>
                </div>
                <p v-if="!isAi" class="mt-1 text-[10px] text-slate-500">{{ $t('readASampleToSeeTheLive') }}</p>
              </div>

              <p v-else class="mt-3 text-xs text-slate-500">{{ $t('thisSourceDeclaresNoOutputs') }}</p>
            </section>
          </div>
        </template>
      </div>

      <footer class="flex shrink-0 flex-wrap items-center justify-between gap-3 border-t border-white/[.08] p-3 sm:p-5">
        <slot name="footer-start" :confirm-discard="confirmDiscard" :busy="busy || previewLoading" />
        <p class="text-[11px] text-slate-500">
          <span v-if="advanceHint" class="text-amber-200/80">{{ advanceHint }}</span>
          <span v-else-if="dirty" class="rounded-full bg-amber-300/10 px-2 py-1 text-amber-200">{{ $t('unsavedChanges') }}</span>
        </p>
        <div class="ml-auto flex flex-wrap items-center justify-end gap-2">
          <button class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-300 hover:border-white/20" @click="requestClose">{{ $t('cancel') }}</button>
          <slot name="footer-actions" :save-source="saveForDraft" :source-dirty="dirty"
            :can-save="!busy && !previewLoading && (!dirty || canSave)" />
          <button
            v-if="isHttp && step > 1"
            class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-300 hover:border-white/20"
            @click="previousStep"
          >{{ $t('back2') }}</button>
          <button v-if="inWorkflow && !isLastStep" type="button"
            class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-200 hover:border-emerald-300/30 disabled:opacity-40"
            :disabled="testDisabled || busy || previewLoading || (dirty && !canSave)"
            @click="dirty ? save() : emit('test')">{{ dirty ? $t('saveSourceAndContinueToTest') : $t('continueToTest') }}</button>
          <!-- One primary action that walks the flow. It only writes on the last
               step, so a half-configured source can never be saved by accident. -->
          <button
            class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
            :disabled="busy || previewLoading || (inWorkflow && isLastStep ? testDisabled || (dirty && !canSave) : !canAdvance)"
            @click="nextStep"
          >{{ busy ? $t('saving2') : previewLoading ? $t('requesting') : !isLastStep ? nextLabel
            : inWorkflow ? (dirty ? $t('saveSourceAndContinueToTest') : $t('continueToTest'))
            : device ? $t('saveChanges') : $t('createSource') }}</button>
        </div>
      </footer>
  </AppModal>
</template>
