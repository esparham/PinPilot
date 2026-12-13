<script setup lang="ts">
import { AppModal } from '#components'
import { bindingValue, type Binding, type FieldChoice } from '~/utils/workflow'
import { deviceNameTaken, usePinpilot, type Device, type FieldMapping, type PreviewResult } from '~/composables/usePinpilot'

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
  initialName?: string
  kindDescription: string
  definition?: any
  workflowSource?: boolean
  copyFrom?: Device
  sharedSource?: boolean
  embedded?: boolean
  disabled?: boolean
  workflowOutput?: Record<string, any>
  actionFields?: any[]
  actionInputs?: Record<string, any>
  inputErrors?: Record<string, string>
  bindingChoices?: FieldChoice[]
  picked?: Binding | null
  bindingLabel?: (binding: Binding) => string | undefined
  resolveSample?: (binding: Binding) => unknown
  canRun?: boolean
}>()
const emit = defineEmits<{ close: []; saved: [deviceId: string]; settingsPending: [boolean]; input: [name: string, value: any]; run: [] }>()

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
const fieldByName = computed(() => Object.fromEntries((props.actionFields ?? []).map(field => [field.name, field])))
const actionPrompt = computed(() => isAi.value ? fieldByName.value.prompt : undefined)
const otherActionFields = computed(() => (props.actionFields ?? []).filter(field => !(isAi.value && field.name === 'prompt')))
function actionBinding(field: any) {
  const scriptInput = props.kind === 'script_source' && field.name === 'input'
  return {
    field: scriptInput ? { ...field, label: t('scriptInput'), help: t('scriptInputHelp') } : field,
    preferObject: scriptInput,
    modelValue: props.actionInputs?.[field.name],
    choices: field.literalOnly ? [] : props.bindingChoices ?? [],
    picked: field.literalOnly ? null : props.picked,
    bindingLabel: props.bindingLabel,
    error: props.inputErrors?.[field.name],
    clearable: field.required === false,
    resolveSample: props.resolveSample,
  }
}
function actionText(name: string, fallback: string) {
  return props.actionInputs?.[name] ?? fallback
}
function reviewRequestValue(name: 'url' | 'method') {
  const input = props.actionInputs?.[name]
  if (!bindingValue(input)) return input ?? options.value[name]
  return props.resolveSample?.(input)
    ?? props.bindingLabel?.(input)
    ?? t('fromAStep')
}
function textInput(name: string, value: string) {
  emit('input', name, value === '' ? undefined : value)
}
const workflowBodyFormat = ref<'json' | 'text'>()
const bodyFormat = computed(() => workflowBodyFormat.value
  ?? (typeof props.actionInputs?.body === 'string' || (props.actionInputs?.body === undefined && options.value.body_format === 'text') ? 'text' : 'json'))
function bodyText() {
  const value = props.actionInputs?.body === undefined ? savedRequestValue('body') : props.actionInputs.body
  if (value === undefined) return ''
  return bodyFormat.value === 'text' && typeof value === 'string' ? value : JSON.stringify(value, null, 2)
}
function setBody(input: HTMLTextAreaElement) {
  input.setCustomValidity('')
  if (bodyFormat.value === 'text') {
    textInput('body', input.value)
    return
  }
  try { emit('input', 'body', input.value.trim() ? JSON.parse(input.value) : undefined) }
  catch {
    input.setCustomValidity(t('enterValidJson'))
    input.reportValidity()
  }
}
function savedRequestValue(name: string) {
  const values = options.value
  const raw = name === 'body' ? values.body_json : values[name + '_json']
  if (typeof raw !== 'string' || (name === 'body' && values.body_format === 'text')) return raw
  try { return JSON.parse(raw) }
  catch { return undefined }
}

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
const busy = ref(false)
const message = ref('')
const messageLevel = ref<'ok' | 'error'>('ok')

const name = ref(props.device?.name || props.initialName || props.kindName)
const pinCount = computed(() => props.workflowSource && !props.device ? props.definition?.pins ?? 0 : 0)
const fixedPins = computed<number[] | undefined>(() => props.definition?.pin_constraints?.fixed_bcm)
const pins = ref<number[]>(fixedPins.value?.slice() ?? [])
const validPins = computed(() => !pinCount.value || (pins.value.length === pinCount.value
  && Array.from(pins.value).every(pin => Number.isInteger(pin) && pin >= 0)
  && new Set(pins.value).size === pinCount.value))
const options = ref<Record<string, any>>(initialOptions(props.device))
const fields = ref<FieldMapping[]>(normaliseFields(options.value.fields))

const preview = ref<PreviewResult | null>(null)
let testingWorkflowRequest = false
function useWorkflowResponse() {
  const result = props.workflowOutput?.result
  preview.value = result && Object.hasOwn(result, 'response_body') ? {
    status_code: result.status_code, ok: result.ok, content_type: '',
    data: result.response_body, paths: [], ports: props.workflowOutput?.state?.ports,
  } : null
  if (preview.value?.ok && testingWorkflowRequest && !props.sharedSource) step.value = 2
  testingWorkflowRequest = false
}
watch(() => props.workflowOutput, () => {
  if (props.embedded && isHttp.value) useWorkflowResponse()
}, { immediate: true })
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
function initialOptions(device?: Device) {
  const saved = device ?? props.copyFrom
  const initial = { ...defaultsFromSchema(), ...(props.workflowSource && isHttp.value ? { url: '' } : {}),
    ...JSON.parse(JSON.stringify(saved?.options ?? {})) }
  for (const key of props.copyFrom?.configured_secret_options ?? []) delete initial[key]
  return initial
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

const canTest = computed(() => isHttp.value ? Boolean(options.value.url?.trim()) : true)
const hasRequestUrl = computed(() => {
  const url = props.actionInputs?.url
  return bindingValue(url) || canTest.value || !String(options.value.url || '').trim()
})
const duplicateName = computed(() => deviceNameTaken(store.devices, name.value, props.device?.id))
const canSave = computed(() => validPanel.value && validPins.value && !duplicateName.value && Boolean(name.value.trim())
  && (!isHttp.value || (hasRequestUrl.value && !transformPending.value && !invalidTransformNames.value)))

/* ------------------------------------------------------------ step navigation */

/** The HTTP flow has three steps; every other plugin is configured in one. */
const lastStep = computed(() => (isHttp.value ? 3 : 1))
const isLastStep = computed(() => step.value >= lastStep.value)

/**
 * Whether the current step is complete enough to move on.
 */
const canAdvance = computed(() => {
  if (!isHttp.value) return canSave.value
  if (step.value === 1) return !duplicateName.value && Boolean(name.value.trim()) && hasRequestUrl.value
  if (step.value === 2) {
    return !transformPending.value && !invalidTransformNames.value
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
  }
  return ''
})

async function nextStep() {
  if (!canAdvance.value) return
  // A non-HTTP plugin has a single step, so the primary button saves directly.
  // Without this guard it fell into the HTTP branch below and ran an HTTP
  // request against a source that has no URL.
  if (!isHttp.value) {
    await save()
    return
  }
  if (step.value === 1) {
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

watch([dirty, busy], () => {
  if (props.embedded) emit('settingsPending', dirty.value || busy.value)
})
onBeforeUnmount(() => {
  if (props.embedded) emit('settingsPending', false)
})

function snapshot() {
  return JSON.stringify({ name: name.value, options: options.value, fields: fields.value, pins: pins.value })
}

watch([name, options, fields, pins], () => {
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
  name.value = device?.name || props.initialName || props.kindName
  pins.value = fixedPins.value?.slice() ?? []
  validPanel.value = true
  options.value = initialOptions(device)
  fields.value = normaliseFields(options.value.fields)
  if (props.embedded && isHttp.value) useWorkflowResponse()
  else preview.value = null
  genericPreview.value = null
  transformPorts.value = {}
  transformPending.value = false
  invalidTransformNames.value = false
  previewError.value = ''
  previewLoading.value = false
  dirty.value = false
  initialSnapshot.value = snapshot()
}

watch([() => props.kind, () => props.device?.id], ([kind, id], [oldKind, oldId]) => {
  if (props.embedded && kind === oldKind && !oldId && id) return
  resetFor(props.device)
})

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

function testWorkflowRequest() {
  testingWorkflowRequest = true
  emit('run')
}

async function testRequest() {
  previewLoading.value = true
  previewError.value = ''
  message.value = ''
  try {
    preview.value = await store.previewHttpSource({ ...options.value, js_transform: '', fields: fields.value }, (props.device ?? props.copyFrom)?.id)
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
/** Read one live sample from any non-HTTP source plugin. */
async function testSource() {
  if (!await validateConfiguration()) return
  previewLoading.value = true
  previewError.value = ''
  if (hasScriptEditor.value) genericPreview.value = null
  try {
    const result = await $fetch<{ preview: Record<string, any> }>('/api/plugin-packages/preview/' + props.kind, {
      method: 'POST', body: { options: options.value, instance_id: (props.device ?? props.copyFrom)?.id },
    })
    genericPreview.value = result.preview || {}
    if (!hasScriptEditor.value) {
      const count = Object.keys(genericPreview.value).length
      message.value = t('portsRead', { source: props.kindName }, count)
      messageLevel.value = 'ok'
    }
  } catch (error: any) {
    previewError.value = error?.data?.detail || error?.message || t('couldNotReadThisSource')
    genericPreview.value = null
  } finally {
    previewLoading.value = false
  }
}

async function validateConfiguration() {
  const form = configurationForm.value
  if (!form || form.checkValidity()) return true
  await nextTick()
  return form.reportValidity()
}

async function save() {
  if (props.sharedSource || busy.value || !canSave.value) return false
  busy.value = true
  try {
    if (!await validateConfiguration()) return false
    const payload = {
      name: name.value.trim(),
      kind: props.kind,
      pins: props.device?.pins ?? (props.device?.pin != null ? [props.device.pin] : pinCount.value ? pins.value : undefined),
      workflow_only: props.workflowSource,
      copy_source_id: props.copyFrom?.id,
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
    if (!props.embedded) emit('close')
    return true
  } catch (error: any) {
    message.value = error?.data?.detail || error?.message || t('couldNotSaveThisSource')
    messageLevel.value = 'error'
    return false
  } finally {
    busy.value = false
  }
}

defineExpose({ save, canSave, saving: busy })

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
  <component :is="embedded ? 'fieldset' : AppModal" :disabled="embedded ? disabled : undefined" :aria-labelledby="embedded ? undefined : 'source-builder-title'"
    :dismiss-on-backdrop="embedded ? undefined : true" @dismiss="requestClose"
    class="@container/source min-w-0"
    :class="embedded ? 'space-y-4' : ['flex w-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl',
      hasScriptEditor ? 'h-[calc(100dvh-1.5rem)] max-w-[96rem]' : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-5xl']">
      <header v-if="!embedded" class="flex shrink-0 items-start justify-between gap-4 border-b border-white/[.08] p-4 sm:p-5">
        <div class="min-w-0">
          <p class="eyebrow">{{ $t(workflowSource ? 'createSourceForWorkflow' : device ? 'editDataSource' : 'newDataSource') }}</p>
          <h2 id="source-builder-title" data-modal-focus tabindex="-1" class="mt-1 break-words text-xl font-semibold focus:outline-none">{{ kindName }}</h2>
          <p class="mt-1 max-w-2xl text-xs leading-relaxed text-slate-400">
            {{ kindDescription }}
          </p>
        </div>
        <div class="flex shrink-0 items-center gap-2">
          <button class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5" :aria-label="$t('close')" @click="requestClose">×</button>
        </div>
      </header>

      <!-- HTTP: the three-step flow, because it has three real concerns -->
      <div v-if="isHttp && !sharedSource" class="flex shrink-0 flex-wrap items-center gap-1 border-b border-white/[.08]"
        :class="embedded ? 'pb-3' : 'px-3 py-3 sm:px-5'">
        <button
          v-for="item in httpSteps" :key="item.id"
          class="flex items-center gap-1.5 rounded-xl px-2 py-2 text-left text-xs transition disabled:cursor-not-allowed disabled:opacity-40 @min-[24rem]/source:px-3"
          :class="step === item.id ? 'bg-emerald-300/10 font-semibold text-emerald-200 ring-1 ring-inset ring-emerald-300/20' : 'text-slate-400 hover:bg-white/[.04]'"
          :disabled="item.id > step && !canAdvance"
          :title="item.id > step && !canAdvance ? advanceHint : item.hint"
          @click="step = item.id"
        >
          <span class="grid size-5 place-items-center rounded-md text-[10px]" :class="step === item.id ? 'bg-emerald-300 text-slate-950' : 'bg-white/10'">{{ item.id }}</span>
          <span>{{ item.label }}</span>
        </button>
      </div>

      <div class="min-h-0 min-w-0 space-y-5" :class="{ 'flex-1 overflow-y-auto overscroll-contain p-3 sm:p-5': !embedded }">
        <p v-if="message" class="rounded-xl border px-4 py-3 text-xs" :class="messageLevel === 'ok' ? 'border-emerald-300/20 bg-emerald-300/[.05] text-emerald-200' : 'border-rose-400/20 bg-rose-400/[.05] text-rose-200'">
          {{ message }}
        </p>
        <p v-if="previewError && !hasScriptEditor" class="rounded-xl border border-rose-400/20 bg-rose-400/[.05] px-4 py-3 text-xs text-rose-200">{{ previewError }}</p>

        <!-- ================= HTTP flow ================= -->
        <template v-if="isHttp">
          <div v-if="step === 1" class="space-y-4">
            <HttpRequestLayout v-model:method="options.method" v-model:auth="options.auth_type" :hide-authentication="sharedSource">
              <template v-if="!sharedSource" #source>
                <div class="grid gap-1.5">
                  <label class="field-label" for="src-name">{{ $t('sourceName') }}</label>
                  <input id="src-name" v-model="name" maxlength="100" :aria-invalid="duplicateName || undefined" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40" :placeholder="kindName">
                  <span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span>
                </div>
              </template>
              <template v-if="fieldByName.method" #method>
                <WorkflowValue native v-bind="actionBinding(fieldByName.method)" @update:model-value="emit('input', 'method', $event)">
                  <template #fixed>
                    <div class="grid gap-1.5">
                      <span class="field-label">{{ $t('method') }}</span>
                      <AppSelect :label="$t('method')" :model-value="actionText('method', options.method || 'GET')"
                        :options="fieldByName.method.options" @update:model-value="textInput('method', $event)" />
                    </div>
                  </template>
                </WorkflowValue>
              </template>
              <template #url>
                <WorkflowValue v-if="fieldByName.url" native v-bind="actionBinding(fieldByName.url)" @update:model-value="emit('input', 'url', $event)">
                  <template #fixed>
                    <div class="grid gap-1.5">
                      <label class="field-label" for="src-url">{{ $t('requestUrl') }}</label>
                      <input id="src-url" :value="actionText('url', options.url || '')" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200"
                        placeholder="https://api.example.com/data" @input="textInput('url', ($event.target as HTMLInputElement).value)">
                    </div>
                  </template>
                </WorkflowValue>
                <div v-else-if="!sharedSource" class="grid gap-1.5">
                  <label class="field-label" for="src-url">{{ $t('requestUrl') }}</label>
                  <input id="src-url" v-model="options.url" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 font-mono text-xs text-slate-200 outline-none focus:border-emerald-300/40" placeholder="https://api.example.com/data">
                  <p v-if="workflowOnly" class="text-xs text-slate-400">{{ $t('workflowRequestUrlHint') }}</p>
                </div>
              </template>
              <template #credentials>
                <CredentialPicker v-if="!sharedSource && ['bearer', 'basic', 'api_key'].includes(options.auth_type)"
                  :model-value="options.credential_id" :empty-label="$t('enterSecretForThisSource')"
                  @update:model-value="setHttpCredential" />
                <div v-if="!sharedSource && options.auth_type === 'bearer' && !options.credential_id" class="grid gap-1.5">
                  <label class="field-label" for="src-token">{{ $t('bearerToken') }}</label>
                  <input id="src-token" v-model="options.token" type="password" autocomplete="off" class="field-control" :placeholder="$t('token')">
                </div>
                <div v-else-if="!sharedSource && options.auth_type === 'basic'" class="grid grid-cols-1 gap-3 @min-[30rem]/source:grid-cols-2">
                  <label class="field-label" for="src-user">{{ $t('username') }}<input id="src-user" v-model="options.username" autocomplete="off" class="field-control"></label>
                  <label v-if="!options.credential_id" class="field-label" for="src-password">{{ $t('password') }}<input id="src-password" v-model="options.password" type="password" autocomplete="off" class="field-control"></label>
                </div>
                <div v-else-if="!sharedSource && options.auth_type === 'api_key'" class="grid grid-cols-1 gap-3 @min-[30rem]/source:grid-cols-2">
                  <label class="field-label" for="src-key-name">{{ $t('headerName') }}<input id="src-key-name" v-model="options.api_key_name" class="field-control" placeholder="X-API-Key"></label>
                  <label v-if="!options.credential_id" class="field-label" for="src-key-value">{{ $t('apiKey') }}<input id="src-key-value" v-model="options.api_key_value" type="password" autocomplete="off" class="field-control"></label>
                </div>
                <WorkflowValue v-if="fieldByName.bearer_token && (bindingChoices?.length || actionInputs?.bearer_token !== undefined)" native v-bind="actionBinding(fieldByName.bearer_token)"
                  @update:model-value="emit('input', 'bearer_token', $event)" />
              </template>
              <template #advanced>
                <details class="rounded-xl border border-white/[.08] bg-inset/10 p-3">
                  <summary class="cursor-pointer text-xs font-medium text-slate-300">{{ $t('headersQueryBodyAndTimeout') }}</summary>
                  <div class="mt-3 grid grid-cols-1 items-start gap-3 @min-[36rem]/source:grid-cols-2">
                    <label v-if="!sharedSource" class="field-label @min-[36rem]/source:col-span-2">{{ $t('timeoutSeconds') }}<input v-model.number="options.timeout_seconds" type="number" min="1" max="60" class="field-control max-w-40"></label>
                    <template v-if="fieldByName.headers">
                      <WorkflowValue v-for="key in ['headers', 'query']" :key="key" native
                        v-bind="actionBinding({ ...fieldByName[key], default: savedRequestValue(key) })"
                        @update:model-value="emit('input', key, $event)" />
                      <WorkflowValue v-if="fieldByName.body" native v-bind="actionBinding(fieldByName.body)" class="@min-[36rem]/source:col-span-2"
                        @update:model-value="emit('input', 'body', $event)">
                        <template #fixed>
                          <div class="space-y-2">
                            <label class="field-label">{{ $t('bodyFormat') }}
                              <AppSelect :model-value="bodyFormat"
                                :options="[{ value: 'json', label: 'JSON' }, { value: 'text', label: 'Plain text' }]"
                                @update:model-value="workflowBodyFormat = $event as 'json' | 'text'" />
                            </label>
                            <label class="field-label">{{ $t('requestBody') }}
                              <textarea :value="bodyText()" rows="3" spellcheck="false" class="field-control font-mono text-xs"
                                @change="setBody($event.target as HTMLTextAreaElement)" />
                            </label>
                          </div>
                        </template>
                      </WorkflowValue>
                    </template>
                    <template v-else-if="!sharedSource">
                      <label class="field-label">{{ $t('headersJson') }}<textarea v-model="options.headers_json" rows="3" spellcheck="false" class="field-control font-mono text-xs" /></label>
                      <label class="field-label">{{ $t('queryParametersJson') }}<textarea v-model="options.query_json" rows="3" spellcheck="false" class="field-control font-mono text-xs" /></label>
                      <div class="space-y-2 @min-[36rem]/source:col-span-2">
                        <label class="field-label">{{ $t('bodyFormat') }}
                          <AppSelect :model-value="options.body_format || 'json'"
                            :options="[{ value: 'json', label: 'JSON' }, { value: 'text', label: 'Plain text' }]"
                            @change="options.body_format = $event" />
                        </label>
                        <label v-if="options.body_format === 'text' || !['GET', 'HEAD'].includes(options.method || 'GET')" class="field-label">
                          {{ $t('requestBody') }}<textarea v-model="options.body_json" rows="3" spellcheck="false" class="field-control font-mono text-xs" />
                        </label>
                      </div>
                    </template>
                  </div>
                </details>
              </template>
            </HttpRequestLayout>
            <div v-if="!embedded" class="flex flex-wrap items-center gap-3 pt-1">
              <button class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40" :disabled="!canTest || previewLoading" @click="testRequest">
                {{ previewLoading ? $t('calling') : $t('testRequest') }}
              </button>
              <p v-if="preview && !preview.ok" role="status" class="text-xs text-rose-200">HTTP {{ preview.status_code }}</p>
              <span class="text-[11px] text-slate-500">{{ $t('runsTheRealRequestSoYouCan') }}</span>
            </div>
            <button v-if="embedded" type="button" class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
              :disabled="disabled || !canRun || !(canTest || actionInputs?.url) || (device ? dirty : !canSave) || busy" @click="testWorkflowRequest">{{ $t('testRequest') }}</button>
          </div>

          <div v-if="step === 2" class="space-y-4">
            <div v-if="!preview && embedded" class="space-y-3">
              <p class="text-xs text-slate-400">{{ $t('workflowMappingSample') }}</p>
              <FieldMapper v-model="fields" :samples="{}" :errors="{}" />
            </div>
            <div v-else-if="!preview" class="empty-state">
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
                <button v-if="!embedded" class="text-xs font-semibold text-emerald-300 hover:text-emerald-200" :disabled="previewLoading" @click="testRequest">{{ $t('refresh') }}</button>
              </div>

              <div class="grid grid-cols-1 items-start gap-4 @min-[47rem]/source:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
                <section class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3">
                  <p class="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('responseTreeClickAValueToMap') }}</p>
                  <div class="scrollable-preview max-h-[26rem] overflow-auto pr-1">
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
                <pre class="scrollable-preview mt-2 max-h-72 overflow-auto rounded-lg bg-inset/30 p-3 text-[10px] leading-5 text-slate-300">{{ JSON.stringify(preview.data, null, 2) }}</pre>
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
              <div class="mt-3 grid grid-cols-1 gap-2 @min-[27rem]/source:grid-cols-2 @min-[47rem]/source:grid-cols-3">
                <div v-for="(value, key) in publishedPorts" :key="key" class="rounded-lg border border-white/[.07] bg-inset/25 px-3 py-2">
                  <p class="wrap-anywhere font-mono text-[11px] font-semibold text-emerald-100">{{ key }}</p>
                  <p class="mt-0.5 break-all font-mono text-[10px] text-slate-400">{{ portPreview(value) }}</p>
                  <p v-if="transformPorts[key] !== undefined" class="mt-1 text-[9px] uppercase tracking-wider text-violet-300/70">{{ $t('fromJavascript') }}</p>
                </div>
              </div>
              <p v-if="!publishedCount" class="mt-2 text-xs text-amber-200/80">{{ $t('noPortsMappedYetGoBackTo') }}</p>
            </section>

            <section class="rounded-xl border border-white/[.08] bg-well p-4">
              <p class="text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('summary') }}</p>
              <dl class="mt-3 grid grid-cols-1 gap-2 text-xs @min-[35rem]/source:grid-cols-2">
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('name2') }}</dt><dd class="min-w-0 wrap-anywhere text-slate-200">{{ name || '—' }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">URL</dt><dd class="break-all font-mono text-[11px] text-slate-200">{{ reviewRequestValue('url') || '—' }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('method') }}</dt><dd class="text-slate-200">{{ reviewRequestValue('method') || 'GET' }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('mapped2') }}</dt><dd class="text-slate-200">{{ $t('fieldCount', fields.length) }}</dd></div>
                <div class="flex gap-2"><dt class="w-24 shrink-0 text-slate-500">{{ $t('transform') }}</dt><dd class="text-slate-200">{{ options.js_transform?.trim() ? $t('yes') : $t('none') }}</dd></div>
              </dl>
              <p class="mt-3 text-[11px] leading-relaxed text-slate-500">
                {{ $t('sourceReviewHint', [embedded || device ? $t('saveChanges') : $t('createSource'), $t('back')]) }}
              </p>
            </section>
          </div>
        </template>

        <!-- ================= Generic plugin flow ================= -->
        <template v-else-if="sharedSource">
          <WorkflowValue v-for="field in actionFields" :key="field.name" native v-bind="actionBinding(field)"
            @update:model-value="emit('input', field.name, $event)" />
        </template>
        <template v-else>
          <div class="grid min-w-0 items-start gap-4" :class="{ 'xl:grid-cols-2': !embedded }">
            <section class="min-w-0 space-y-4">
              <div class="grid gap-1.5">
                <label class="field-label" for="gen-name">{{ $t('sourceName') }}</label>
                <input id="gen-name" v-model="name" maxlength="100" :aria-invalid="duplicateName || undefined" class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40" :placeholder="kindName">
                <span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span>
              </div>
              <form ref="configurationForm" class="min-w-0 rounded-xl border border-white/[.08] bg-well p-3 @min-[28rem]/source:p-4" @submit.prevent>
                <label v-for="index in pinCount" :key="index" class="field-label mb-3">
                  {{ $t('workflowSourcePin', [index]) }}
                  <input v-model.number="pins[index - 1]" type="number" min="0" step="1" required
                    :disabled="fixedPins?.[index - 1] !== undefined" class="field-control">
                </label>
                <p v-if="!hasScriptEditor" class="mb-3 text-[10px] font-semibold uppercase tracking-wider text-slate-500">{{ $t('configuration') }}</p>
                <PluginPanel v-if="definition?.panels?.setup" :key="kind + (device?.id || '')" :url="definition.panels.setup"
                  :kind="kind" mode="setup" :device="device" :options="options" @draft="options = $event" @valid="validPanel = $event" />
                <PluginFields v-else-if="hasSetupFields" v-model="options" :schema="schema" :editor-rows="hasScriptEditor ? 20 : undefined">
                  <template v-if="isAi" #credential_id="{ value, setValue }">
                    <CredentialPicker :label="$t('apiKey')" :model-value="value"
                      :placeholder="$t(options.provider === 'local' ? 'aiNoApiKey' : 'aiSelectApiKey')"
                      :empty-label="$t('aiClearApiKey')" @update:model-value="setValue($event)" />
                  </template>
                  <template v-if="actionPrompt" #prompt>
                    <WorkflowValue native v-bind="actionBinding(actionPrompt)" @update:model-value="emit('input', 'prompt', $event)">
                      <template #fixed>
                        <label class="field-label">{{ $t('aiStepPrompt') }}
                          <textarea :value="actionText('prompt', options.prompt || '')" rows="5" class="field-control resize-y font-normal leading-relaxed"
                            @input="textInput('prompt', ($event.target as HTMLTextAreaElement).value)" />
                        </label>
                      </template>
                    </WorkflowValue>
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
                <div v-if="otherActionFields.length" class="mt-4 space-y-3">
                  <WorkflowValue v-for="field in otherActionFields" :key="field.name" native v-bind="actionBinding(field)"
                    @update:model-value="emit('input', field.name, $event)" />
                </div>
              </form>

              <div v-if="!embedded && !definition?.panels?.setup && definition?.preview" class="flex flex-wrap items-center gap-3">
                <button class="rounded-xl border border-white/10 px-4 py-2.5 text-xs font-semibold text-slate-200 hover:border-emerald-300/30 hover:text-emerald-200 disabled:opacity-40" :disabled="previewLoading" @click="testSource">
                  {{ previewLoading ? $t('reading') : $t(isAi ? 'runPreview' : 'readASample') }}
                </button>
                <span class="text-[11px] text-slate-500">{{ $t(isAi ? 'aiPreviewHint' : 'readsTheRealValueNowWithoutSaving') }}</span>
              </div>
            </section>

            <section v-if="!embedded && hasScriptEditor" :aria-label="$t('output')" :aria-busy="previewLoading"
              class="min-w-0 space-y-3 rounded-xl border border-white/10 bg-well p-4">
              <h3 class="text-sm font-semibold">{{ $t('output') }}</h3>
              <p v-if="previewLoading" class="text-xs text-slate-400">{{ $t('running2') }}</p>
              <p v-else-if="previewError" role="alert" class="wrap-anywhere text-xs text-rose-200">{{ previewError }}</p>
              <ResultValue v-else-if="genericPreview" :value="genericPorts" />
              <p v-else class="text-xs text-slate-400">{{ $t('noPreviewOutput') }}</p>
            </section>
            <section v-else-if="!embedded" class="rounded-xl border border-white/[.08] bg-well p-4">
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

      <footer v-if="!embedded || (isHttp && !sharedSource)" class="flex shrink-0 flex-wrap items-center justify-between gap-3 border-t border-white/[.08]"
        :class="embedded ? 'pt-3' : 'p-3 sm:p-5'">
        <p class="text-[11px] text-slate-500">
          <span v-if="advanceHint" class="text-amber-200/80">{{ advanceHint }}</span>
          <span v-else-if="dirty" class="rounded-full bg-amber-300/10 px-2 py-1 text-amber-200">{{ $t('unsavedChanges') }}</span>
        </p>
        <div class="ml-auto flex flex-wrap items-center justify-end gap-2">
          <button v-if="!embedded" class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-300 hover:border-white/20" @click="requestClose">{{ $t('cancel') }}</button>
          <button
            v-if="isHttp && step > 1"
            class="rounded-xl border border-white/10 px-4 py-2.5 text-xs text-slate-300 hover:border-white/20"
            @click="previousStep"
          >{{ $t('back2') }}</button>
          <!-- One primary action that walks the flow. It only writes on the last
               step, so a half-configured source can never be saved by accident. -->
          <button
            v-if="!embedded || !isLastStep"
            class="rounded-xl bg-emerald-300 px-4 py-2.5 text-xs font-semibold text-slate-950 disabled:opacity-40"
            :disabled="busy || previewLoading || !canAdvance"
            @click="nextStep"
          >{{ busy ? $t('saving2') : previewLoading ? $t('requesting') : !isLastStep ? nextLabel
            : device ? $t('saveChanges') : $t('createSource') }}</button>
        </div>
      </footer>
  </component>
</template>
