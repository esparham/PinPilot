<script setup lang="ts">
import { definitionFor, deviceNameTaken, usesDataSourcesPage, numericDevicePorts, publishedSourcePorts, usePinpilot, type Device, type DeviceDefinition } from '~/composables/usePinpilot'
import { bindingFor, bindingKey, bindingValue, isManualTrigger, pathLabel, readDraggedOutput, usesSharedValue, useWorkflowLabels, workflowIcon, workflowOutputDragType, type Binding, type ConditionMode, type FieldChoice, type OutputPath,
  type Route, type StepKind, type StepRun, type Workflow, type WorkflowDraft, type WorkflowRun, type WorkflowStep } from '~/utils/workflow'

const { locale, t } = useI18n()
const { branchLabel, branchOptions, stepLabel, runStatusLabel } = useWorkflowLabels()

const store = usePinpilot()
const workflows = toRef(store, 'workflows')
const workflowSearch = ref('')
const visibleWorkflows = computed(() => {
  const query = workflowSearch.value.trim().toLocaleLowerCase(locale.value)
  return workflows.value.filter(item => item.draft.name.toLocaleLowerCase(locale.value).includes(query))
})
const route = useRoute()
const router = useRouter()
const current = ref<Workflow | null>(null)
const testProgress = ref<{ workflowId: string; id: string }>()
const stepProgress = computed(() => {
  const steps = new Map<string, 'running' | 'finished'>()
  const workflowId = current.value?.id
  if (!workflowId) return steps
  for (const event of Object.values(store.workflowStepProgress)) {
    const matchesTest = testProgress.value?.workflowId === workflowId && event.progress_id === testProgress.value.id
    if (event.workflow_id !== workflowId && !matchesTest) continue
    if (event.running || !steps.has(event.step_id)) steps.set(event.step_id, event.running ? 'running' : 'finished')
  }
  return steps
})
const draft = ref<WorkflowDraft | null>(null)
const selectedId = ref('')
const addAt = ref<{ parent: string; before?: string; gap?: string } | null>(null)
const pickerSearch = ref('')
const pickerCategoryId = ref('')
const newRoute = ref<Route>('true')
type Stage = 'trigger' | 'sample' | 'pick' | 'configure' | 'test' | 'review' | 'runs'
const stage = ref<Stage>('review')
const pendingSource = ref<{ stepId: string; definition: DeviceDefinition; name: string; copyFrom?: Device; originalInputs?: WorkflowStep['inputs']; replacement?: { node: WorkflowStep; routes: Map<string, Route> } }>()
const sourceBuilder = ref<{ save: () => Promise<boolean>; canSave: boolean; saving: boolean }>()
const showSampleEditor = ref(false)
const expandedFields = ref(new Set<string>())
const conditionModes = computed(() => [
  { value: 'comparison', label: t('compareValues') }, { value: 'all', label: t('allRulesMatch') },
  { value: 'any', label: t('anyRuleMatches') }, { value: 'cases', label: t('conditionCases') },
  { value: 'match', label: t('matchOneValue') },
  { value: 'javascript', label: 'JavaScript' },
])
const comparisonOptions = computed(() => [
  { value: 'eq', label: t('equals') }, { value: 'ne', label: t('doesNotEqual') },
  { value: 'gt', label: t('greaterThan') }, { value: 'ge', label: t('atLeast') },
  { value: 'lt', label: t('lessThan') }, { value: 'le', label: t('atMost') },
])
const stageHeading = ref<HTMLHeadingElement | null>(null)
const dialogHeading = ref<HTMLHeadingElement | null>(null)
const pickerOpen = computed(() => stage.value === 'trigger' || stage.value === 'pick')
const workflowDialogOpen = computed(() => !!draft.value && ['sample', 'configure', 'test'].includes(stage.value))
const pickerHeading = ref<HTMLHeadingElement | null>(null)
const pickerInput = ref<HTMLInputElement | null>(null)
const workspace = ref<HTMLElement | null>(null)
let pickerOpener: HTMLElement | null = null
const runLogOpen = ref(false)
const logStep = ref('')
const liveRun = ref<WorkflowRun>()
const showingLiveRun = ref(false)
const displayedResults = computed(() => showingLiveRun.value && liveRun.value ? liveRun.value.steps : results.value)
const inspectionPreviewId = ref('')
const logEntries = computed(() => draft.value?.steps ?? [])
const loggedStep = computed(() => stepMap.value.get(logStep.value)
  ?? selected.value
  ?? logEntries.value.find(step => displayedResults.value[step.id]?.status === 'failed')
  ?? (showingLiveRun.value ? logEntries.value.find(step => inspectsOutput(step) && displayedResults.value[step.id]?.output) : undefined)
  ?? logEntries.value.filter(step => displayedResults.value[step.id]).at(-1)
  ?? logEntries.value[0])
const loggedResult = computed(() => loggedStep.value ? displayedResults.value[loggedStep.value.id] : undefined)
const loggedPreview = computed(() => !!loggedStep.value && !showingLiveRun.value && loggedStep.value.id === inspectionPreviewId.value)
const loggedOutput = computed(() => {
  const step = loggedStep.value
  if (!step || showingLiveRun.value) return loggedResult.value?.output
  return draft.value?.pins[step.id] ?? loggedResult.value?.output ?? sampleOutput(step)
})
const loggedInspection = computed(() => showingLiveRun.value && !loggedOutput.value
  ? undefined : inspectionValue(loggedStep.value, loggedOutput.value))
function logStatus(step: WorkflowStep) {
  const result = displayedResults.value[step.id]
  if (!showingLiveRun.value) {
    if (step.id === inspectionPreviewId.value) return t('resultPreview')
    if (draft.value?.pins[step.id]) return runStatusLabel('pinned')
  }
  return result ? runStatusLabel(result.status) : t('noStepResult')
}
const picked = ref<Binding | null>(null)
const sampleText = ref('')
const fieldName = ref('')
const outputs = ref<Record<string, Record<string, any>>>({})
const results = ref<Record<string, StepRun>>({})
const history = ref<WorkflowRun[]>([])
const revisions = ref<{ revision: number; published_at: number }[]>([])
const selectedRun = ref<WorkflowRun | null>(null)
const replay = ref<{ id: string; inputs: string; fixtures: string; sample: string }>()
const replayResult = ref<WorkflowRun>()
const busy = ref('')
const message = ref('')
const error = ref(false)
const { ask } = useAppConfirm()

const selected = computed(() => draft.value?.steps.find(step => step.id === selectedId.value))
const javascriptCondition = computed(() => selected.value?.kind === 'if' && selected.value.condition_mode === 'javascript')
const transformStep = computed(() => selected.value?.kind === 'transform')
const scriptedStep = computed(() => javascriptCondition.value || transformStep.value)
const groupedCondition = computed(() => selected.value?.kind === 'if' && ['all', 'any'].includes(selected.value.condition_mode || ''))
const caseCondition = computed(() => selected.value?.kind === 'if' && selected.value.condition_mode === 'cases')
const sharedValueCondition = computed(() => usesSharedValue(selected.value))
const comparisonEditor = computed(() => selected.value?.kind === 'if' || selected.value?.kind === 'switch')
const trigger = computed(() => draft.value?.steps.find(step => step.kind === 'trigger'))
const triggerChoice = ref('')
const triggerName = ref('')
const choosingTrigger = ref(true)
const triggerEvent = ref('')
const triggerSettings = ref<Record<string, any>>({})
const thresholdDevice = ref('')
const triggerSourceToCreate = ref<DeviceDefinition>()
const triggerSourceCopy = ref<Device>()
const sampledReading = '__sampled_reading'
const webhookTrigger = '__webhook_received'
const webhookSend = '__webhook_send'
const webhookConnection = ref<{ workflowId: string; url: string; token: string }>()
const webhookDetailsOpen = ref(false)
const webhookOrigin = ref('')
const webhookUrl = computed(() => webhookConnection.value?.workflowId === current.value?.id && webhookConnection.value
  ? webhookConnection.value.url : `${webhookOrigin.value}/api/webhooks/${current.value?.id || ''}`)
const webhookReceipt = computed(() => store.webhookReceipts.find(item => item.workflow_id === current.value?.id))
const canUseWebhookSample = computed(() => trigger.value?.capability === webhookTrigger && !draft.value?.pins[trigger.value.id])
const specialTriggers = ['__schedule', '__threshold', '__mqtt_message', webhookTrigger]
const specialLabels: Record<string, string> = { __schedule: 'scheduledTrigger', __threshold: 'thresholdTrigger', __mqtt_message: 'mqttTrigger', [webhookTrigger]: 'webhookReceived' }
const scheduleUnits = { seconds: 604800, minutes: 10080, hours: 168 }
const scheduleUnit = computed(() => (triggerSettings.value.unit ?? 'minutes') as keyof typeof scheduleUnits)
const scheduleAmount = computed(() => triggerSettings.value.amount ?? triggerSettings.value.minutes)
const weekdays = computed(() => {
  const format = new Intl.DateTimeFormat(locale.value, { weekday: 'long', timeZone: 'UTC' })
  return Array.from({ length: 7 }, (_, index) => ({
    value: String(index),
    label: format.format(Date.UTC(2024, 0, 1 + index)),
  }))
})
const createdDeviceIds = reactive(new Set<string>())
const dirty = computed(() => !!current.value && (createdDeviceIds.size > 0
  || JSON.stringify(current.value.draft) !== JSON.stringify(draft.value)))
const draftIsPublished = computed(() => !!current.value?.published_revision
  && current.value.published_revision === current.value.revision && !dirty.value)
const runResult = computed(() => inspectsOutput(selected.value)
  ? displayedResults.value[selectedId.value] : results.value[selectedId.value])
const stepOutput = computed(() => {
  const id = selectedId.value
  if (showingLiveRun.value && inspectsOutput(selected.value)) return runResult.value?.output
  if (selected.value?.kind === 'trigger') return sampleOutput(selected.value)
  return draft.value?.pins[id] ?? runResult.value?.output ?? outputs.value[id]
})
const stepMap = computed(() => new Map(draft.value?.steps.map(step => [step.id, step]) || []))
const currentDevice = computed(() => store.devices.find(device => device.id === selected.value?.device_id))
const selectedSource = computed(() => pendingSource.value?.stepId === selectedId.value ? pendingSource.value : undefined)
const currentDefinition = computed(() => selectedSource.value?.definition ?? definitionFor(store.board, currentDevice.value))
const currentSource = computed(() => currentDevice.value && usesDataSourcesPage(currentDevice.value, store.board)
  ? currentDevice.value : undefined)
function isSharedSource(source: Device) {
  return !source.workflow_only || workflows.value.some(workflow => workflow.id !== current.value?.id
    && (workflow.draft.steps.some(step => step.device_id === source.id) || workflow.published_device_ids?.includes(source.id)))
}
const sharedSourceSettings = computed(() => !!currentSource.value && !selectedSource.value && isSharedSource(currentSource.value))
function sourceScopeLabel(source: Device) {
  if (!usesDataSourcesPage(source, store.board)) return ''
  return t(isSharedSource(source) ? 'sharedSource' : 'workflowLocalSource')
}
const instanceSettingsPending = ref(false)
const recordReading = '__record_reading'
const recordingReading = computed(() => selected.value?.capability === recordReading)
const usesPluginForm = computed(() => selected.value?.kind === 'action' && !!currentDefinition.value && !recordingReading.value)
const needsSourceSave = computed(() => usesPluginForm.value && (instanceSettingsPending.value || !!selectedSource.value))
const pluginSettingsBlockRun = computed(() => usesPluginForm.value && instanceSettingsPending.value && !selectedSource.value)

function capabilities(step: WorkflowStep | undefined) {
  if (!step) return []
  const device = store.devices.find(item => item.id === step.device_id)
  const definition = definitionFor(store.board, device)
  if (step.kind !== 'trigger') {
    if (pendingSource.value?.stepId === step.id) return sourceActions(pendingSource.value.definition)
    if (step.capability === '__mqtt_publish') return [mqttAction.value]
    if (step.capability === webhookSend) return [webhookAction.value]
    return deviceActions(device)
  }
  const special = step.capability || ''
  if (specialTriggers.includes(special)) {
    const fields = special === '__schedule' ? ['scheduled_at'] : special === '__threshold'
      ? ['value', 'port', 'unit', 'threshold'] : special === webhookTrigger ? [] : ['topic', 'text', 'json', 'retained']
    return [{ name: special, label: t(specialLabels[special]!), payload: fields.map(name => ({ name })) }]
  }
  return definition?.events?.map(event => event.name === sampledReading ? { ...event, label: t('readingReceived') } : event) || []
}
function capability(step: WorkflowStep | undefined): any {
  return capabilities(step).find(item => item.name === step?.capability)
}
const actionOptions = computed(() => capabilities(selected.value).map(choice => ({ value: choice.name, label: choice.label })))
function inspectsOutput(step: WorkflowStep | undefined) {
  return step?.kind === 'show' || (step?.kind === 'action' && !!capability(step)?.inspection_only)
}
function label(step: WorkflowStep) {
  if (isManualTrigger(step)) return step.name || t('manual')
  const sourceName = step.kind === 'trigger' && step.capability === sampledReading
    ? store.devices.find(device => device.id === step.device_id)?.name : undefined
  return step.name || sourceName || capability(step)?.label || (step.kind === 'trigger' ? t('chooseATrigger') : stepLabel(step.kind))
}
function stepIcon(step: WorkflowStep) {
  const device = store.devices.find(item => item.id === step.device_id)
  const definition = pendingSource.value?.stepId === step.id
    ? pendingSource.value.definition : definitionFor(store.board, device)
  return workflowIcon(step.kind, step.capability, definition?.icon)
}
function announce(text: string, failed = false) { message.value = text; error.value = failed }
watch([message, error], ([text, failed], _, onCleanup) => {
  if (!text || failed || workflowDialogOpen.value) return
  const timeout = setTimeout(() => announce(''), 4500)
  onCleanup(() => clearTimeout(timeout))
})
watch(workflowDialogOpen, () => announce(''))
function explain(cause: any): string {
  const detail = cause?.data?.detail
  return typeof detail === 'string' ? detail : Array.isArray(detail)
    ? detail.map(item => item.msg).join('. ') : cause?.message || t('operationFailed')
}
function primaryAncestors(step: WorkflowStep | undefined) {
  const lineage: WorkflowStep[] = []
  let parent = step?.after
  while (parent && !lineage.some(item => item.id === parent)) {
    const node = stepMap.value.get(parent)
    if (!node) break
    lineage.unshift(node)
    parent = node.after
  }
  return lineage
}
function ancestors(step: WorkflowStep | undefined, bindings = false) {
  const visited = new Map<string, Set<string>>()
  function collect(node: WorkflowStep | undefined): Set<string> {
    if (!node) return new Set()
    const cached = visited.get(node.id)
    if (cached) return cached
    const result = new Set<string>()
    visited.set(node.id, result)
    const paths = [node.after, ...(node.merge_from ?? [])].flatMap(id => {
      const parent = id ? stepMap.value.get(id) : undefined
      return parent ? [new Set([...collect(parent), parent.id])] : []
    })
    for (const id of paths.flatMap(path => [...path])) {
      if (!bindings || paths.every(path => path.has(id))) result.add(id)
    }
    return result
  }
  return [...collect(step)].flatMap(id => stepMap.value.get(id) ?? [])
}
function loopScope(step: WorkflowStep | undefined) {
  return [...primaryAncestors(step), step].flatMap(node => node?.route === 'each' ? [node.after] : [])
}
function outputOrigin(step: WorkflowStep) {
  return step.kind === 'wait' ? primaryAncestors(step).findLast(parent => parent.kind !== 'wait') ?? step : step
}
function defaultOutputBinding(step: WorkflowStep) {
  const origin = outputOrigin(step)
  if (!isManualTrigger(origin)) return bindingFor(step.id, [origin.kind === 'trigger' ? 'payload' : 'result'])
}
const predecessors = computed(() => ancestors(selected.value, true))
const previousInputStep = computed(() => {
  const parent = stepMap.value.get(selected.value?.after || '')
  if (selected.value?.kind === 'merge') return
  return parent && parent.kind !== 'gap' && !isManualTrigger(parent) ? parent : undefined
})
const hasGaps = computed(() => draft.value?.steps.some(step => step.kind === 'gap'))
const hasGapOnPath = computed(() => ancestors(selected.value).some(step => step.kind === 'gap'))
function mergeSourceOptions(step: WorkflowStep) {
  const scope = JSON.stringify(loopScope(step))
  return (draft.value?.steps ?? []).filter(source => source.id !== step.id && source.id !== step.after
    && source.kind !== 'gap' && source.kind !== 'trigger'
    && (!branchOptions(source).length || source.kind === 'foreach')
    && JSON.stringify(loopScope(source)) === scope
    && !ancestors(source).some(parent => parent.id === step.id))
}
const invalidMerges = computed(() => new Set((draft.value?.steps ?? []).filter(step => {
  if (step.kind !== 'merge') return false
  const options = mergeSourceOptions(step)
  return !step.merge_from?.length || step.merge_from.some(id => !options.some(source => source.id === id))
}).map(step => step.id)))
const mergeChoices = computed(() => {
  const step = selected.value
  if (step?.kind !== 'merge') return []
  const options = new Set(mergeSourceOptions(step).map(source => source.id))
  const connected = new Set(step.merge_from ?? [])
  return (draft.value?.steps ?? []).filter(source => options.has(source.id) || connected.has(source.id))
    .map(source => {
      const branch = [...primaryAncestors(source), source].flatMap(node => {
        const name = branchLabel(stepMap.value.get(node.after || ''), node.route)
        return name ? [name] : []
      }).at(-1)
      return { id: source.id, label: branch ? `${branch} · ${label(source)}` : label(source),
        available: options.has(source.id), connected: connected.has(source.id) }
    })
})
const mergePrimary = computed(() => stepMap.value.get(selected.value?.after || ''))
function toggleMergeSource(id: string, checked: boolean) {
  const step = selected.value
  if (step?.kind !== 'merge') return
  const sources = step.merge_from ?? []
  step.merge_from = checked ? [...sources, id] : sources.filter(source => source !== id)
  invalidate(step.id)
}
function containsInvalidBinding(value: unknown, allowed: Set<string>): boolean {
  if (bindingValue(value)) return !allowed.has(value.$ref.step)
  return !!value && typeof value === 'object'
    && Object.values(value).some(entry => containsInvalidBinding(entry, allowed))
}
function activeStepInputs(step: WorkflowStep) {
  if (step.kind !== 'if') return Object.entries(step.inputs)
  const grouped = (step.rules ?? []).flatMap(rule => [`${rule.id}_left`, `${rule.id}_right`])
  const cases = (step.cases ?? []).flatMap(item => [`${item.id}_left`, `${item.id}_right`])
  const shared = step.cases?.length ? ['value', ...step.cases.map(item => item.id)] : []
  const inactive = step.condition_mode === 'match' ? [...grouped, ...cases, 'left', 'right', 'data']
    : step.condition_mode === 'cases' ? [...grouped, ...shared, 'left', 'right', 'data']
      : step.condition_mode === 'all' || step.condition_mode === 'any' ? [...cases, ...shared, 'left', 'right', 'data']
        : [...cases, ...shared, ...grouped, ...(step.condition_mode === 'javascript' ? ['left', 'right'] : ['data'])]
  return Object.entries(step.inputs).filter(([key]) => !inactive.includes(key))
}
const invalidBindings = computed(() => {
  const invalid = new Map<string, string[]>()
  for (const step of draft.value?.steps ?? []) {
    if (step.kind === 'trigger' || step.kind === 'gap') continue
    const allowed = new Set(ancestors(step, true).filter(parent => parent.kind !== 'gap').map(parent => parent.id))
    const fields = activeStepInputs(step).filter(([, value]) => containsInvalidBinding(value, allowed)).map(([key]) => key)
    if (fields.length) invalid.set(step.id, fields)
  }
  return invalid
})
const invalidFields = computed(() => invalidBindings.value.get(selectedId.value) ?? [])
const stepInputErrors = computed(() => ({
  ...runResult.value?.input_errors,
  ...Object.fromEntries(invalidFields.value.map(key => [key, t('chooseAFieldFromPreviousStep')])),
}))
const draftTestBlocked = computed(() => hasGaps.value || invalidBindings.value.size > 0 || invalidMerges.value.size > 0)
const nextSteps = computed(() => (draft.value?.steps ?? []).filter(step => step.after === selectedId.value))
const nextStepOptions = computed(() => nextSteps.value.map(step => {
  const branch = branchLabel(selected.value, step.route)
  return { value: step.id, label: branch ? `${branch} · ${label(step)}` : label(step) }
}))
const iterationPath = computed(() => loopScope(selected.value))
const addBranches = computed(() => branchOptions(stepMap.value.get(addAt.value?.parent || '')))
const parentBranches = computed(() => branchOptions(stepMap.value.get(selected.value?.after || '')))

function numericPorts(device?: Device) {
  return numericDevicePorts(store.board, device)
}
function sourceActions(definition?: DeviceDefinition) {
  return (definition?.actions ?? []).filter(action => !action.hidden)
    .map(action => action.name === '__read_state' ? { ...action, label: t('readCurrentState') } : action)
}
function deviceActions(device?: Device) {
  const actions = sourceActions(definitionFor(store.board, device))
  const ports = numericPorts(device)
  return ports.length ? [...actions, {
    name: recordReading, label: t('recordReading'), result: [{ name: 'value', type: 'number' }],
    parameters: [{ name: 'port', label: t('numericPort'), type: 'text', required: true,
      options: ports.map(port => ({ value: port.name, label: port.label || port.name })) }],
  }] : actions
}
const mqttAction = computed(() => ({
  name: '__mqtt_publish', label: t('mqttPublish'), result: [{ name: 'topic', type: 'text' }],
  parameters: [{ name: 'topic', label: t('mqttTopic'), type: 'text', required: true },
    { name: 'payload', label: t('mqttPayload'), type: 'json', raw_text: true, nullable: true, required: true }],
}))
const webhookAction = computed(() => ({
  name: webhookSend, label: t('sendWebhook'), result: [{ name: 'status_code', type: 'integer' }],
  parameters: [
    { name: 'url', label: t('destinationUrl'), type: 'text', required: true, literalOnly: true },
    { name: 'body', label: t('webhookBody'), type: 'json', raw_text: true, nullable: true, bind_entries: true, required: false },
    { name: 'headers', label: t('webhookHeaders'), type: 'object', bind_entries: true, required: false },
    { name: 'credential_id', label: t('savedBearerToken'), type: 'text', saved_credential: true, literalOnly: true, required: false },
  ],
}))
const workflowDevices = computed(() => {
  const used = new Set([
    ...(draft.value?.steps.map(step => step.device_id) ?? []),
    ...(current.value?.draft.steps.map(step => step.device_id) ?? []),
    ...(current.value?.published_device_ids ?? []),
  ])
  return store.devices.filter(device => !device.workflow_only || used.has(device.id) || createdDeviceIds.has(device.id))
})
const numericDevices = computed(() => workflowDevices.value.filter(device => numericPorts(device).length))
const thresholdPorts = computed(() => numericPorts(numericDevices.value.find(device => device.id === thresholdDevice.value)))
const triggerDevices = computed(() => workflowDevices.value.filter(device => definitionFor(store.board, device)?.events?.length))
const chosenTriggerSource = computed(() => workflowDevices.value.find(device => device.id ===
  (triggerChoice.value === '__threshold' ? thresholdDevice.value : triggerChoice.value)
  && usesDataSourcesPage(device, store.board)))
const thresholdSourceTypes = computed(() => (store.board?.devices || []).filter(source =>
  usesDataSourcesPage(source) && source.actions?.some(action => action.sample_interval_ms)
  && source.outputs?.some(port => port.type === 'number' || port.type === 'integer')))
const matchingReadingSourceTypes = computed(() => (store.board?.devices || []).filter(source =>
  source.events?.some(event => event.name === sampledReading)
  && matchesPicker(source.name, source.description, t('readingReceived'), t('newTriggerSource', [source.name]))))
const triggerEvents = computed(() => definitionFor(store.board, triggerDevices.value.find(device => device.id === triggerChoice.value))?.events || [])
const selectedEvent = computed(() => triggerEvents.value.find(event => event.name === triggerEvent.value))
const triggerChoiceLabel = computed(() => {
  const choice = triggerChoice.value
  if (choice === 'manual') return t('manual')
  const specialLabel = specialLabels[choice]
  return specialLabel ? t(specialLabel) : triggerDevices.value.find(device => device.id === choice)?.name
})
const triggerGroups = computed(() => [
  { title: t('manual'), options: [{ value: 'manual', label: t('manual'), detail: '', icon: workflowIcon('trigger', 'manual') }] },
  { title: t('timeAndThresholds'), options: ['__schedule', '__threshold'].map(value => ({ value, label: t(specialLabels[value]!), detail: '', icon: workflowIcon('trigger', value) })) },
  { title: t('integrations'), options: ['__mqtt_message', webhookTrigger].map(value => ({ value, label: t(specialLabels[value]!), detail: '', icon: workflowIcon('trigger', value) })) },
  { title: t('deviceEvents'), options: triggerDevices.value.map(device => {
    const definition = definitionFor(store.board, device)
    return { value: device.id, label: device.name, detail: [definition?.name, sourceScopeLabel(device)].filter(Boolean).join(' · '), events: definition?.events || [],
      icon: workflowIcon('trigger', undefined, definition?.icon) }
  }) },
].map(group => ({
  ...group,
  options: group.options.filter(option => matchesPicker(option.label, option.detail)
    || ('events' in option && option.events?.some(event => matchesPicker(option.label, option.detail, event.label, event.name)))),
})).filter(group => group.options.length))

async function toggleWebhookToken(workflowId: string) {
  if (webhookConnection.value?.workflowId === workflowId) {
    webhookConnection.value = undefined
    return
  }
  await requestWork(t('webhookConnection'), async () => {
    const { path, token } = await $fetch<{ path: string; token: string }>(`/api/workflows/${workflowId}/webhook`)
    webhookConnection.value = { workflowId, url: new URL(path, window.location.origin).href, token }
  })
}

function sampleOutput(step: WorkflowStep) {
  if (iterationPath.value.includes(step.id)) return
  const pinned = draft.value?.pins[step.id]
  if (pinned !== undefined) return pinned
  const sample = outputs.value[step.id]
  if (step.kind === 'trigger' && !Object.keys(sample?.payload ?? {}).length
    && !sampleText.value.trim() && capability(step)?.sample_from_outputs === true) {
    const payload = latestTriggerReading()
    if (Object.keys(payload).length) return { payload }
  }
  return sample
}
const conditionMissingSources = computed(() => {
  if (!scriptedStep.value) return []
  const pending = [selected.value?.inputs.data]
  const sources = new Set<string>()
  for (const value of pending) {
    if (bindingValue(value)) sources.add(value.$ref.step)
    else if (value && typeof value === 'object') {
      for (const entry of Object.values(value)) pending.push(entry)
    }
  }
  return predecessors.value.filter(step => step.kind !== 'trigger' && sources.has(step.id) && sampleOutput(step) === undefined)
})
const failedConditionPrerequisite = computed(() => runResult.value?.status === 'skipped'
  ? ancestors(selected.value).find(step => results.value[step.id]?.status === 'failed')
  : undefined)
function skeleton(fields: any[]) {
  return Object.fromEntries(fields.map(field => [field.name, null]))
}
function declaredOutput(step: WorkflowStep): Record<string, any> {
  step = outputOrigin(step)
  const spec = capability(step)
  if (step.kind === 'trigger') {
    const device = store.devices.find(item => item.id === step.device_id)
    return { payload: skeleton(spec?.payload ?? device?.configured_outputs ?? []) }
  }
  if (step.kind === 'action') {
    const device = store.devices.find(item => item.id === step.device_id)
    if (spec?.dynamic_result && spec.publish_result && device) {
      return { result: Object.fromEntries(publishedSourcePorts(device).map(([name]) => [name, null])), state: { available: null } }
    }
    return { result: skeleton(spec?.result || []), state: { ports: skeleton(device?.configured_outputs ?? []), value: null } }
  }
  if (usesSharedValue(step)) return { result: { value: null, branch: null, case: null,
    ...(step.kind === 'if' ? { matched: null } : {}) } }
  if (step.kind === 'if') return { result: step.condition_mode === 'cases'
    ? { matched: null, branch: null, case: null } : { matched: null } }
  if (step.kind === 'transform') return { result: { value: null } }
  if (step.kind === 'merge') return { result: { branches: {} } }
  if (step.kind === 'foreach') return { result: iterationPath.value.includes(step.id)
    ? { item: null, index: null } : { count: null, iterations: null } }
  if (step.kind === 'show') return { result: null }
  return { result: skeleton(Object.keys(step.inputs).map(name => ({ name }))) }
}
function outputLabel(step: WorkflowStep, path: OutputPath) {
  return `${label(step)} · ${pathLabel(path) || t('wholeOutput')}`
}
function bindingLabel(binding: Binding) {
  const source = predecessors.value.find(step => step.id === binding.$ref.step && step.kind !== 'gap')
  if (source) return outputLabel(source, binding.$ref.path)
}
const bindingChoices = computed<FieldChoice[]>(() => {
  const step = previousInputStep.value
  if (!step) return []
  const output = pickerOutput(step) ?? declaredOutput(step)
  const choices: FieldChoice[] = []
  const addChoice = (path: OutputPath) => {
    const binding = bindingFor(step.id, path)
    choices.push({ binding, value: bindingKey(binding), label: outputLabel(step, path) })
  }
  const queue: { value: unknown; path: OutputPath }[] = [{ value: output, path: [] }]
  // List fields near the root first so a large response body cannot hide sibling outputs.
  for (const { value, path } of queue) {
    addChoice(path)
    const remaining = 350 - queue.length
    if (!remaining || path.length >= 16 || !value || typeof value !== 'object') continue
    const entries = Array.isArray(value)
      ? value.slice(0, Math.min(remaining, 100)).map((item, index) => [index, item] as const)
      : Object.entries(value).slice(0, remaining)
    for (const [key, item] of entries) queue.push({ value: item, path: [...path, key] })
  }
  // Keep the selected field visible in the selector even past its list limit.
  for (const bound of Object.values(selected.value?.inputs ?? {}).filter(bindingValue)) {
    if (bound.$ref.step === step.id && !choices.some(item => item.value === bindingKey(bound))
      && outputAt(output, bound.$ref.path) !== undefined) addChoice(bound.$ref.path)
  }
  return choices
})
const inspecting = computed(() => inspectsOutput(selected.value))
const inspectionResult = computed(() => inspectionValue(selected.value, stepOutput.value))

function pickerOutput(step: WorkflowStep) {
  if (inspecting.value && showingLiveRun.value) return liveRun.value?.steps[step.id]?.output
  return sampleOutput(step)
}

function inspectionValue(step: WorkflowStep | undefined, recordedOutput: StepRun['output']) {
  if (!step || !inspectsOutput(step)) return
  const binding = step.inputs.value
  if (bindingValue(binding)) {
    const source = stepMap.value.get(binding.$ref.step)
    const sourceOutput = source ? (showingLiveRun.value ? liveRun.value?.steps[source.id]?.output : sampleOutput(source)) : undefined
    if (sourceOutput !== undefined) return outputAt(sourceOutput, binding.$ref.path)
  }
  if (inspectionPreviewId.value !== step.id) {
    return step.kind === 'show' ? recordedOutput?.result : recordedOutput?.result?.value
  }
}
const shownBinding = computed(() => {
  const input = selected.value?.inputs.value
  return bindingValue(input) ? input : undefined
})
const choosingComparisonValue = computed(() => selected.value?.kind === 'if'
  && !javascriptCondition.value && !groupedCondition.value && !caseCondition.value
  && !sharedValueCondition.value && !!previousInputStep.value)
const comparisonBinding = computed(() => {
  const input = selected.value?.inputs.left
  return bindingValue(input) ? input : undefined
})
const conditionData = computed(() => selected.value?.inputs.data)
const conditionBinding = computed(() => bindingValue(conditionData.value) ? conditionData.value : undefined)
const logicInput = computed(() => sharedValueCondition.value ? 'value' : selected.value?.kind === 'foreach' ? 'items' : undefined)
const logicBinding = computed(() => {
  const input = logicInput.value ? selected.value?.inputs[logicInput.value] : undefined
  return bindingValue(input) ? input : undefined
})
const buildingConditionData = computed(() => {
  const value = conditionData.value
  return !!value && typeof value === 'object' && !Array.isArray(value) && !conditionBinding.value
})
const visibleBinding = computed(() => {
  if (inspecting.value) return shownBinding.value
  if (scriptedStep.value) return conditionBinding.value
  if (choosingComparisonValue.value) return comparisonBinding.value
  return logicBinding.value
})
const shownSource = computed(() => predecessors.value.find(step => step.id === shownBinding.value?.$ref.step && step.kind !== 'gap'))
const conditionSource = computed(() => predecessors.value.find(step => step.id === conditionBinding.value?.$ref.step && step.kind !== 'gap'))

const previousOutput = computed(() => previousInputStep.value ? pickerOutput(previousInputStep.value) : undefined)
const canEditPreviousSample = computed(() => previousInputStep.value?.kind === 'trigger'
  && !draft.value?.pins[previousInputStep.value.id])
const canCapturePreviousSample = computed(() => previousInputStep.value?.kind === 'trigger'
  && !!trigger.value?.device_id && !specialTriggerSet && triggerReady.value)

function boundSample(binding: Binding | undefined, source: WorkflowStep | undefined) {
  if (!binding || !source) return
  return outputAt(sampleOutput(source), binding.$ref.path)
}
function outputAt(value: any, path: OutputPath) {
  for (const part of path) {
    if (!value || typeof value !== 'object' || !Object.hasOwn(value, part)) return
    value = value[part]
  }
  return value
}
function pluginInputSample(binding: Binding) {
  return boundSample(binding, predecessors.value.find(step => step.id === binding.$ref.step))
}
const shownSample = computed(() => shownSource.value && shownBinding.value
  ? outputAt(pickerOutput(shownSource.value), shownBinding.value.$ref.path) : undefined)
const conditionValueType = computed(() => {
  const value = boundSample(conditionBinding.value, conditionSource.value)
  if (Array.isArray(value)) return t('arrayItemCount', value.length)
  if (value === null) return 'null'
  if (value !== undefined) return typeof value
})
const showNeedsEarlierRun = computed(() => inspecting.value && !!shownSource.value && !pickerOutput(shownSource.value))
const sourceTypes = computed(() => (store.board?.devices || []).filter(device =>
  usesDataSourcesPage(device) && sourceActions(device).length > 0))
const pickerSections = computed(() => {
  const builtins = [{ id: 'show', kind: 'show' as const, title: t('showResult'), detail: t('inspectPreviousStepOutput') },
    { id: 'fields', kind: 'fields' as const, title: t('editFields'), detail: t('buildAJsonObject') },
    { id: 'merge', kind: 'merge' as const, title: t('mergeBranches'), detail: t('mergeBranchesHint') },
    { id: 'if', kind: 'if' as const, title: t('if'), detail: t('chooseABranch') },
    { id: 'transform', kind: 'transform' as const, title: t('transform'), detail: t('returnAValueFromJavascript') },
    { id: 'foreach', kind: 'foreach' as const, title: t('forEach'), detail: t('runStepsForEveryItem') },
    { id: 'wait', kind: 'wait' as const, title: t('workflowWait'), detail: t('workflowWaitHint') }]
  const integrations = [
    { id: webhookSend, kind: 'action' as const, title: webhookAction.value.label, detail: 'HTTP POST', device: '__integration', action: webhookSend },
    { id: '__mqtt_publish', kind: 'action' as const, title: mqttAction.value.label, detail: 'MQTT', device: '__integration', action: '__mqtt_publish' },
  ]
  const deviceGroups = workflowDevices.value.map(device => ({
    id: device.id,
    name: device.name,
    source: usesDataSourcesPage(device, store.board),
    workflowOnly: device.workflow_only,
    options: deviceActions(device)
      .filter(action => device.kind !== 'result_viewer' || action.name !== 'show_result')
      .filter(action => matchesPicker(action.label, device.name, definitionFor(store.board, device)?.name || ''))
      .map(action => ({
        id: action.name, kind: 'action' as const, title: action.label, device: device.id, action: action.name,
        icon: workflowIcon('action', action.name, definitionFor(store.board, device)?.icon),
      })),
  })).filter(group => group.options.length)
  return [
    { id: 'shared-sources', title: t('useSharedSource'), groups: deviceGroups.filter(group => group.source && !group.workflowOnly) },
    { id: 'local-sources', title: t('workflowLocalSources'), groups: deviceGroups.filter(group => group.source && group.workflowOnly) },
    { id: 'new-sources', title: t('newDataSource'), groups: [{
      id: 'new-sources',
      options: sourceTypes.value
        .filter(source => matchesPicker(source.name, source.description, ...sourceActions(source).map(action => action.label)))
        .map(source => ({ id: source.kind, kind: 'source' as const, title: source.name, detail: source.description, source,
          icon: workflowIcon('action', undefined, source.icon) })),
    }] },
    { id: 'integrations', title: t('integrations'), groups: [{ id: 'integrations', options: integrations.filter(option => matchesPicker(option.title, option.detail))
      .map(option => ({ ...option, icon: workflowIcon(option.kind, option.action) })) }] },
    { id: 'logic', title: t('logicAndData'), groups: [{ id: 'logic', options: builtins.filter(option => matchesPicker(option.title, option.detail))
      .map(option => ({ ...option, icon: workflowIcon(option.kind) })) }] },
    { id: 'devices', title: t('devices'), groups: deviceGroups.filter(group => !group.source) },
  ].map(section => ({ ...section, groups: section.groups.filter(group => group.options.length) }))
})
const pickerCategory = computed(() => pickerSections.value.find(section => section.id === pickerCategoryId.value))
const visiblePickerSections = computed(() => pickerSearch.value.trim()
  ? pickerSections.value.filter(section => section.groups.length)
  : pickerSections.value)
function matchesPicker(...words: string[]) {
  const searchable = words.join(' ').toLocaleLowerCase(locale.value)
  return pickerSearch.value.trim().toLocaleLowerCase(locale.value).split(/\s+/).every(word => searchable.includes(word))
}
function newSourceName(source: Pick<Device, 'name'>) {
  const base = source.name.slice(0, 94)
  let name = base
  for (let suffix = 2; deviceNameTaken(store.devices, name); suffix++) name = `${base} ${suffix}`
  return name
}
const manualTrigger = computed(() => isManualTrigger(trigger.value))
const triggerReady = computed(() => manualTrigger.value || !!capability(trigger.value))
const specialTrigger = computed(() => specialTriggers.includes(triggerChoice.value))
const triggerChoiceReady = computed(() => {
  const settings = triggerSettings.value
  if (triggerChoice.value === '__schedule') {
    if (settings.mode === 'interval') {
      const amount = scheduleAmount.value
      return Number.isInteger(amount) && amount >= 1 && amount <= scheduleUnits[scheduleUnit.value]
    }
    const localTimeReady = /^(?:[01]\d|2[0-3]):[0-5]\d$/.test(settings.at) && Boolean(settings.timezone)
    return localTimeReady && (settings.mode === 'daily'
      || (settings.mode === 'monthly' && Number.isInteger(settings.day) && settings.day >= 1 && settings.day <= 31)
      || (settings.mode === 'weekly' && Number.isInteger(settings.weekday) && settings.weekday >= 0 && settings.weekday <= 6))
  }
  if (triggerChoice.value === '__threshold') return thresholdPorts.value.some(port => port.name === settings.port)
    && [settings.value, settings.reset, settings.seconds].every(Number.isFinite)
    && settings.seconds >= 0 && settings.seconds <= 86400
    && (settings.direction === 'above' ? settings.reset < settings.value : settings.reset > settings.value)
  if (triggerChoice.value === webhookTrigger) return true
  if (triggerChoice.value === '__mqtt_message') return Boolean(settings.topic?.trim()) && !/[#+]/.test(settings.topic)
  return triggerChoice.value === 'manual' || triggerEvents.value.some(event => event.name === triggerEvent.value)
})
function triggerSelection(node?: WorkflowStep) {
  if (isManualTrigger(node)) return 'manual'
  if (node?.capability && specialTriggers.includes(node.capability)) return node.capability
  return node?.device_id || ''
}
const triggerSourceChanged = computed(() => triggerChoice.value !== triggerSelection(trigger.value)
  || (triggerChoice.value === '__threshold' && thresholdDevice.value !== trigger.value?.device_id)
  || (!specialTrigger.value && triggerChoice.value !== 'manual' && triggerEvent.value !== (trigger.value?.capability || '')))
const triggerConfigurationChanged = computed(() => triggerSourceChanged.value
  || (specialTrigger.value && JSON.stringify(triggerSettings.value) !== JSON.stringify(trigger.value?.inputs)))
const triggerChanged = computed(() => triggerConfigurationChanged.value || triggerName.value.trim() !== (trigger.value?.name || ''))
const triggerConsumers = computed(() => {
  const id = trigger.value?.id
  if (!id) return []
  function usesTrigger(value: unknown): boolean {
    if (bindingValue(value)) return value.$ref.step === id
    return !!value && typeof value === 'object' && Object.values(value).some(usesTrigger)
  }
  return draft.value?.steps.filter(item => item.after && usesTrigger(item.inputs)) || []
})
const hasActions = computed(() => !!draft.value?.steps.some(step => step.kind !== 'trigger'))
const specialTriggerSet = computed(() => specialTriggers.includes(trigger.value?.capability || ''))
const sampleReady = computed(() => !!trigger.value && !!sampleOutput(trigger.value))
const inputFields = computed<any[]>(() => {
  const step = selected.value
  if (!step || step.kind === 'trigger' || step.kind === 'show') return []
  if (step.kind === 'action') return capability(step)?.parameters || []
  if (scriptedStep.value) return [{ name: 'data', label: t('dataForJavascript'), type: 'json', raw_text: true, required: false }]
  if (groupedCondition.value) return (step.rules || []).flatMap((rule, index) => [
    { name: `${rule.id}_left`, label: t('valueToCheck'), type: 'json', raw_text: true, rule, number: index + 1 },
    { name: `${rule.id}_right`, label: t('compareAgainst'), type: 'json', raw_text: true },
  ])
  if (caseCondition.value) return (step.cases || []).flatMap((item, index) => [
    { name: `${item.id}_left`, label: t('valueToCheck'), type: 'json', raw_text: true, case: item, number: index + 1 },
    { name: `${item.id}_right`, label: t('compareAgainst'), type: 'json', raw_text: true },
  ])
  if (sharedValueCondition.value) return [{ name: 'value', label: t('valueToMatch'), type: 'json', raw_text: true },
    ...(step.cases || []).map((item, index) => ({ name: item.id, label: t('compareAgainst'), type: 'json', raw_text: true, case: item, number: index + 1 }))]
  if (step.kind === 'if') return [{ name: 'left', label: t('valueToCheck'), type: 'json', raw_text: true },
      { name: 'right', label: t('compareAgainst'), type: 'json', raw_text: true }]
  if (step.kind === 'foreach') return [{ name: 'items', label: t('arrayToProcess'), type: 'array' }]
  if (step.kind === 'wait') return [{ name: 'seconds', label: t('workflowWaitSeconds'), type: 'number', min: 0, max: 300, literalOnly: true }]
  return Object.keys(step.inputs).map(name => ({ name, label: name, type: 'json', raw_text: true }))
})
const comparisonRows = computed(() => {
  const step = selected.value
  if (!step || !comparisonEditor.value || javascriptCondition.value) return []
  const fields = inputFields.value
  if (sharedValueCondition.value) {
    return fields.slice(1).map(field => ({ left: undefined, right: field, comparison: field.case,
      case: field.case, rule: undefined, number: field.number }))
  }
  return fields.filter((_, index) => index % 2 === 0).map((field, index) => ({
    left: field, right: fields[index * 2 + 1], comparison: field.case ?? field.rule ?? step,
    case: field.case, rule: field.rule, number: field.number,
  }))
})
function needsValue(field: any) {
  return (field.required ?? field.default === undefined) && selected.value?.inputs[field.name] === undefined
}
const stepNeedsInput = computed(() => inputFields.value.some(needsValue))
const canTestStep = computed(() => {
  const item = selected.value
  return !!item && !hasGapOnPath.value && !invalidFields.value.length && !stepNeedsInput.value
    && !invalidMerges.value.has(item.id) && !ancestors(item).some(parent => invalidMerges.value.has(parent.id))
    && (item.kind !== 'fields' || !!inputFields.value.length)
    && (item.kind !== 'action' || !!capability(item))
    && (selectedSource.value?.definition.setup_editor !== 'http' || !!selectedSource.value.copyFrom || !!item.inputs.url)
    && (item.kind !== 'show' || !!shownSource.value)
    && (!(caseCondition.value || sharedValueCondition.value) || !!item.cases?.length)
    && (!scriptedStep.value || !!item.condition_js?.trim())
})
const runOptions = computed(() => history.value.map(item => ({
  value: item.id, label: `${runStatusLabel(item.status)} · ${new Date(item.started_at * 1000).toLocaleString(locale.value)}`,
})))
const hasEffects = computed(() => draft.value?.steps.some(item => item.kind === 'action' && !inspectsOutput(item) && !draft.value?.pins[item.id]))


function select(id: string) {
  selectedId.value = id
  picked.value = null
  fieldName.value = ''
  expandedFields.value.clear()
}
function selectCanvasStep(id: string) {
  select(id)
  logStep.value = id
  runLogOpen.value = true
}
function load(item: Workflow) {
  createdDeviceIds.clear()
  webhookConnection.value = undefined
  webhookDetailsOpen.value = false
  pendingSource.value = undefined
  current.value = item
  draft.value = JSON.parse(JSON.stringify(item.draft))
  sampleText.value = triggerExample()
  outputs.value = {}
  results.value = {}
  liveRun.value = undefined
  showingLiveRun.value = false
  runLogOpen.value = false
  inspectionPreviewId.value = ''
  logStep.value = ''
  history.value = []
  selectedRun.value = null
  replay.value = undefined
  replayResult.value = undefined
  showSampleEditor.value = false
  select(triggerReady.value ? trigger.value!.id : '')
  review()
}
async function discardDraft() {
  if (busy.value || sourceBuilder.value?.saving) return false
  if (!dirty.value) return true
  if (!await ask({ title: t('discardWorkflowChanges'), description: t('changesSinceTheLastSaveWillBe'), action: t('discardChanges') })) return false
  if (busy.value || sourceBuilder.value?.saving) return false
  if (createdDeviceIds.size) {
    await requestWork(t('deleting'), async () => {
      await $fetch('/api/workflows/cleanup-sources', { method: 'POST', body: [...createdDeviceIds] })
      createdDeviceIds.clear()
    })
    if (createdDeviceIds.size) return false
  }
  return true
}
function workflowLocation(id?: string) {
  const query = { ...route.query }
  if (id) query.workflow = id
  else delete query.workflow
  return { path: route.path, query, hash: route.hash }
}
function clearWorkflow() {
  createdDeviceIds.clear()
  webhookConnection.value = undefined
  webhookDetailsOpen.value = false
  current.value = null
  draft.value = null
}
function openStep(id: string) {
  select(id)
  if (selected.value?.kind === 'gap') {
    chooseAdd(selected.value.after!, undefined, workflowDialogOpen.value, id)
    return
  }
  if (selected.value?.kind === 'trigger') {
    pickerSearch.value = ''
    triggerChoice.value = triggerSelection(selected.value)
    triggerName.value = selected.value.name
    choosingTrigger.value = !triggerChoiceLabel.value
    triggerEvent.value = manualTrigger.value ? '' : selected.value.capability || ''
    triggerSettings.value = { ...selected.value.inputs }
    thresholdDevice.value = selected.value.device_id || ''
    stage.value = 'trigger'
    return
  }
  stage.value = 'configure'
  openDefaultInputs()
}
function selectTriggerDevice(value: string) {
  choosingTrigger.value = false
  if (triggerChoice.value === value) return
  triggerChoice.value = value
  triggerEvent.value = triggerEvents.value.find(event => event.name === sampledReading)?.name
    ?? (triggerEvents.value.length === 1 ? triggerEvents.value[0]!.name : '')
  triggerSettings.value = value === '__schedule'
    ? { mode: 'interval', amount: 5, unit: 'minutes' }
    : value === '__threshold' ? { port: '', direction: 'above', value: 30, reset: 28, seconds: 120, sample_seconds: 1 }
      : value === '__mqtt_message' ? { topic: '', retained: false } : {}
  thresholdDevice.value = ''
}
function setScheduleMode(mode: string) {
  const settings = triggerSettings.value
  settings.mode = mode
  if (mode === 'interval') {
    settings.amount ??= settings.minutes ?? 5
    settings.unit ??= 'minutes'
  } else {
    settings.at ??= '09:00'
    settings.timezone ??= Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'
    if (mode === 'weekly') settings.weekday ??= 0
    if (mode === 'monthly') settings.day ??= 1
  }
}
function triggerExample() {
  const settings = trigger.value?.inputs || {}
  const example = trigger.value?.capability === '__schedule' ? { scheduled_at: new Date().toISOString() }
    : trigger.value?.capability === '__threshold' ? { value: settings.value, threshold: settings.value, port: settings.port, unit: null }
      : trigger.value?.capability === webhookTrigger ? { value: true }
        : trigger.value?.capability === '__mqtt_message' ? { topic: settings.topic, text: '', json: null, retained: false } : undefined
  return example ? JSON.stringify(example, null, 2) : ''
}
function applyTrigger(skipSample = false) {
  if (!trigger.value || !draft.value || !triggerChoiceReady.value) return
  const id = trigger.value.id
  const wasConfigured = !!trigger.value.capability
  if (triggerConfigurationChanged.value) {
    const manual = triggerChoice.value === 'manual'
    trigger.value.device_id = triggerChoice.value === '__threshold' ? thresholdDevice.value : manual || specialTrigger.value ? null : triggerChoice.value
    trigger.value.capability = manual || specialTrigger.value ? triggerChoice.value : triggerEvent.value
    trigger.value.inputs = specialTrigger.value ? { ...triggerSettings.value } : {}
    delete draft.value.pins[id]
    invalidate(id)
    sampleText.value = triggerExample()
    showSampleEditor.value = false
  }
  trigger.value.name = triggerName.value.trim()
  if (skipSample || wasConfigured || manualTrigger.value || specialTrigger.value) review()
  else stage.value = 'sample'
}
function openDefaultInputs() {
  expandedFields.value = new Set(inputFields.value.filter(field => {
    return !!stepInputErrors.value[field.name] || inputFields.value.length === 1
      || selected.value?.inputs[field.name] !== undefined || needsValue(field)
  }).map(field => field.name))
}
function setInputExpanded(name: string, event: Event) {
  if ((event.currentTarget as HTMLDetailsElement).open) expandedFields.value.add(name)
  else expandedFields.value.delete(name)
}
function review() {
  const returningFromStep = workflowDialogOpen.value
  closeTriggerSourceBuilder()
  addAt.value = null
  stage.value = 'review'
  if (returningFromStep) nextTick(() => workspace.value?.querySelector<HTMLElement>('.step-card[aria-pressed="true"]')?.focus())
}
function jumpToWorkflowPane(id: string) {
  const pane = document.getElementById(id)
  pane?.focus({ preventScroll: true })
  pane?.scrollIntoView({ block: 'start', inline: 'nearest' })
}
async function dismissWorkflowDialog() {
  if (busy.value || sourceBuilder.value?.saving) return
  const pending = selectedSource.value
  const inputs = selected.value?.inputs ?? {}
  const inputsChanged = pending?.copyFrom ? JSON.stringify(inputs) !== JSON.stringify(pending.originalInputs) : Object.keys(inputs).length > 0
  if ((instanceSettingsPending.value || (pending && inputsChanged)) && !await ask({
    title: t('discardSourceChanges'),
    description: t('changesSinceTheLastSaveWillBe'),
    action: t('discardChanges'),
  })) return
  if (pending?.copyFrom && selected.value) {
    selected.value.inputs = pending.originalInputs ?? {}
    pendingSource.value = undefined
    review()
  } else if (selectedSource.value) removeStep(false)
  else review()
}
function appendAfterSelected() {
  if (selected.value) chooseAdd(selected.value.id, undefined, true)
}
function upsert(row: Workflow) {
  const index = workflows.value.findIndex(item => item.id === row.id)
  if (index === -1) workflows.value = [row, ...workflows.value]
  else workflows.value[index] = row
}
function workflowStatus(item: Workflow) {
  if (item.enabled) return item.manual_trigger ? t('ready') : t('running')
  return item.published_revision ? t('stopped') : t('draft')
}
async function requestWork(label: string, handler: () => Promise<void>) {
  if (busy.value) return
  busy.value = label
  announce('')
  try { await handler() }
  catch (cause) { announce(explain(cause), true) }
  finally { busy.value = '' }
}
function step(kind: StepKind, after: string | null = null, route: Route = 'next'): WorkflowStep {
  const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), value => value.toString(16).padStart(2, '0')).join('')
  return { id, kind, after, route, name: '', device_id: null, capability: null, inputs: {}, comparison: 'eq' }
}
async function start() {
  if (busy.value || !await discardDraft()) return
  await requestWork(t('creating'), async () => {
    const row = await $fetch<Workflow>('/api/workflows', { method: 'POST', body: { name: t('untitledWorkflow'), steps: [step('trigger')], pins: {} } })
    upsert(row)
    load(row)
    await router.push(workflowLocation(row.id))
  })
}
async function saveDraft() {
  const row = await $fetch<Workflow>(`/api/workflows/${current.value!.id}`, {
    method: 'PUT', body: { ...draft.value, revision: current.value!.revision, removed_device_ids: [...createdDeviceIds] },
  })
  createdDeviceIds.clear()
  current.value = row
  draft.value = JSON.parse(JSON.stringify(row.draft))
  upsert(row)
}
async function save() {
  if (!draft.value || busy.value || sourceBuilder.value?.saving) return
  const savingSource = needsSourceSave.value
  if (savingSource && !await sourceBuilder.value?.save()) return
  await requestWork(t('saving'), async () => {
    if (dirty.value) {
      await saveDraft()
      announce(t('draftSaved'))
    } else if (savingSource) {
      announce(t('sourceSettingsSaved'))
    }
  })
}
async function publish() {
  if (!draft.value || !current.value || draftTestBlocked.value) return
  await requestWork(t('publishing'), async () => {
    if (dirty.value) await saveDraft()
    const row = await $fetch<Workflow>(`/api/workflows/${current.value!.id}/publish`, {
      method: 'POST', body: { revision: current.value!.revision },
    })
    if (!row.webhook_trigger) {
      webhookDetailsOpen.value = false
      webhookConnection.value = undefined
    }
    current.value = row
    upsert(row)
    announce(row.manual_trigger ? t('workflowPublishedAndReadyToRun') : t('workflowPublishedAndListeningForEvents'))
  })
}
async function toggleWorkflow(item: Workflow) {
  const stopping = item.enabled
  await requestWork(stopping ? t('stopping') : t('starting'), async () => {
    const row = await $fetch<Workflow>(`/api/workflows/${item.id}/${stopping ? 'pause' : 'resume'}`, { method: 'POST' })
    if (current.value?.id === row.id) {
      current.value = row
    }
    upsert(row)
    if (row.enabled) announce(row.manual_trigger ? t('workflowReadyToRun') : t('workflowStartedAndListeningForEvents'))
    else announce(t('workflowStoppedInProgressRunsCanFinish'))
  })
}
async function runManual(item: Workflow) {
  await requestWork(t('runningWorkflow'), async () => {
    const result = await $fetch<WorkflowRun>(`/api/workflows/${item.id}/run`, { method: 'POST' })
    if (current.value?.id === item.id && stage.value === 'runs') {
      history.value = [result, ...history.value].slice(0, 30)
      selectedRun.value = result
    }
    if (result.status === 'failed') {
      announce(Object.values(result.steps).find(step => step.error)?.error || t('workflowFailed'), true)
    } else announce(t('workflowRunFinished'))
  })
}
async function removeWorkflow(item: Workflow) {
  if (sourceBuilder.value?.saving) return
  const name = current.value?.id === item.id ? draft.value?.name : item.draft.name
  if (!await ask({ title: t('deleteValue2', [name]), description: t('theWorkflowAndItsRunHistoryWill'), action: t('deleteWorkflow') })) return
  await requestWork(t('deleting'), async () => {
    await $fetch(`/api/workflows/${item.id}`, {
      method: 'DELETE', body: current.value?.id === item.id ? [...createdDeviceIds] : undefined,
    })
    workflows.value = workflows.value.filter(row => row.id !== item.id)
    if (current.value?.id === item.id) {
      clearWorkflow()
      await router.replace(workflowLocation())
    }
    announce(t('workflowDeleted'))
  })
}
function invalidate(id: string) {
  if (!draft.value) return
  for (const item of draft.value.steps) {
    if (item.id !== id && !ancestors(item).some(parent => parent.id === id)) continue
    delete outputs.value[item.id]
    delete results.value[item.id]
  }
}
function stepSourceSaved(deviceId: string) {
  for (const step of draft.value?.steps || []) {
    if (step.device_id === deviceId) invalidate(step.id)
  }
}

function setInput(key: string, value: any) {
  if (!selected.value) return
  if (value === undefined && selected.value.kind !== 'fields') delete selected.value.inputs[key]
  else selected.value.inputs[key] = value
  invalidate(selected.value.id)
  if (key === 'value' && inspecting.value) {
    inspectionPreviewId.value = selected.value.id
    logStep.value = selected.value.id
    runLogOpen.value = true
  }
}
function removeField(key: string) {
  const node = selected.value
  if (node?.kind !== 'fields') return
  delete node.inputs[key]
  invalidate(node.id)
}
function pickOutput(binding: Binding) {
  if (busy.value || binding.$ref.step !== previousInputStep.value?.id) return
  if (inspecting.value) setInput('value', binding)
  else if (choosingComparisonValue.value) {
    setInput('left', binding)
    expandedFields.value.delete('left')
  } else if (scriptedStep.value && !buildingConditionData.value) {
    setInput('data', binding)
    picked.value = null
  } else if (logicInput.value) {
    setInput(logicInput.value, binding)
    picked.value = null
  } else if (!javascriptCondition.value) picked.value = binding
}
function canDropShownOutput(event: DragEvent) {
  return stage.value === 'configure' && selected.value?.kind === 'show' && !busy.value
    && event.dataTransfer?.types.includes(workflowOutputDragType)
}
function allowShownOutputDrop(event: DragEvent) {
  if (canDropShownOutput(event)) event.preventDefault()
}
function dropShownOutput(event: DragEvent) {
  if (!canDropShownOutput(event)) return
  event.preventDefault()
  try {
    const binding = readDraggedOutput(event)
    const source = previousInputStep.value
    if (!binding || !source || binding.$ref.step !== source.id || outputAt(pickerOutput(source) ?? declaredOutput(source), binding.$ref.path) === undefined) {
      announce(t('chooseAFieldFromPreviousStep'), true)
      return
    }
    announce('')
    pickOutput(binding)
  } catch {
    announce(t('couldNotReadThisOutputBinding'), true)
  }
}
function setConditionMode(mode: ConditionMode) {
  const node = selected.value
  if (node?.kind !== 'if' || !draft.value || mode === node.condition_mode) return
  const usesCases = mode === 'cases' || mode === 'match'
  const hadCases = node.condition_mode === 'cases' || node.condition_mode === 'match'
  if (usesCases || hadCases) {
    const children = nextSteps.value
    if (usesCases) {
      if (!node.cases?.length) {
        node.cases = [{ id: 'case_1', name: '', comparison: node.comparison }]
      }
      const firstCase = node.cases[0]!.id
      const inputs = node.inputs
      function copyInput(target: string, ...sources: string[]) {
        const source = sources.find(key => Object.hasOwn(inputs, key))
        if (source && !Object.hasOwn(inputs, target)) inputs[target] = inputs[source]
      }
      if (mode === 'match') {
        copyInput('value', `${firstCase}_left`, 'left')
        copyInput(firstCase, `${firstCase}_right`, 'right')
        for (const item of node.cases) copyInput(item.id, `${item.id}_right`)
      } else {
        copyInput(`${firstCase}_left`, 'value', 'left')
        copyInput(`${firstCase}_right`, firstCase, 'right')
        for (const item of node.cases.slice(1)) {
          copyInput(`${item.id}_left`, 'value')
          copyInput(`${item.id}_right`, item.id)
        }
      }
      if (!hadCases) {
        for (const child of children) child.route = child.route === 'true' ? firstCase : 'default'
      }
    } else {
      const firstCase = node.cases?.[0]?.id
      if (children.some(child => child.route !== firstCase && child.route !== 'default')) {
        announce(t('reassignCasesBeforeChangingCondition'), true)
        return
      }
      for (const child of children) child.route = child.route === 'default' ? 'false' : 'true'
    }
    delete draft.value.pins[node.id]
  }
  picked.value = null
  node.condition_mode = mode
  const parent = node.after ? stepMap.value.get(node.after) : undefined
  if (mode === 'javascript' && node.inputs.data === undefined && parent) {
    const binding = defaultOutputBinding(parent)
    if (binding) node.inputs.data = binding
  }
  if ((mode === 'all' || mode === 'any') && !node.rules?.length) {
    node.rules = [{ id: 'rule_1', comparison: node.comparison }]
    for (const side of ['left', 'right']) {
      if (Object.hasOwn(node.inputs, side)) node.inputs[`rule_1_${side}`] = node.inputs[side]
    }
  }
  invalidate(node.id)
  openDefaultInputs()
}
function addCase() {
  const node = selected.value
  if (!node || (!sharedValueCondition.value && !caseCondition.value)) return
  const cases = node.cases ??= []
  if (cases.length >= 20) return
  let next = 1
  while (cases.some(item => item.id === `case_${next}`)) next += 1
  const id = `case_${next}` as const
  cases.push({ id, name: '', comparison: 'eq' })
  invalidate(node.id)
}
function removeCase(id: string) {
  const node = selected.value
  if (!node?.cases || node.cases.length <= 1 || draft.value?.steps.some(step => step.after === node.id && step.route === id)) return
  node.cases = node.cases.filter(item => item.id !== id)
  delete node.inputs[id]
  delete node.inputs[`${id}_left`]
  delete node.inputs[`${id}_right`]
  if (draft.value?.pins[node.id]?.result?.branch === id) delete draft.value.pins[node.id]
  invalidate(node.id)
}
function addRule() {
  const node = selected.value
  if (node?.kind !== 'if') return
  const rules = node.rules ??= []
  if (rules.length >= 20) return
  let next = 1
  while (rules.some(item => item.id === `rule_${next}`)) next += 1
  const id = `rule_${next}` as const
  rules.push({ id, comparison: 'eq' })
  invalidate(node.id)
}
function removeRule(id: string) {
  const node = selected.value
  if (!node?.rules || node.rules.length <= 1) return
  node.rules = node.rules.filter(item => item.id !== id)
  delete node.inputs[`${id}_left`]
  delete node.inputs[`${id}_right`]
  invalidate(node.id)
}
function setCapability(value: string) {
  const node = selected.value!
  const ports = value === recordReading ? numericPorts(currentDevice.value) : []
  node.capability = value
  node.inputs = ports.length === 1 ? { port: ports[0]!.name } : {}
  if (draft.value) delete draft.value.pins[node.id]
  invalidate(node.id)
  openDefaultInputs()
}
function togglePin() {
  const id = selectedId.value
  if (!draft.value || selected.value?.kind === 'foreach') return
  if (draft.value.pins[id]) {
    delete draft.value.pins[id]
    invalidate(id)
  } else if (stepOutput.value) draft.value.pins[id] = JSON.parse(JSON.stringify(stepOutput.value))
}
function chooseAdd(parent: string, before?: string, fromDialog = false, gap?: string) {
  if (!triggerReady.value && trigger.value) {
    openStep(trigger.value.id)
    return
  }
  pickerSearch.value = ''
  pickerCategoryId.value = ''
  newRoute.value = branchOptions(stepMap.value.get(parent))[0]?.value || 'next'
  addAt.value = { parent, before, gap }
  stage.value = 'pick'
  if (fromDialog) nextTick(() => {
    pickerOpener = null
    pickerInput.value?.focus()
  })
}
function chooseAddOnBranch(parent: string, branch: Route) {
  chooseAdd(parent)
  newRoute.value = branch
}
function openPickerCategory(id: string) {
  pickerCategoryId.value = id
  nextTick(() => pickerHeading.value?.focus())
}
async function backToPickerCategories() {
  const id = pickerCategoryId.value
  pickerCategoryId.value = ''
  await nextTick()
  const target = document.getElementById(`step-picker-category-${id}`) ?? pickerInput.value
  target?.focus()
}
function sourceSaved(deviceId: string) {
  if (selectedSource.value && selected.value) {
    const stepId = selected.value.id
    if (selectedSource.value.copyFrom && draft.value) {
      for (const item of draft.value.steps) {
        if (item.id === stepId || ancestors(item).some(parent => parent.id === stepId)) {
          delete draft.value.pins[item.id]
        }
      }
    }
    createdDeviceIds.add(deviceId)
    selected.value.device_id = deviceId
    pendingSource.value = undefined
    instanceSettingsPending.value = false
  }
  stepSourceSaved(deviceId)
}
function copySourceToWorkflow() {
  if (!sharedSourceSettings.value || !selected.value || !currentSource.value || !currentDefinition.value) return
  pendingSource.value = { stepId: selected.value.id, definition: currentDefinition.value,
    name: newSourceName(currentSource.value), copyFrom: currentSource.value,
    originalInputs: JSON.parse(JSON.stringify(selected.value.inputs)) }
}
function triggerSourceSaved(deviceId: string) {
  createdDeviceIds.add(deviceId)
  if (triggerSourceCopy.value) {
    if (triggerChoice.value === '__threshold') {
      thresholdDevice.value = deviceId
      if (!thresholdPorts.value.some(port => port.name === triggerSettings.value.port)) triggerSettings.value.port = ''
    } else {
      triggerChoice.value = deviceId
    }
    return
  }
  if (!choosingTrigger.value && triggerChoice.value === '__threshold') {
    thresholdDevice.value = deviceId
    triggerSettings.value.port = thresholdPorts.value.length === 1 ? thresholdPorts.value[0]!.name : ''
    return
  }
  selectTriggerDevice(deviceId)
  if (!trigger.value?.capability) applyTrigger(true)
}
function copyTriggerSource() {
  const source = chosenTriggerSource.value
  const definition = definitionFor(store.board, source)
  if (!source || !definition || !isSharedSource(source)) return
  triggerSourceCopy.value = source
  triggerSourceToCreate.value = definition
}
function closeTriggerSourceBuilder() {
  triggerSourceToCreate.value = undefined
  triggerSourceCopy.value = undefined
}
async function ensureSelectedSource() {
  return !selectedSource.value || !!await sourceBuilder.value?.save()
}
async function runSelectedStep() {
  if (busy.value || !canTestStep.value || !await ensureSelectedSource() || !canTestStep.value) return
  await run('through')
}
function insertStep(option: { kind: 'source'; source: DeviceDefinition } | { kind: 'action'; device: string; action: string } | { kind: 'fields' | 'if' | 'transform' | 'foreach' | 'wait' | 'show' | 'merge' }) {
  if (!draft.value || !addAt.value || (!addAt.value.gap && draft.value.steps.length >= 50)) return
  const parent = stepMap.value.get(addAt.value.parent)
  const before = addAt.value.before ? stepMap.value.get(addAt.value.before) : undefined
  const gap = addAt.value.gap ? stepMap.value.get(addAt.value.gap) : undefined
  if (!parent) return
  const node = step(option.kind === 'source' ? 'action' : option.kind, parent.id, gap?.route ?? before?.route ?? newRoute.value)
  const children = gap ? draft.value.steps.filter(child => child.after === gap.id) : []
  if (gap) {
    node.id = gap.id
    node.position = gap.position
  }
  if (option.kind === 'source') {
    node.capability = sourceActions(option.source)[0]!.name
    pendingSource.value = { stepId: node.id, definition: option.source, name: newSourceName(option.source),
      replacement: gap && { node: gap, routes: new Map(children.map(child => [child.id, child.route])) } }
  } else if (option.kind === 'action') {
    node.device_id = option.device === '__integration' ? null : option.device
    node.capability = option.action
    if (option.action === recordReading) node.inputs.port = numericPorts(store.devices.find(device => device.id === option.device))[0]?.name
  }
  if (inspectsOutput(node) || node.kind === 'transform') {
    const binding = defaultOutputBinding(parent)
    if (binding) node.inputs[inspectsOutput(node) ? 'value' : 'data'] = binding
  }
  if (node.kind === 'wait') node.inputs.seconds = 1
  const defaultChildRoute = node.kind === 'if' ? 'true' : 'next'
  if (gap) {
    draft.value.steps = draft.value.steps.map(item => item.id === gap.id ? node : item)
    const routes = branchOptions(node).map(option => option.value)
    for (const child of children) {
      if (!routes.includes(child.route)) child.route = defaultChildRoute
      invalidate(child.id)
    }
  } else draft.value.steps.push(node)
  if (before) {
    before.after = node.id
    before.route = defaultChildRoute
    invalidate(before.id)
  }
  addAt.value = null
  openStep(node.id)
}
function changeBranch(route: Route) {
  if (!selected.value) return
  selected.value.route = route
  invalidate(selected.value.id)
}
function removeStep(leaveGap = true, id = selectedId.value) {
  const node = stepMap.value.get(id)
  if (busy.value || !draft.value || !node?.after) return
  const pending = pendingSource.value?.stepId === id ? pendingSource.value : undefined
  const children = draft.value.steps.filter(child => child.after === id)
  const replacement = pending?.replacement
  const gap = replacement?.node ?? (leaveGap && !pending && children.length
    ? { ...step('gap', node.after, node.route), position: node.position } : undefined)

  if (!pending) {
    // A pin can hide a broken binding or use the old branch's output.
    for (const item of draft.value.steps) {
      if (item.id === id || ancestors(item).some(parent => parent.id === id)) delete draft.value.pins[item.id]
    }
  }
  invalidate(id)
  for (const child of children) {
    child.after = gap?.id ?? node.after
    child.route = replacement?.routes.get(child.id) ?? (gap ? child.route : node.route)
  }
  for (const item of draft.value.steps) {
    if (item.merge_from?.includes(id)) item.merge_from = item.merge_from.filter(source => source !== id)
  }
  if (pending) pendingSource.value = undefined
  draft.value.steps = draft.value.steps.flatMap(item => item.id === id ? (gap ? [gap] : []) : [item])
  const nextId = gap?.id ?? node.after
  select(nextId)
  if (logStep.value === id) logStep.value = nextId
  review()
}
function removeCanvasStep(id: string, leaveGap = true) {
  removeStep(leaveGap, id)
  nextTick(() => workspace.value?.querySelector<HTMLElement>('.step-card[aria-pressed="true"]')?.focus({ preventScroll: true }))
}
function addField() {
  const name = fieldName.value.trim()
  if (!name || !selected.value) return
  if (Object.hasOwn(selected.value.inputs, name)) { announce(t('chooseAUniqueFieldName'), true); return }
  setInput(name, '')
  expandedFields.value.add(name)
  fieldName.value = ''
}
function latestTriggerReading() {
  const step = trigger.value
  const device = store.devices.find(item => item.id === step?.device_id)
  const ports = device?.ports
  if (!device || !ports || device.available === false || device.sensor_error) return {}
  const definition = definitionFor(store.board, device)
  const event = definition?.events?.find(event => event.name === step?.capability)
  const useOutputs = event?.sample_from_outputs === true
  if (!useOutputs && !definition?.actions?.some(action => action.sample_interval_ms
    && (step?.capability === 'value_changed' || step?.capability === `completed_${action.name}`))) return {}
  const fields = event?.payload ?? []
  return Object.fromEntries(fields.filter(field => Object.hasOwn(ports, field.name)
    && (!useOutputs || field.nullable || ports[field.name] !== null))
    .map(field => [field.name, ports[field.name]]))
}
const samplePlaceholder = computed(() => JSON.stringify(latestTriggerReading(), null, 2))
function parseSample() {
  if (!sampleText.value.trim()) return
  const sample = JSON.parse(sampleText.value)
  if (!sample || Array.isArray(sample) || typeof sample !== 'object') throw new Error(t('triggerSamplesMustBeAJsonObject'))
  return sample
}
function useTriggerSample(payload: Record<string, unknown>) {
  const id = trigger.value?.id
  if (!id) return
  sampleText.value = JSON.stringify(payload, null, 2)
  invalidate(id)
  const snapshot = { payload }
  outputs.value[id] = snapshot
  results.value[id] = { status: 'succeeded', output: snapshot }
  announce(t('eventCaptured'))
}
function useWebhookSample(payload: Record<string, unknown>) {
  useTriggerSample(payload)
  showingLiveRun.value = false
  logStep.value = trigger.value?.id || ''
  runLogOpen.value = true
  showSampleEditor.value = true
}
async function capture() {
  if (!trigger.value?.device_id || !trigger.value.capability) { announce(t('chooseATriggerDeviceAndEventFirst'), true); return }
  await requestWork(t('waitingForEvent'), async () => {
    const result = await $fetch<{ payload: Record<string, any> }>('/api/workflows/capture', {
      query: { device_id: trigger.value!.device_id, event: trigger.value!.capability },
    })
    useTriggerSample(result.payload)
  })
}
async function run(mode: 'step' | 'through' | 'workflow') {
  const stepId = mode === 'through' ? selectedId.value : trigger.value?.id
  if (!current.value || !draft.value || !stepId || (mode === 'workflow' && draftTestBlocked.value)
    || (pluginSettingsBlockRun.value && stepId === selectedId.value)) return
  const testDraft = draft.value
  const workflowId = current.value.id
  await requestWork(t('running'), async () => {
    const sample = parseSample()
    const fallback_sample = sample === undefined ? latestTriggerReading() : undefined
    const progressId = Array.from(crypto.getRandomValues(new Uint8Array(16)), value => value.toString(16).padStart(2, '0')).join('')
    testProgress.value = { workflowId, id: progressId }
    const result = await $fetch<WorkflowRun>('/api/workflows/test', {
      method: 'POST', body: { draft: testDraft, mode, step_id: stepId, sample, fallback_sample, progress_id: progressId },
    })
    showingLiveRun.value = false
    if (result.steps[inspectionPreviewId.value]) inspectionPreviewId.value = ''
    if (mode === 'workflow') {
      results.value = {}
      outputs.value = {}
    } else {
      // Invalidate only paths whose inputs actually changed in this run.
      const changed = Object.entries(result.steps).filter(([id, item]) =>
        JSON.stringify(item.output) !== JSON.stringify(outputs.value[id]),
      )
      for (const [id] of changed) invalidate(id)
    }
    for (const [id, item] of Object.entries(result.steps)) {
      results.value[id] = item
      if (item.output) outputs.value[id] = item.output
      else delete outputs.value[id]
    }
    if (Object.keys(result.steps).length) {
      runLogOpen.value = true
      if (mode !== 'workflow') logStep.value = stepId
    }
    if (result.status === 'failed') {
      announce(Object.values(result.steps).find(item => item.error)?.error || t('aStepFailed'), true)
    } else if (result.steps[stepId]?.status === 'skipped' && mode === 'through') {
      announce(t('thisSampleTookADifferentBranchThe'))
    } else {
      announce(t('draftRunFinished'))
    }
  })
}
async function showHistory() {
  if (!current.value) return
  const id = current.value.id
  stage.value = 'runs'
  await requestWork(t('loadingRuns'), async () => {
    const [runs, published] = await Promise.all([
      $fetch<WorkflowRun[]>(`/api/workflows/${id}/runs`),
      $fetch<{ revision: number; published_at: number }[]>(`/api/workflows/${id}/revisions`),
    ])
    history.value = runs
    revisions.value = published
    selectedRun.value = history.value.find(item => item.id === selectedRun.value?.id) ?? history.value[0] ?? null
  })
}
function prepareReplay(id: string) {
  const attempt = selectedRun.value
  const node = stepMap.value.get(id)
  if (!attempt || !node) return
  const originalTrigger = attempt.trigger_id || trigger.value?.id || ''
  const sample = attempt.steps[originalTrigger]?.output?.payload || {}
  const fixtures = Object.fromEntries(Object.entries(attempt.steps).flatMap(([key, result]) =>
    result.output && key !== originalTrigger ? [[key, result.output]] : []))
  replayResult.value = undefined
  replay.value = { id, sample: JSON.stringify(sample, null, 2),
    inputs: JSON.stringify(attempt.steps[id]?.inputs || node.inputs, null, 2), fixtures: JSON.stringify(fixtures, null, 2) }
}
watch(selectedRun, () => { replay.value = undefined; replayResult.value = undefined })

async function replayStep() {
  if (!draft.value || !replay.value) return
  const original = replay.value
  const testDraft: WorkflowDraft = JSON.parse(JSON.stringify(draft.value))
  await requestWork(t('running'), async () => {
    const node = testDraft.steps.find(step => step.id === original.id)
    if (!node) return
    node.inputs = JSON.parse(original.inputs)
    testDraft.pins = {}
    const mode = node.kind === 'foreach' || node.kind === 'merge' || ancestors(node).some(parent => parent.kind === 'foreach') ? 'through' : 'step'
    replayResult.value = await $fetch<WorkflowRun>('/api/workflows/test', {
      method: 'POST',
      body: { draft: testDraft, mode, step_id: node.id, sample: JSON.parse(original.sample), previous: JSON.parse(original.fixtures), replay: true },
    })
  })
}

async function restoreRevision(revision: number) {
  const original = current.value
  if (!original || !await ask({ title: t('restoreRevision'), description: t('restoreRevisionPrompt', [revision]), action: t('restoreRevision') })) return
  await requestWork(t('restoreRevision'), async () => {
    const row = await $fetch<Workflow>(`/api/workflows/${original.id}/revisions/${revision}/restore`, {
      method: 'POST', body: { revision: original.revision },
    })
    current.value = row
    upsert(row)
    review()
    announce(t('revisionRestored'))
  })
}

function formatNextRun(workflow: Workflow) {
  if (!workflow.next_run) return ''
  return new Date(workflow.next_run * 1000).toLocaleString(locale.value,
    { dateStyle: 'medium', timeStyle: (workflow.schedule_interval_seconds || 60) % 60 ? 'medium' : 'short', timeZone: workflow.schedule_timezone || undefined })
}
let scheduleTimer: ReturnType<typeof setInterval> | undefined
let scheduleRefreshing = false
watch(pickerOpen, async (open, wasOpen) => {
  if (open) pickerOpener = document.activeElement as HTMLElement | null
  await nextTick()
  if (open && stage.value !== 'trigger') (pickerInput.value ?? pickerHeading.value)?.focus()
  else if (wasOpen && stage.value === 'review' && pickerOpener?.isConnected) pickerOpener.focus()
})
const latestRunActivity = computed(() => store.activity.find(entry => entry.kind === 'workflow'
  && entry.detail.workflow_id === current.value?.id && entry.detail.run_id)?.id)

watch([() => current.value?.id, latestRunActivity], async ([id, activityId], _, onCleanup) => {
  if (!id || !current.value?.published_revision) return
  const controller = new AbortController()
  onCleanup(() => controller.abort())
  try {
    const [run] = await $fetch<WorkflowRun[]>(`/api/workflows/${id}/runs`, {
      query: { limit: 1 }, signal: controller.signal,
    })
    if (!run || controller.signal.aborted || run.id === liveRun.value?.id) return
    liveRun.value = run
    showingLiveRun.value = true
    runLogOpen.value = true
    if (stage.value === 'runs' && activityId) {
      history.value = [run, ...history.value.filter(item => item.id !== run.id)].slice(0, 30)
    }
  } catch {
    // Background refresh can retry on the next completed run.
  }
})

watch(webhookReceipt, receipt => {
  const node = trigger.value
  if (!receipt || node?.capability !== webhookTrigger || (liveRun.value?.started_at ?? 0) >= receipt.received_at) return
  results.value[node.id] = { status: 'succeeded', output: { payload: receipt.payload } }
  showingLiveRun.value = false
  runLogOpen.value = true
})
watch([stage, choosingTrigger, triggerSourceToCreate], () => {
  if (stage.value === 'trigger' && !triggerSourceToCreate.value) (choosingTrigger.value ? pickerInput.value : pickerHeading.value)?.focus()
}, { flush: 'post' })
watch([stage, selectedId], () => {
  if (workflowDialogOpen.value) dialogHeading.value?.focus({ preventScroll: true })
  else if (stage.value === 'runs') stageHeading.value?.focus()
}, { flush: 'post' })
onBeforeRouteUpdate(async (to, from) => {
  if (to.query.workflow === from.query.workflow || to.query.workflow === current.value?.id) return
  return await discardDraft()
})
onBeforeRouteLeave(() => !store.authenticated || discardDraft())

function loadWorkflowFromRoute() {
  const match = workflows.value.find(item => item.id === route.query.workflow)
  if (match?.id === current.value?.id) return
  if (match) load(match)
  else clearWorkflow()
  announce('')
}
watch(() => route.query.workflow, loadWorkflowFromRoute)

onMounted(async () => {
  webhookOrigin.value = window.location.origin
  await requestWork(t('loading'), async () => {
    await store.load()
    loadWorkflowFromRoute()
  })
  scheduleTimer = setInterval(async () => {
    const selected = current.value
    const now = Date.now() / 1000
    if (!selected?.next_run || selected.next_run > now) return
    const seconds = selected.schedule_interval_seconds
    if (seconds) {
      selected.next_run = (Math.floor(now / seconds) + 1) * seconds
      return
    }
    if (scheduleRefreshing) return
    scheduleRefreshing = true
    try {
      const list = await $fetch<Workflow[]>('/api/workflows')
      const fresh = list.find(item => item.id === selected.id)
      if (current.value === selected && fresh) selected.next_run = fresh.next_run
    } catch { /* Keep the last known schedule during a connection interruption. */ }
    finally { scheduleRefreshing = false }
  }, 1000)
})
onBeforeUnmount(() => clearInterval(scheduleTimer))
</script>

<template>
  <section class="mx-auto max-w-[1500px] space-y-4">
    <Teleport to="body">
      <div v-if="!workflowDialogOpen && (busy || message)" class="fixed bottom-3 right-3 z-40 flex w-max max-w-[calc(100%-1.5rem)] items-start gap-4 rounded-xl border bg-dialog px-4 py-3 text-sm shadow-xl sm:max-w-sm"
        :class="error ? 'border-rose-400/35 text-rose-200' : 'border-emerald-400/25 text-slate-100'">
        <p :role="error ? 'alert' : 'status'" class="min-w-0 break-words">{{ busy ? `${busy}…` : message }}</p>
        <button v-if="!busy" type="button" :aria-label="$t('dismissNotification')" class="shrink-0 leading-5 text-slate-400 hover:text-white" @click="announce('')">×</button>
      </div>
    </Teleport>

    <template v-if="!draft || !current">
      <header class="flex flex-wrap items-center justify-between gap-4 py-2">
        <h2 class="text-3xl font-semibold tracking-tight text-white">{{ $t('workflows') }}</h2>
        <div class="flex flex-wrap items-center gap-2">
          <NuxtLink to="/starter-projects" class="workflow-button">{{ $t('starterProjects') }}</NuxtLink>
          <button type="button" class="primary" :disabled="!!busy" @click="start">{{ $t('newWorkflow') }}</button>
        </div>
      </header>
      <div v-if="workflows.length" class="workflow-list">
        <div class="workflow-list-filter">
          <input v-model="workflowSearch" type="search" class="field-control max-w-sm"
            :aria-label="$t('searchWorkflows')" :placeholder="$t('searchWorkflows')">
        </div>
        <p v-if="!visibleWorkflows.length" class="px-5 py-8 text-sm text-slate-400" role="status">{{ $t('noMatchingWorkflows') }}</p>
        <article v-for="item in visibleWorkflows" :key="item.id" class="workflow-list-row">
          <NuxtLink class="workflow-list-open" :to="workflowLocation(item.id)">
            <span aria-hidden="true" class="workflow-list-icon">⇄</span>
            <span class="min-w-0">
              <span class="block truncate font-semibold">{{ item.draft.name }}</span>
              <small class="text-xs text-slate-400">{{ $t('stepCount', item.draft.steps.length) }}</small>
            </span>
            <span aria-hidden="true" class="ml-auto text-lg text-slate-400">›</span>
          </NuxtLink>
          <div class="workflow-list-actions">
            <span class="workflow-status" :class="{ 'workflow-status-running': item.enabled }" :title="item.enabled && !item.manual_trigger ? $t('listeningForTriggerEvents') : undefined">{{ workflowStatus(item) }}</span>
            <button v-if="item.enabled && item.manual_trigger" type="button" class="workflow-button workflow-button-accent"
              :aria-label="$t('runValueNow', [item.draft.name])" :disabled="!!busy" @click="runManual(item)">{{ $t('runNow') }}</button>
            <button v-if="item.published_revision" type="button" class="workflow-button"
              :aria-label="`${item.enabled ? $t('stop') : $t('start')} ${item.draft.name}`" :disabled="!!busy" @click="toggleWorkflow(item)">{{ item.enabled ? $t('stop') : $t('start') }}</button>
            <button type="button" class="workflow-button workflow-button-danger" :aria-label="$t('deleteValue', [item.draft.name])"
              :disabled="!!busy" @click="removeWorkflow(item)">{{ $t('delete') }}</button>
          </div>
        </article>
      </div>
      <div v-else-if="!busy" class="panel py-10 text-center">
        <p class="text-sm text-slate-300">{{ $t('chooseATriggerAndWhatShouldHappen') }}</p>
      </div>
    </template>

    <template v-else>
      <header class="workflow-editor-header">
        <div class="workflow-editor-bar">
          <div class="flex min-w-0 flex-wrap items-center gap-2">
            <NuxtLink class="workflow-button" :to="workflowLocation()">{{ $t('workflows2') }}</NuxtLink>
            <span class="workflow-status" :class="{ 'workflow-status-running': current.enabled }" :title="current.enabled && !current.manual_trigger ? $t('listeningForTriggerEvents') : undefined">{{ workflowStatus(current) }}</span>
            <span v-if="current.next_run" class="text-xs text-slate-400">
              {{ $t('nextScheduledRun', [formatNextRun(current)]) }}<span v-if="current.schedule_timezone"> · {{ current.schedule_timezone }}</span>
            </span>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <button v-if="current.enabled && current.manual_trigger" type="button" class="workflow-button workflow-button-accent"
              :disabled="!!busy" @click="runManual(current)">{{ $t('runNow') }}</button>
            <button v-if="current.published_revision" type="button" class="workflow-button"
              :disabled="!!busy" @click="toggleWorkflow(current)">{{ current.enabled ? $t('stop') : $t('start') }}</button>
            <button type="button" class="workflow-button workflow-button-danger" :disabled="!!busy" @click="removeWorkflow(current)">{{ $t('deleteWorkflow') }}</button>
          </div>
        </div>
        <div v-if="stage !== 'runs'" class="workflow-toolbar">
          <div class="workflow-identity">
            <label for="workflow-name" class="text-xs font-medium text-slate-400">{{ $t('workflowName') }}</label>
            <input id="workflow-name" v-model="draft.name" maxlength="100" class="field-control workflow-name" :disabled="!!busy">
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <span v-if="dirty" class="mr-1 text-xs text-amber-200">{{ $t('unsavedChanges') }}</span>
            <button type="button" class="workflow-button" :disabled="!!busy || !triggerReady || !hasActions || draftTestBlocked" @click="run('workflow')">{{ $t('testWholeWorkflow') }}</button>
            <button type="button" class="workflow-button" :disabled="!!busy || !dirty || !draft.name.trim()" @click="save()">{{ $t('saveDraft') }}</button>
            <span v-if="draftIsPublished" class="text-xs text-slate-400">{{ $t('published') }}</span>
            <button v-else type="button" class="primary" :disabled="!!busy || !draft.name.trim() || !triggerReady || !hasActions || draftTestBlocked"
              @click="publish">{{ current.enabled ? $t('publishChanges') : manualTrigger ? $t('publish') : $t('publishStart') }}</button>
          </div>
        </div>
      </header>

      <div v-if="stage === 'runs'" class="panel mx-auto max-w-3xl min-w-0 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <h2 ref="stageHeading" tabindex="-1" class="text-xl font-semibold text-white focus:outline-none">{{ $t('runHistory') }}</h2>
            <div class="flex flex-wrap gap-2">
              <button type="button" class="workflow-button" :disabled="!!busy" @click="review">{{ $t('reviewWorkflow') }}</button>
              <button type="button" class="workflow-button" :disabled="!!busy" @click="showHistory">{{ $t('refresh') }}</button>
            </div>
          </div>
          <p v-if="!history.length" class="text-sm text-slate-400">{{ $t('publishedRunsWillAppearHere') }}</p>
          <div v-else class="field-label">{{ $t('run') }}
            <AppSelect :label="$t('run')" :model-value="selectedRun?.id || ''" :options="runOptions"
              @update:model-value="selectedRun = history.find(item => item.id === $event) || null" />
          </div>
          <div v-if="selectedRun" class="space-y-2">
            <p class="text-xs text-slate-400">{{ $t('revision') }} {{ selectedRun.revision }} · {{ selectedRun.duration_ms }} ms</p>
            <details v-for="[id, item] in Object.entries(selectedRun.steps)" :key="id" class="detail">
              <summary>{{ item.name || (stepMap.get(id) ? label(stepMap.get(id)!) : id) }} · {{ runStatusLabel(item.status) }}<span v-if="item.duration_ms !== undefined"> · {{ item.duration_ms }} ms</span></summary>
              <p v-if="item.error" class="mt-2 text-xs text-rose-300">{{ item.error }}</p>
              <pre v-if="item.script_output" class="mt-2 max-h-48 overflow-auto whitespace-pre-wrap text-xs" :aria-label="$t('scriptOutput')">{{ item.script_output }}</pre>
              <pre v-if="item.inputs || item.output" class="mt-2 max-h-64 overflow-auto whitespace-pre-wrap break-all text-xs">{{ JSON.stringify({ inputs: item.inputs, output: item.output }, null, 2) }}</pre>
              <button v-if="item.status === 'failed' && stepMap.has(id)" type="button" class="secondary mt-2" :disabled="!!busy" @click="prepareReplay(id)">{{ $t('replayInDraft') }}</button>
            </details>
          </div>
          <section v-if="replay" class="space-y-3 rounded-lg border border-white/10 p-3">
            <h3 class="font-semibold">{{ $t('replayInDraft') }}</h3>
            <p class="text-xs text-slate-400">{{ $t('replayDescription') }}</p>
            <label class="field-label">{{ $t('replayInputs') }}<textarea v-model="replay.inputs" rows="4" class="field-control font-mono"></textarea></label>
            <label class="field-label">{{ $t('replaySample') }}<textarea v-model="replay.sample" rows="3" class="field-control font-mono"></textarea></label>
            <label class="field-label">{{ $t('replayFixtures') }}<textarea v-model="replay.fixtures" rows="4" class="field-control font-mono"></textarea></label>
            <button type="button" class="secondary" :disabled="!!busy" @click="replayStep">{{ $t('runReplay') }}</button>
            <pre v-if="replayResult" class="max-h-64 overflow-auto whitespace-pre-wrap text-xs">{{ JSON.stringify(replayResult.steps[replay.id] || replayResult.steps, null, 2) }}</pre>
          </section>
          <details v-if="revisions.length" class="detail">
            <summary>{{ $t('publishedRevisions') }}</summary>
            <ul class="mt-2 space-y-2">
              <li v-for="item in revisions" :key="item.revision" class="flex flex-wrap items-center justify-between gap-2 text-sm">
                <span>{{ $t('revision') }} {{ item.revision }}<template v-if="item.published_at"> · {{ new Date(item.published_at * 1000).toLocaleString(locale) }}</template></span>
                <button v-if="item.revision !== current.published_revision" type="button" class="secondary" :disabled="!!busy" @click="restoreRevision(item.revision)">{{ $t('restoreRevision') }}</button>
                <span v-else class="text-xs text-slate-400">{{ $t('published') }}</span>
              </li>
            </ul>
          </details>
      </div>

      <div v-if="stage !== 'runs'" class="workflow-board-bar">
        <div class="min-w-0">
          <h2 class="text-base font-semibold text-white">{{ $t('workflowCanvas') }}</h2>
          <p v-if="hasGaps" class="mt-1 text-xs text-amber-200">{{ $t('resolveWorkflowGaps') }}</p>
          <p v-if="invalidBindings.size" class="mt-1 text-xs text-amber-200">{{ $t('reviewInvalidWorkflowBindings') }}</p>
          <p v-if="invalidMerges.size" class="mt-1 text-xs text-amber-200">{{ $t('reviewMergeBranches') }}</p>
          <p v-if="hasEffects" class="mt-1 text-xs text-slate-400">{{ $t('testsExecuteDeviceActionsAndCanSend') }}</p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button v-if="trigger?.capability" type="button" class="workflow-button" :disabled="!!busy"
            @click="openStep(trigger.id)">{{ $t('editTrigger') }}</button>
          <button type="button" class="workflow-button" :disabled="!!busy" @click="showHistory">{{ $t('runHistory') }}</button>
        </div>
      </div>
      <section v-if="stage !== 'runs'" ref="workspace" class="workflow-workspace">
        <div class="min-w-0">
          <WorkflowCanvas :key="current.id" :steps="draft.steps" :selected="selectedId" :results="displayedResults"
            :step-progress="stepProgress"
            :label="label" :icon="stepIcon" :pins="showingLiveRun ? {} : draft.pins"
            :invalid-bindings="invalidBindings" :disabled="!!busy" :trigger-ready="triggerReady" :allow-add="triggerReady && !busy && draft.steps.length < 50"
            @select="selectCanvasStep" @edit="openStep" @remove="removeCanvasStep"
            @skip="removeCanvasStep($event, false)" @append="chooseAdd" @append-branch="chooseAddOnBranch"
            @insert="id => chooseAdd(stepMap.get(id)!.after!, id)"
            @move="(id, position) => { if (stepMap.get(id)) stepMap.get(id)!.position = position }" />
          <details class="workflow-log" :open="runLogOpen" @toggle="runLogOpen = ($event.currentTarget as HTMLDetailsElement).open">
            <summary>
              {{ $t(showingLiveRun ? 'latestWorkflowRun' : 'testResults') }}
              <span v-if="logEntries.length" class="ml-2 text-xs text-slate-400">{{ logEntries.length }}</span>
            </summary>
            <div v-if="loggedStep" class="workflow-log-body">
              <div class="workflow-log-list">
                <button v-for="item in logEntries" :key="item.id" type="button" class="picker-row"
                  :aria-pressed="loggedStep.id === item.id" @click="selectCanvasStep(item.id)">
                  <span class="min-w-0 break-words">{{ label(item) }}</span>
                  <span class="text-xs text-slate-400">{{ logStatus(item) }}</span>
                </button>
              </div>
              <section class="workflow-log-data" :aria-label="$t('stepResult')">
                <h3 class="mb-1 break-words text-sm font-semibold">{{ label(loggedStep) }}</h3>
                <p v-if="loggedPreview || loggedResult || loggedOutput" class="mb-2 text-xs text-slate-400">
                  {{ logStatus(loggedStep) }}<template v-if="!loggedPreview && loggedResult?.duration_ms !== undefined"> · {{ loggedResult.duration_ms }} ms</template>
                </p>
                <p v-if="loggedResult?.error" class="mb-2 break-words text-sm text-rose-300">{{ loggedResult.error }}</p>
                <pre v-if="loggedResult?.script_output" class="mb-2 whitespace-pre-wrap break-words text-xs">{{ loggedResult.script_output }}</pre>
                <WorkflowOutput v-if="loggedInspection !== null && typeof loggedInspection === 'object'"
                  :key="loggedStep.id" :step="loggedStep.id" :value="loggedInspection" />
                <ResultValue v-else-if="loggedInspection !== undefined" :value="loggedInspection" />
                <p v-else-if="loggedPreview" class="text-xs text-slate-400">{{ $t('theCurrentSampleDoesNotContainThis') }}</p>
                <WorkflowOutput v-else-if="loggedOutput"
                  :key="loggedStep.id" :step="loggedStep.id" :value="loggedOutput" />
                <p v-else-if="!loggedResult" class="text-xs text-slate-400">{{ $t('noStepResult') }}</p>
                <details v-if="loggedResult?.inputs" class="detail mt-2">
                  <summary>{{ $t('resolvedInputs') }}</summary>
                  <pre class="mt-2 whitespace-pre-wrap break-all text-xs">{{ JSON.stringify(loggedResult.inputs, null, 2) }}</pre>
                </details>
              </section>
            </div>
            <p v-else class="p-5 text-sm text-slate-400">{{ $t('noTestResults') }}</p>
          </details>
        </div>
      </section>

      <Teleport to="body">
      <Transition name="menu" @before-leave="element => element.setAttribute('inert', '')">
        <aside v-if="pickerOpen" class="workflow-picker" data-select-overlay aria-labelledby="workflow-picker-title" :inert="!!triggerSourceToCreate"
          @keydown.esc.stop="stage === 'pick' && pickerCategory ? backToPickerCategories() : dismissWorkflowDialog()">
          <header class="picker-header">
            <div class="min-w-0">
              <h2 id="workflow-picker-title" ref="pickerHeading" tabindex="-1" class="text-base font-semibold">
                {{ stage === 'pick' ? pickerCategory?.title || $t(addAt?.gap ? 'replaceWorkflowStep' : addAt?.before ? 'insertStep' : 'addStep')
                  : choosingTrigger ? $t('chooseATrigger') : triggerChoiceLabel }}
              </h2>
              <p v-if="stage === 'pick' && stepMap.get(addAt?.parent || '')" class="mt-1 break-words text-xs text-slate-400">
                {{ $t('runsAfter') }} {{ label(stepMap.get(addAt!.parent)!) }}
              </p>
            </div>
            <button type="button" class="secondary px-2 text-xl leading-none" :aria-label="$t('close')" :disabled="!!busy" @click="review">×</button>
          </header>
          <template v-if="stage === 'trigger' && trigger">
            <div :key="choosingTrigger ? 'trigger-list' : 'trigger-settings'" class="picker-content">
              <fieldset v-if="choosingTrigger" class="min-w-0 space-y-4" :disabled="!!busy">
                <input ref="pickerInput" v-model="pickerSearch" type="search" class="field-control"
                  :aria-label="$t('searchTriggers')" :placeholder="$t('searchTriggers')">
                <section v-for="group in triggerGroups" :key="group.title">
                  <h3 class="mb-1 text-xs font-semibold text-slate-400">{{ group.title }}</h3>
                  <div class="picker-options">
                    <button v-for="option in group.options" :key="option.value"
                      type="button" class="picker-row" :aria-pressed="triggerChoice === option.value" @click="selectTriggerDevice(option.value)">
                      <span class="picker-icon" aria-hidden="true">{{ option.icon }}</span>
                      <span class="min-w-0 flex-1 break-words">{{ option.label }}<small v-if="option.detail" class="block text-slate-400">{{ option.detail }}</small></span>
                      <span v-if="triggerChoice === option.value" aria-hidden="true">✓</span>
                    </button>
                  </div>
                </section>
                <section v-if="matchingReadingSourceTypes.length">
                  <h3 class="mb-1 text-xs font-semibold text-slate-400">{{ $t('createSourceForWorkflow') }}</h3>
                  <div class="picker-options">
                    <button v-for="source in matchingReadingSourceTypes" :key="source.kind" type="button" class="picker-row"
                      aria-haspopup="dialog" @click="triggerSourceToCreate = source">
                      <span class="picker-icon" aria-hidden="true">{{ workflowIcon('trigger', undefined, source.icon) }}</span>
                      <span class="min-w-0 flex-1 break-words">{{ $t('newTriggerSource', [source.name]) }}<small class="block text-slate-400">{{ $t('runsOnEachReading') }}</small></span>
                      <span aria-hidden="true">+</span>
                    </button>
                  </div>
                </section>
                <p v-if="!triggerGroups.length && !matchingReadingSourceTypes.length" class="text-sm text-slate-400">{{ $t('noMatchingSteps') }}</p>
                <NuxtLink v-if="!triggerDevices.length && !pickerSearch" to="/hardware" class="secondary">{{ $t('addADevice') }}</NuxtLink>
              </fieldset>
              <fieldset v-else class="min-w-0 space-y-4" :disabled="!!busy">
                <label class="field-label">{{ $t('stepName') }}
                  <input v-model="triggerName" maxlength="100" class="field-control" :placeholder="triggerChoiceLabel">
                </label>
                <div v-if="triggerEvents.length" class="field-label">{{ $t('event') }}
                  <AppSelect :label="$t('event')" :placeholder="$t('chooseAnEvent')" v-model="triggerEvent"
                    :options="triggerEvents.map(choice => ({ value: choice.name, label: choice.name === sampledReading ? $t('readingReceived') : choice.label }))" />
                </div>
                <p v-if="selectedEvent?.payload?.length" class="text-xs text-slate-400">
                  {{ $t('eventFields', [selectedEvent.payload.map(field => field.label || field.name).join(', ')]) }}
                </p>
                <template v-if="triggerChoice === '__schedule'">
                  <div class="field-label">{{ $t('scheduleFrequency') }}
                    <AppSelect :model-value="triggerSettings.mode" :label="$t('scheduleFrequency')"
                      :options="[{ value: 'interval', label: $t('repeatAtInterval') }, { value: 'daily', label: $t('dailyAt') }, { value: 'weekly', label: $t('weeklyAt') }, { value: 'monthly', label: $t('monthlyAt') }]"
                      @update:model-value="setScheduleMode" />
                  </div>
                  <div v-if="triggerSettings.mode === 'interval'" class="grid grid-cols-2 gap-3">
                    <label class="field-label">{{ $t('every') }}
                      <input :value="scheduleAmount" type="number" min="1" :max="scheduleUnits[scheduleUnit]" step="1" class="field-control"
                        @input="triggerSettings.amount = ($event.target as HTMLInputElement).valueAsNumber">
                    </label>
                    <div class="field-label">{{ $t('intervalUnit') }}
                      <AppSelect :model-value="scheduleUnit" @update:model-value="triggerSettings.unit = $event" :label="$t('intervalUnit')"
                        :options="Object.keys(scheduleUnits).map(value => ({ value, label: $t('intervalUnit_' + value) }))" />
                    </div>
                  </div>
                  <template v-else>
                    <div v-if="triggerSettings.mode === 'weekly'" class="field-label">{{ $t('scheduleWeekday') }}
                      <AppSelect :model-value="String(triggerSettings.weekday)" :label="$t('scheduleWeekday')" :options="weekdays"
                        @update:model-value="triggerSettings.weekday = Number($event)" />
                    </div>
                    <div v-if="triggerSettings.mode === 'monthly'" class="space-y-2">
                      <label class="field-label">{{ $t('scheduleMonthDay') }}
                        <input v-model.number="triggerSettings.day" type="number" min="1" max="31" step="1" class="field-control">
                      </label>
                      <p v-if="triggerSettings.day > 28" class="text-xs text-slate-400">{{ $t('scheduleSkipsShortMonths') }}</p>
                    </div>
                    <label class="field-label">{{ $t('localTime') }}<input v-model="triggerSettings.at" type="time" class="field-control"></label>
                    <label class="field-label">{{ $t('scheduleTimezone') }}<input v-model.trim="triggerSettings.timezone" placeholder="Europe/Berlin" class="field-control"></label>
                  </template>
                </template>
                <template v-else-if="triggerChoice === '__threshold'">
                  <AppSelect v-if="thresholdSourceTypes.length" :model-value="''" :label="$t('createSourceForWorkflow')" :placeholder="$t('createSourceForWorkflow')"
                    :options="thresholdSourceTypes.map(source => ({ value: source.kind, label: source.name }))"
                    @update:model-value="triggerSourceToCreate = thresholdSourceTypes.find(source => source.kind === $event)" />
                  <div class="grid gap-3 sm:grid-cols-2">
                    <div class="field-label">{{ $t('device') }}
                      <AppSelect :label="$t('device')" :model-value="thresholdDevice"
                        :options="numericDevices.map(device => ({ value: device.id, label: [device.name, sourceScopeLabel(device)].filter(Boolean).join(' · ') }))"
                        @update:model-value="thresholdDevice = $event; triggerSettings.port = ''" />
                    </div>
                    <div class="field-label">{{ $t('numericPort') }}
                      <AppSelect v-model="triggerSettings.port" :label="$t('numericPort')"
                        :options="thresholdPorts.map(port => ({ value: port.name, label: port.label || port.name }))" />
                    </div>
                    <div class="field-label">{{ $t('thresholdTrigger') }}
                      <AppSelect v-model="triggerSettings.direction" :label="$t('thresholdTrigger')"
                        :options="[{ value: 'above', label: $t('crossesAbove') }, { value: 'below', label: $t('crossesBelow') }]" />
                    </div>
                    <label class="field-label">{{ $t('thresholdValue') }}<input v-model.number="triggerSettings.value" type="number" step="any" class="field-control"></label>
                    <label class="field-label">{{ $t('thresholdReset') }}<input v-model.number="triggerSettings.reset" type="number" step="any" class="field-control"></label>
                    <label class="field-label">{{ $t('thresholdSampleInterval') }}<input  :value="triggerSettings.sample_seconds ?? 1" @input="triggerSettings.sample_seconds = ($event.target as HTMLInputElement).valueAsNumber" class="field-control" type="number" min="1" max="3600" /></label>
                    <label class="field-label">{{ $t('thresholdDuration') }}<input v-model.number="triggerSettings.seconds" type="number" min="0" max="86400" step="any" class="field-control"></label>
                  </div>
                </template>
                <template v-else-if="triggerChoice === '__mqtt_message'">
                  <label class="field-label">{{ $t('mqttTopic') }}<input v-model.trim="triggerSettings.topic" maxlength="512" class="field-control"></label>
                  <label class="flex gap-2 text-sm"><input v-model="triggerSettings.retained" type="checkbox">{{ $t('mqttRetained') }}</label>
                </template>
                <button v-else-if="triggerChoice === webhookTrigger" type="button" class="device-action" aria-haspopup="dialog"
                  @click="webhookDetailsOpen = true">{{ $t('webhookConnection') }}</button>
                <p v-else-if="triggerChoice === 'manual'" class="text-sm text-slate-400">{{ $t('useRunNowAfterPublishingTheWorkflow') }}</p>
                <button v-if="chosenTriggerSource && isSharedSource(chosenTriggerSource)" type="button" class="device-action"
                  aria-haspopup="dialog" @click="copyTriggerSource">{{ $t('copySourceToWorkflow') }}</button>
                <p v-if="triggerSourceChanged && triggerChoiceReady && triggerConsumers.length" class="text-sm text-amber-200">
                  {{ triggerChoice === 'manual' ? $t('manualRunsProvideAnEmptyTriggerPayload') : $t('theNewEventMayProvideDifferentFields') }}
                  {{ $t('reviewTheTriggerInputsUsedBy') }} {{ triggerConsumers.map(label).join(', ') }}.
                </p>
              </fieldset>
            </div>
            <div v-if="choosingTrigger && triggerChoiceLabel" class="stage-footer picker-footer">
              <button type="button" class="workflow-button" :disabled="!!busy" @click="choosingTrigger = false">{{ $t('back') }}</button>
            </div>
            <div v-else-if="!choosingTrigger" class="stage-footer picker-footer">
              <button type="button" class="workflow-button" :disabled="!!busy"
                @click="pickerSearch = ''; choosingTrigger = true">{{ $t('changeTrigger') }}</button>
              <button v-if="triggerReady && !manualTrigger && !triggerChanged" type="button" class="workflow-button" :disabled="!!busy"
                @click="stage = 'sample'; showSampleEditor = specialTriggerSet">{{ $t('editTriggerSample') }}</button>
              <button type="button" class="primary" :disabled="!triggerChoiceReady || !!busy" @click="applyTrigger()">
                {{ !trigger.capability ? $t('addTrigger') : triggerSourceChanged ? $t('replaceTrigger') : triggerChanged ? $t('applyTriggerSettings') : $t('done') }}
              </button>
            </div>
          </template>

          <div v-else-if="addAt" :key="pickerCategoryId" class="picker-content space-y-4">
            <button v-if="pickerCategory" type="button" class="secondary" @click="backToPickerCategories">
              <span aria-hidden="true">←</span> {{ $t('back') }}
            </button>
            <input ref="pickerInput" v-model="pickerSearch" type="search" class="field-control"
              :aria-label="$t('searchSteps')" :placeholder="$t('searchSteps')">
            <div v-if="addBranches.length && !addAt.before && !addAt.gap" class="field-label">{{ $t('branch') }}
              <AppSelect :label="$t('branch')" :model-value="newRoute" :options="addBranches" @update:model-value="newRoute = $event as Route" />
            </div>
            <template v-if="pickerCategory">
              <div v-if="pickerCategory.groups.length" class="space-y-2">
                <component :is="'name' in group ? 'details' : 'div'" v-for="group in pickerCategory.groups" :key="group.id"
                  class="picker-options" :open="'name' in group ? !!pickerSearch.trim() : undefined">
                  <summary v-if="'name' in group" class="picker-row picker-group">
                    <span class="min-w-0 break-words">{{ group.name }}</span>
                    <span class="picker-chevron" aria-hidden="true"></span>
                  </summary>
                  <button v-for="option in group.options" :key="option.id" type="button" class="picker-row"
                    :disabled="!!busy" @click="insertStep(option)">
                    <span class="picker-icon" aria-hidden="true">{{ option.icon }}</span>
                    <span class="min-w-0 flex-1">
                      <span class="block break-words">{{ option.title }}</span>
                      <span v-if="'detail' in option" class="mt-0.5 block break-words text-xs font-normal text-slate-400">{{ option.detail }}</span>
                    </span>
                    <span aria-hidden="true">+</span>
                  </button>
                </component>
              </div>
              <p v-else class="text-sm text-slate-400">{{ $t(pickerSearch.trim() ? 'noMatchingSteps' : 'noStepsInCategory') }}</p>
            </template>
            <div v-else-if="visiblePickerSections.length" class="picker-options">
              <button v-for="section in visiblePickerSections" :id="`step-picker-category-${section.id}`" :key="section.id"
                type="button" class="picker-row" :disabled="!!busy" @click="openPickerCategory(section.id)">
                <span class="picker-chevron" aria-hidden="true"></span>
                <span class="min-w-0 flex-1 break-words">{{ section.title }}</span>
              </button>
            </div>
            <p v-else class="text-sm text-slate-400">{{ $t('noMatchingSteps') }}</p>
          </div>
        </aside>
      </Transition>
      </Teleport>
      <SourceBuilder v-if="stage === 'trigger' && triggerSourceToCreate" ref="sourceBuilder" workflow-source
        :kind="triggerSourceToCreate.kind" :kind-name="triggerSourceToCreate.name" :kind-description="triggerSourceToCreate.description"
        :initial-name="newSourceName(triggerSourceCopy || triggerSourceToCreate)" :definition="triggerSourceToCreate" :copy-from="triggerSourceCopy"
        @saved="triggerSourceSaved" @close="closeTriggerSourceBuilder" />
    </template>

    <AppModalTransition>
      <AppModal v-if="webhookDetailsOpen && current" aria-labelledby="webhook-dialog-title"
        class="max-h-[calc(100dvh-1.5rem)] w-full max-w-xl overflow-auto rounded-2xl border border-slate-400/20 bg-dialog text-slate-200 shadow-2xl"
        @dismiss="webhookDetailsOpen = false">
        <header class="flex items-center justify-between gap-3 border-b border-slate-700 px-5 py-3">
          <h2 id="webhook-dialog-title" tabindex="-1" data-modal-focus class="text-xl font-semibold">{{ $t('webhookConnection') }}</h2>
          <button type="button" class="secondary px-2 text-xl leading-none" :aria-label="$t('close')"
            @click="webhookDetailsOpen = false">×</button>
        </header>
        <div class="p-5">
          <WorkflowWebhookRequest :url="webhookUrl" :token="current.webhook_trigger ? webhookConnection?.token : undefined"
            :published="current.webhook_trigger" :enabled="current.enabled" :busy="!!busy"
            @toggle-token="toggleWebhookToken(current.id)" />
        </div>
      </AppModal>
    </AppModalTransition>

    <AppModalTransition>
      <AppModal v-if="draft && current && workflowDialogOpen"
        class="w-full rounded-2xl border border-slate-400/20 bg-dialog text-slate-200 shadow-2xl"
        :class="stage === 'configure' ? 'h-[min(68rem,calc(100dvh-1.5rem))] max-w-[110rem]' : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-[44rem]'"
        aria-labelledby="workflow-dialog-title"
        @dismiss="dismissWorkflowDialog">
        <div class="workflow-dialog-shell">
          <header class="workflow-dialog-header">
            <div class="min-w-0 flex-1">
              <h2 id="workflow-dialog-title" ref="dialogHeading" data-modal-focus tabindex="-1" class="wrap-anywhere text-base font-semibold leading-tight text-white focus:outline-none">{{ selected && stage !== 'sample' ? label(selected) : $t('getASample') }}</h2>
              <p v-if="selected && (currentDevice || selectedSource) && stage === 'configure'" class="mt-0.5 break-words text-xs text-slate-400">
                {{ selectedSource?.name || currentDevice?.name }}
                <span v-if="selectedSource || currentSource" class="ml-1">· {{ $t(sharedSourceSettings ? 'sharedSource' : 'workflowLocalSource') }}</span>
              </p>
            </div>
            <div class="flex shrink-0 items-center gap-2">
              <button v-if="stage !== 'sample'" type="button" class="primary" :disabled="!!busy || sourceBuilder?.saving || pluginSettingsBlockRun || !canTestStep"
                @click="runSelectedStep()">
                {{ $t('runToHere') }}
              </button>
              <button type="button" class="rounded-lg px-2 py-1 text-xl text-slate-400 hover:bg-white/5" :aria-label="$t('closeWorkflowStep')" :disabled="!!busy" @click="dismissWorkflowDialog">×</button>
            </div>
          </header>
          <div v-if="busy || message || stepProgress.get(selectedId) === 'running'" role="status" class="workflow-dialog-status break-words text-sm"
            :class="stepProgress.get(selectedId) === 'running' ? 'text-emerald-300' : error ? 'text-rose-200' : 'text-slate-200'">
            {{ stepProgress.get(selectedId) === 'running' ? $t('runStatus.running') : busy ? `${busy}…` : message }}
          </div>

          <template v-if="stage === 'sample'">
            <div class="workflow-dialog-body space-y-4">
              <p class="text-sm text-slate-300">{{ $t('aSampleShowsWhichValuesYouCan') }}</p>
              <div v-if="sampleReady" class="space-y-3">
                <p class="text-sm text-emerald-200">{{ $t('sampleReady') }}</p>
                <details v-if="trigger" class="detail">
                  <summary>{{ $t('viewSample') }}</summary>
                  <WorkflowOutput class="mt-2" :key="trigger.id" :step="trigger.id" :value="sampleOutput(trigger)" />
                  <button type="button" class="secondary mt-2" :disabled="!!busy" @click="togglePin">{{ draft.pins[trigger.id] ? $t('unpinSample') : $t('pinSample') }}</button>
                </details>
              </div>
              <div class="flex flex-wrap items-center gap-3">
                <button v-if="webhookReceipt && canUseWebhookSample" type="button" class="device-action" :disabled="!!busy"
                  @click="useWebhookSample(webhookReceipt.payload)">{{ $t('useLatestWebhookRequest') }}</button>
                <button v-if="!specialTriggerSet" type="button" class="device-action" :disabled="!!busy || !triggerReady" @click="capture">{{ $t('captureNextEvent') }}</button>
                <button type="button" class="secondary" :disabled="!!busy" @click="showSampleEditor = !showSampleEditor">{{ showSampleEditor ? $t('hideJsonEditor') : $t('enterSampleJson') }}</button>
              </div>
              <div v-if="showSampleEditor" class="space-y-2">
                <label class="field-label">{{ $t('eventPayload') }}
                  <textarea v-model="sampleText" :placeholder="samplePlaceholder" rows="5" class="field-control font-mono text-xs" spellcheck="false"
                    :disabled="!!busy" @input="trigger && invalidate(trigger.id)" />
                </label>
                <button type="button" class="device-action" :disabled="!!busy" @click="run('step')">{{ $t('useSample') }}</button>
              </div>
            </div>
            <div class="stage-footer workflow-dialog-footer">
              <button type="button" class="secondary" :disabled="!!busy" @click="stage = 'trigger'">{{ $t('back') }}</button>
              <button type="button" class="primary" :disabled="!!busy" @click="review">{{ sampleReady ? $t('done') : $t('continueWithoutSample') }}</button>
            </div>
          </template>

          <template v-else-if="selected">
            <nav v-if="stage === 'configure'" class="workflow-pane-links" :aria-label="$t('workflowStepSections')">
              <button type="button" class="device-action" aria-controls="workflow-input-pane" @click="jumpToWorkflowPane('workflow-input-pane')">{{ $t('inputData') }}</button>
              <button type="button" class="device-action" aria-controls="workflow-settings-pane" @click="jumpToWorkflowPane('workflow-settings-pane')">{{ $t('settings') }}</button>
              <button type="button" class="device-action" aria-controls="workflow-output-pane" @click="jumpToWorkflowPane('workflow-output-pane')">{{ $t('output') }}</button>
            </nav>
            <div class="workflow-dialog-setup" :class="{ 'workflow-dialog-split': stage === 'configure' }">
              <template v-if="stage === 'configure'">
                <section id="workflow-input-pane" tabindex="-1" aria-labelledby="workflow-input-data" class="workflow-dialog-inputs space-y-3">
                  <h3 id="workflow-input-data" class="step-pane-title">{{ inspecting ? $t('chooseOutputToShow') : choosingComparisonValue ? $t('valueToCheck') : scriptedStep && !buildingConditionData ? $t('chooseDataForJavascript') : $t('inputData') }}</h3>
                  <template v-if="selected.kind === 'merge'">
                    <p class="text-sm text-slate-400">{{ $t('mergeBranchesBehavior') }}</p>
                    <p v-if="mergePrimary" class="text-sm">{{ $t('mergePrimaryBranch', [label(mergePrimary)]) }}</p>
                    <fieldset class="space-y-2" :disabled="!!busy">
                      <legend class="mb-2 text-sm font-medium">{{ $t('mergeAdditionalBranches') }}</legend>
                      <AppSwitch v-for="source in mergeChoices" :key="source.id"
                        :model-value="source.connected" @update:model-value="toggleMergeSource(source.id, $event)">
                        {{ source.label }}<span v-if="!source.available" class="text-amber-200"> · {{ $t('mergeBranchUnavailable') }}</span>
                      </AppSwitch>
                      <p v-if="!mergeChoices.length" class="text-sm text-slate-400">{{ $t('noMergeBranches') }}</p>
                    </fieldset>
                  </template>
                  <template v-else-if="previousInputStep">
                    <p class="text-xs text-slate-400">{{ $t('from') }} {{ label(previousInputStep) }}</p>
                    <details v-if="canEditPreviousSample" class="detail">
                      <summary>{{ $t('enterSampleJson') }}</summary>
                      <label class="field-label mt-2">{{ $t('eventPayload') }}
                        <textarea v-model="sampleText" :placeholder="samplePlaceholder" rows="5" class="field-control font-mono text-xs" spellcheck="false"
                          :disabled="!!busy" @input="trigger && invalidate(trigger.id)" />
                      </label>
                    </details>
                    <button v-if="canCapturePreviousSample" type="button" class="device-action text-xs" :disabled="!!busy" @click="capture">
                      {{ $t('captureNextEvent') }}
                    </button>
                    <p v-if="canCapturePreviousSample && capability(previousInputStep)?.sample_from_outputs
                      && !previousOutput && !sampleText.trim()" class="text-xs text-slate-400">{{ $t('captureOrEnterTriggerSample') }}</p>
                    <p v-if="results[previousInputStep.id]?.status === 'skipped'" class="text-xs text-slate-400">{{ $t('thisSampleTookADifferentBranchThe') }}</p>
                    <div>
                      <WorkflowOutput :key="previousInputStep.id" :step="previousInputStep.id"
                        :value="previousOutput ?? declaredOutput(previousInputStep)" :fields-only="!previousOutput"
                        :selected-binding="visibleBinding ? bindingKey(visibleBinding) : undefined"
                        map @pick="pickOutput" />
                    </div>
                    <p v-if="picked" class="break-words text-xs text-emerald-200">
                      {{ $t(comparisonEditor ? 'selectedComparisonOutputHint' : 'selectedOutputHint', [pathLabel(picked.$ref.path) || $t('wholeOutput')]) }}
                    </p>
                  </template>
                  <p v-else class="text-sm text-slate-400">{{ $t('noPreviousStepOutputs') }}</p>
                </section>
                <section id="workflow-settings-pane" tabindex="-1" :aria-label="$t('settings')" class="workflow-dialog-settings workflow-dialog-body space-y-4">
                  <fieldset class="min-w-0" :disabled="!!busy || sourceBuilder?.saving">
                    <WorkflowStepSettings :key="selected.id" :step="selected" :label="label(selected)" :branches="parentBranches"
                      :actions="actionOptions"
                      @rename="selected.name = $event" @branch="changeBranch" @action="setCapability" />
                  </fieldset>
                  <button v-if="usesPluginForm && sharedSourceSettings" type="button" class="device-action" :disabled="!!busy"
                    @click="copySourceToWorkflow">{{ $t('copySourceToWorkflow') }}</button>
                  <p v-if="selectedSource?.copyFrom && currentDefinition?.kind === 'file_logger'" class="text-xs text-slate-400">
                    {{ $t('copiedLoggerPathHint') }}
                  </p>
                  <SourceBuilder v-if="selected.kind === 'action' && currentDefinition" v-show="usesPluginForm"
                    ref="sourceBuilder" :key="selectedSource?.copyFrom ? selected.id + '-copy' : selected.id"
                    :device="selectedSource ? undefined : currentDevice" :kind="currentDefinition.kind"
                    :initial-name="selectedSource?.name" :workflow-source="!!selectedSource" :copy-from="selectedSource?.copyFrom"
                    :shared-source="sharedSourceSettings"
                    :kind-name="currentDefinition.name" :kind-description="currentDefinition.description"
                    :definition="currentDefinition" :workflow-output="stepOutput" :disabled="!!busy" embedded
                    :action-fields="inputFields" :action-inputs="selected.inputs" :input-errors="stepInputErrors"
                    :binding-choices="bindingChoices" :picked="picked" :binding-label="bindingLabel" :resolve-sample="pluginInputSample" :can-run="canTestStep"
                    @input="setInput" @run="runSelectedStep()"
                    @settings-pending="instanceSettingsPending = $event" @saved="sourceSaved" />
                  <h3 v-if="!usesPluginForm && !comparisonEditor && selected.kind !== 'merge'" class="step-pane-title">{{ $t('stepParameters') }}</h3>
                  <p v-if="recordingReading" class="text-xs text-slate-400">{{ $t('recordCurrentReadingHint') }}</p>
                  <p v-if="hasGapOnPath" class="text-xs text-amber-200">{{ $t('resolveWorkflowGaps') }}</p>
                  <p v-if="invalidFields.length" role="status" class="text-xs text-amber-200">{{ $t('reviewInvalidWorkflowBindings') }}</p>
                  <p v-if="invalidMerges.has(selected.id)" class="text-xs text-amber-200">{{ $t('reviewMergeBranches') }}</p>
                  <p v-if="pluginSettingsBlockRun" class="text-xs text-amber-200">{{ $t('savePluginSettingsBeforeRunning') }}</p>
                  <div v-if="selected.kind === 'if'" class="condition-type">
                    <span class="text-xs font-medium text-slate-200">{{ $t('conditionType') }}</span>
                    <AppSelect class="comparison-select" :label="$t('conditionType')" :model-value="selected.condition_mode || 'comparison'"
                      :options="conditionModes" :disabled="!!busy" @update:model-value="setConditionMode($event as ConditionMode)" />
                  </div>

                  <fieldset class="min-w-0 space-y-4" :disabled="!!busy || sourceBuilder?.saving">
                    <template v-if="selected.kind === 'show'">
                      <div class="field-label" @dragover="allowShownOutputDrop" @drop="dropShownOutput">
                        {{ $t('outputToShow') }}
                        <AppSelect :label="$t('outputToShow')" :model-value="shownBinding ? bindingKey(shownBinding) : ''"
                          :options="bindingChoices" :disabled="!bindingChoices.length" :placeholder="(shownBinding && bindingLabel(shownBinding)) || $t('choosePreviousStepOutput')"
                          @update:model-value="setInput('value', bindingChoices.find(choice => choice.value === $event)?.binding)" />
                      </div>
                    </template>
                    <section v-if="comparisonEditor && !javascriptCondition" class="comparison-fields space-y-3" :aria-label="$t('inputs')">
                      <WorkflowValue v-if="sharedValueCondition && inputFields[0]" :key="selected.id" embedded compact
                        :field="inputFields[0]" :model-value="selected.inputs.value" :choices="bindingChoices"
                        :picked="picked" :binding-label="bindingLabel" :error="stepInputErrors.value"
                        @update:model-value="setInput('value', $event)" />
                      <div v-for="row in comparisonRows" :key="`${selected.id}-${row.right.name}`"
                        :class="(row.case || row.rule) && 'space-y-2 rounded-lg border border-slate-700/60 p-2.5'">
                        <div v-if="row.case || row.rule" class="comparison-case-header">
                          <input v-if="row.case" v-model="row.case.name" class="field-control"
                            maxlength="60" :aria-label="$t('caseName', [row.number])"
                            :placeholder="$t('caseValue', [row.number])" @input="invalidate(selected.id)">
                          <span v-else class="text-sm font-medium">{{ $t('rule') }} {{ row.number }}</span>
                          <button v-if="row.case" type="button" class="workflow-button workflow-button-danger comparison-remove"
                            :disabled="(selected.cases?.length || 0) <= 1 || draft.steps.some(step => step.after === selected?.id && step.route === row.case.id)"
                            :aria-label="$t('removeCaseValue', [row.number])" :title="$t('removeCaseValue', [row.number])"
                            @click="removeCase(row.case.id)"><span aria-hidden="true">×</span></button>
                          <button v-else-if="(selected.rules?.length || 0) > 1" type="button" class="workflow-button workflow-button-danger comparison-remove"
                            :aria-label="$t('removeRuleValue', [row.number])" :title="$t('removeRuleValue', [row.number])"
                            @click="removeRule(row.rule.id)"><span aria-hidden="true">×</span></button>
                        </div>
                        <div class="comparison-row" :class="{ 'comparison-row-with-left': row.left }">
                          <WorkflowValue v-if="row.left" embedded compact :field="row.left"
                            :model-value="selected.inputs[row.left.name]" :choices="bindingChoices" :picked="picked"
                            :binding-label="bindingLabel" :error="stepInputErrors[row.left.name]"
                            @update:model-value="setInput(row.left.name, $event)" />
                          <div class="space-y-1">
                            <span class="flex min-h-8 items-center text-xs font-medium text-slate-200">{{ $t('comparison') }}</span>
                            <AppSelect class="comparison-select" :model-value="row.comparison.comparison || 'eq'"
                              :label="row.case ? $t('caseComparison', [row.number]) : row.rule ? $t('ruleValueComparison', [row.number]) : $t('comparison')"
                              :options="comparisonOptions" @update:model-value="row.comparison.comparison = $event; invalidate(selected.id)" />
                          </div>
                          <WorkflowValue embedded compact :field="row.right"
                            :model-value="selected.inputs[row.right.name]" :choices="bindingChoices" :picked="picked"
                            :binding-label="bindingLabel" :error="stepInputErrors[row.right.name]"
                            @update:model-value="setInput(row.right.name, $event)" />
                        </div>
                      </div>
                      <div v-if="groupedCondition || sharedValueCondition || caseCondition" class="flex flex-wrap items-center gap-x-3 gap-y-1">
                        <button v-if="groupedCondition" type="button" class="workflow-button workflow-button-accent comparison-add"
                          :disabled="(selected.rules?.length || 0) >= 20" @click="addRule">
                          <span aria-hidden="true">+</span> {{ $t('addRule') }}
                        </button>
                        <template v-else>
                          <button type="button" class="workflow-button workflow-button-accent comparison-add"
                            :disabled="(selected.cases?.length || 0) >= 20" @click="addCase">
                            <span aria-hidden="true">+</span> {{ $t('addCase') }}
                          </button>
                          <p class="text-xs text-slate-400">{{ $t('theFirstMatchingCaseRunsIfNo') }}</p>
                        </template>
                      </div>
                    </section>
                    <section v-else-if="inputFields.length && !usesPluginForm" class="space-y-2" :aria-label="$t('inputs')">
                      <h4 v-if="!inspecting && selected.kind !== 'if'" class="text-sm font-semibold text-slate-100">{{ $t('inputs') }}</h4>
                      <template v-for="field in inputFields" :key="`${selected.id}-${selected.capability}-${field.name}`">
                        <WorkflowInputRow :field="field" :model-value="selected.inputs[field.name]" :choices="field.literalOnly ? [] : bindingChoices"
                          :picked="field.literalOnly ? null : picked" :binding-label="bindingLabel"
                          :open="expandedFields.has(field.name)" :error="stepInputErrors[field.name]"
                          :clear-label="selected.kind === 'action' && field.required === false ? $t('resetInput') : undefined"
                          :required="needsValue(field)" :removable="selected.kind === 'fields'"
                          @toggle="setInputExpanded(field.name, $event)" @update:model-value="setInput(field.name, $event)" @remove="removeField(field.name)" />
                      </template>
                      <p v-if="selected.kind === 'foreach'" class="text-xs text-slate-400"><i18n-t scope="global" keypath="loopBranchHint"><template #each><strong>{{ $t('forEveryItem') }}</strong></template><template #next><strong>{{ $t('afterTheLoop') }}</strong></template></i18n-t></p>
                    </section>
                    <p v-else-if="selected.kind === 'action' && !currentDefinition && capability(selected)" class="text-sm text-slate-400">{{ $t('thisActionHasNoInputs') }}</p>
                    <div v-if="scriptedStep" class="space-y-2">
                      <h4 class="text-sm font-semibold">{{ transformStep ? $t('javascriptTransform') : $t('javascriptCondition') }}</h4>
                      <p v-if="conditionBinding && conditionSource" class="break-words text-xs text-emerald-200">
                        {{ $t('passing') }} {{ label(conditionSource) }} · {{ pathLabel(conditionBinding.$ref.path) || $t('wholeOutput') }} {{ $t('as') }} <code>data</code><span v-if="conditionValueType"> ({{ conditionValueType }})</span>.
                      </p>
                      <JsCodeEditor :model-value="selected.condition_js || ''" :label="transformStep ? $t('javascriptTransform') : $t('javascriptCondition')" described-by="condition-help"
                        :max-length="20000" :placeholder="transformStep ? 'function transform(data) {\n  return data;\n}' : 'function condition(data) {\n  return data?.items?.some(item => item.active) ?? false;\n}'"
                        @update:model-value="selected.condition_js = $event; invalidate(selected.id)" />
                      <p v-if="transformStep" id="condition-help" class="text-xs text-slate-400"><i18n-t scope="global" keypath="transformCodeHint"><template #transform><code>transform(data)</code></template><template #result><code>result.value</code></template></i18n-t></p>
                      <p v-else id="condition-help" class="text-xs text-slate-400"><i18n-t scope="global" keypath="conditionCodeHint"><template #condition><code>function condition(data)</code></template><template #true><code>true</code></template><template #false><code>false</code></template><template #object><strong>{{ $t('buildObject') }}</strong></template><template #data><code>data</code></template></i18n-t></p>
                      <p v-if="conditionMissingSources.length" class="text-xs text-slate-400">
                        {{ $t('thisStepNeedsOutputFrom') }} {{ conditionMissingSources.map(label).join(', ') }}.
                      </p>
                    </div>
                    <div v-if="selected.kind === 'fields'" class="flex gap-2">
                      <input v-model="fieldName" :aria-label="$t('newOutputFieldName')" class="field-control" :placeholder="$t('fieldName')" @keydown.enter.prevent="addField">
                      <button type="button" class="device-action whitespace-nowrap" @click="addField">{{ $t('addField') }}</button>
                    </div>
                  </fieldset>
                </section>
              </template>

              <section id="workflow-output-pane" tabindex="-1" class="workflow-dialog-body workflow-dialog-output space-y-3" :aria-label="$t('output')"
                @dragover="allowShownOutputDrop" @drop="dropShownOutput">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <h3 class="step-pane-title">{{ $t('output') }}</h3>
                  <button v-if="stepOutput && selected.kind !== 'foreach'" type="button" class="secondary" :disabled="!!busy" @click="togglePin">{{ draft.pins[selected.id] ? $t('unpinOutput') : $t('pinOutput') }}</button>
                </div>
                <p v-if="selected.kind === 'foreach'" class="text-xs text-slate-400">{{ $t('testingThisLoopRunsItsPerItem') }}</p>
                <p v-else-if="iterationPath.length" class="text-xs text-slate-400">{{ $t('testingThisStepAlsoRunsEarlierSteps') }}</p>
                <p v-else-if="selected.kind === 'action' && !inspectsOutput(selected) && !draft.pins[selected.id]" class="text-xs text-slate-400">{{ $t('testingThisStepRunsTheDeviceAction') }}</p>
                <div v-if="runResult || stepOutput || inspectionResult !== undefined" class="space-y-3">
                  <p v-if="draft.pins[selected.id]" class="text-xs text-emerald-200">{{ $t('pinnedForDraftTests') }}</p>
                  <p v-if="runResult?.error" class="break-words text-sm text-rose-300">{{ runResult.error }}</p>
                  <p v-else-if="failedConditionPrerequisite" class="break-words text-sm text-rose-300">
                    {{ label(failedConditionPrerequisite) }} {{ $t('failed') }} {{ results[failedConditionPrerequisite.id]?.error }}
                  </p>
                  <p v-else-if="runResult?.status === 'skipped'" class="text-sm text-slate-400">{{ $t('skippedOnThisRun') }}</p>
                  <pre v-if="runResult?.script_output" class="max-h-48 overflow-auto whitespace-pre-wrap text-xs" :aria-label="$t('scriptOutput')">{{ runResult.script_output }}</pre>
                  <WorkflowOutput v-if="inspectionResult !== null && typeof inspectionResult === 'object'"
                    :key="selected.id" :step="selected.id" :value="inspectionResult" />
                  <ResultValue v-else-if="inspectionResult !== undefined" :value="inspectionResult" />
                  <ResultValue v-else-if="transformStep && stepOutput?.result && Object.hasOwn(stepOutput.result, 'value')" :value="stepOutput.result.value" />
                  <p v-else-if="(sharedValueCondition || caseCondition) && stepOutput?.result?.case" class="rounded-lg border border-slate-700/60 p-3 text-sm">
                    {{ $t('takesThe') }} <strong>{{ branchLabel(selected, stepOutput.result.branch) || stepOutput.result.case }}</strong> {{ $t('branch2') }}
                  </p>
                  <p v-else-if="selected.kind === 'if' && typeof stepOutput?.result?.matched === 'boolean'" class="rounded-lg border border-slate-700/60 p-3 text-sm">
                    {{ $t('takesThe') }} <strong>{{ stepOutput.result.matched ? $t('true') : $t('false') }}</strong> {{ $t('branch2') }}
                  </p>
                  <WorkflowOutput v-else-if="stepOutput && selected.id !== inspectionPreviewId" :key="selected.id" :step="selected.id" :value="stepOutput" />
                  <details v-if="runResult?.inputs" class="detail"><summary>{{ $t('resolvedInputs') }}</summary>
                    <pre class="mt-2 max-h-64 overflow-auto whitespace-pre-wrap break-all text-xs">{{ JSON.stringify(runResult.inputs, null, 2) }}</pre>
                  </details>
                </div>
                <section v-else-if="inspecting && shownBinding" class="space-y-2 rounded-lg border border-slate-700/60 p-3" :aria-label="$t('resultPreview')">
                  <h4 class="text-sm font-semibold text-slate-100">{{ $t('resultPreview') }}</h4>
                  <p v-if="shownSource" class="break-words text-xs text-slate-400">{{ label(shownSource) }} · {{ pathLabel(shownBinding.$ref.path) || $t('wholeOutput') }}</p>
                  <WorkflowOutput v-if="shownSource && shownSample !== null && typeof shownSample === 'object'"
                    :key="shownSource.id" :step="shownSource.id" :value="shownSample" />
                  <ResultValue v-else-if="shownSource && shownSample !== undefined" :value="shownSample" />
                  <p v-else-if="!shownSource" class="text-xs text-slate-400">{{ $t('choosePreviousStepOutput') }}</p>
                  <p v-else-if="showNeedsEarlierRun" class="text-xs text-slate-400">{{ $t('runThisPathToGetTheResult') }}</p>
                  <p v-else class="text-xs text-slate-400">{{ $t('theCurrentSampleDoesNotContainThis') }}</p>
                </section>
                <p v-else class="text-sm text-slate-400">{{ $t('noStepOutput') }}</p>
              </section>
            </div>
            <div class="stage-footer workflow-dialog-footer">
              <div class="flex flex-wrap items-center gap-2">
                <button v-if="selected.after && !selectedSource?.copyFrom" type="button" class="device-action text-rose-300! hover:text-rose-200! disabled:opacity-40"
                  :disabled="!!busy || sourceBuilder?.saving || (instanceSettingsPending && !selectedSource)" @click="removeStep()">{{ $t('removeStep') }}</button>
                <button v-if="stage === 'test'" type="button" class="device-action disabled:opacity-40" :disabled="!!busy"
                  @click="stage = 'configure'; openDefaultInputs()">{{ $t('back') }}</button>
                <button v-else type="button" class="device-action disabled:opacity-40" :disabled="!!busy" @click="dismissWorkflowDialog">{{ $t('backToWorkflow') }}</button>
              </div>
              <div class="ml-auto flex min-w-0 flex-wrap items-center justify-end gap-2">
                <button type="button" class="device-action disabled:opacity-40" :disabled="!!busy || instanceSettingsPending || !!selectedSource || draft.steps.length >= 50" @click="appendAfterSelected">
                  {{ $t('addNextStep') }}
                </button>
                <button v-if="nextSteps.length === 1" type="button" class="primary" :disabled="!!busy || instanceSettingsPending || !!selectedSource" @click="openStep(nextSteps[0]!.id)">
                  {{ $t('goToNextStep') }}
                </button>
                <AppSelect v-else-if="nextSteps.length > 1" model-value="" :label="$t('goToNextStep')" :placeholder="$t('goToNextStep')"
                  :options="nextStepOptions" :disabled="!!busy || instanceSettingsPending || !!selectedSource" class="mt-0! w-52! max-w-full" @update:model-value="openStep" />
                <button type="button" class="device-action device-action-on disabled:opacity-40"
                  :disabled="!!busy || sourceBuilder?.saving || !draft.name.trim()
                    || !(dirty || needsSourceSave) || (needsSourceSave && !sourceBuilder?.canSave)"
                  @click="save()">{{ $t(usesPluginForm ? 'saveChanges' : 'saveDraft') }}</button>
              </div>
            </div>
          </template>
        </div>
      </AppModal>
    </AppModalTransition>



  </section>
</template>

<style scoped>
.primary {
  border-radius: .5rem;
  background: var(--color-emerald-300);
  color: var(--primary-ink);
  padding: .55rem .9rem;
  font-size: .875rem;
  font-weight: 650;
}
.primary:hover:not(:disabled) { background: var(--color-emerald-200); }
.primary:disabled, .secondary:disabled { opacity: .45; cursor: not-allowed; }
.secondary { color: var(--color-slate-300); font-size: .875rem; }
.secondary:hover:not(:disabled) { color: var(--color-emerald-200); }
.workflow-status { display: inline-flex; align-items: center; gap: .4rem; padding: .25rem .55rem; border-radius: 9999px; color: var(--color-slate-300); background: rgb(148 163 184 / .1); font-size: .75rem; }
.workflow-status-running { color: var(--color-emerald-200); background: color-mix(in srgb, var(--color-emerald-300) 12%, transparent); }
.workflow-status-running::before { content: ''; width: .4rem; height: .4rem; border-radius: 50%; background: currentColor; }
.workflow-button {
  display: inline-flex; min-height: 2.25rem; align-items: center; justify-content: center;
  border: 1px solid rgb(var(--overlay-rgb) / .12); border-radius: .55rem;
  background: rgb(var(--overlay-rgb) / .035); padding: .38rem .7rem;
  color: var(--color-slate-200); font-size: .8rem; font-weight: 550; text-align: center;
}
.workflow-button:hover:not(:disabled) { border-color: rgb(var(--brand-rgb) / .4); background: rgb(var(--brand-rgb) / .08); }
.workflow-button:disabled { opacity: .46; }
.workflow-button-accent { color: var(--active-ink); background: rgb(var(--brand-rgb) / .09); border-color: rgb(var(--brand-rgb) / .23); }
.workflow-button-danger { color: var(--color-rose-300); }
.workflow-button-danger:hover:not(:disabled) { border-color: color-mix(in srgb, var(--color-rose-300) 36%, transparent); background: rgb(251 113 133 / .08); }
.workflow-list, .workflow-editor-header {
  overflow: hidden; border: 1px solid rgb(var(--overlay-rgb) / .11);
  border-radius: 1rem; background: var(--color-panel);
}
.workflow-list-filter { padding: .85rem 1rem; background: rgb(var(--overlay-rgb) / .025); }
.workflow-list-row { display: grid; min-width: 0; gap: .45rem; border-top: 1px solid rgb(var(--overlay-rgb) / .09); padding: .7rem .85rem; }
.workflow-list-open {
  display: flex; min-width: 0; align-items: center; gap: .75rem;
  border-radius: .65rem; padding: .42rem .6rem; text-align: left;
}
.workflow-list-open:hover { background: rgb(var(--brand-rgb) / .075); color: var(--active-ink); }
.workflow-list-icon {
  display: grid; width: 2.25rem; height: 2.25rem; flex: none; place-items: center;
  border: 1px solid rgb(var(--brand-rgb) / .18); border-radius: .6rem;
  background: rgb(var(--brand-rgb) / .09); color: var(--active-ink);
}
.workflow-list-actions { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem; padding-inline: .6rem; }
@media (min-width: 42rem) {
  .workflow-list-row { grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 1rem; }
}
.workflow-editor-bar, .workflow-toolbar, .workflow-board-bar {
  display: flex; min-width: 0; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: .65rem 1rem; padding: .85rem 1rem;
}
.workflow-editor-bar { background: rgb(var(--overlay-rgb) / .024); }
.workflow-toolbar { border-top: 1px solid rgb(var(--overlay-rgb) / .09); padding: 1rem; }
.workflow-identity { display: grid; width: min(100%, 25rem); min-width: 0; gap: .25rem; }
.workflow-name { margin: 0; font-size: 1.15rem; font-weight: 600; }
.workflow-board-bar {
  margin-block-end: 0; border: 1px solid var(--color-slate-700); border-bottom: 0;
  border-radius: .9rem .9rem 0 0; background: var(--color-dialog);
}
.workflow-workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  overflow: hidden;
  border: 1px solid var(--color-slate-700);
  border-radius: 0 0 .9rem .9rem;
  background: var(--color-dialog);
}
.workflow-picker {
  position: fixed;
  inset: 0 0 0 auto;
  z-index: 50;
  display: flex;
  flex-direction: column;
  width: min(100%, clamp(17rem, 27vw, 22rem));
  border-left: 1px solid var(--color-slate-700);
  background: var(--color-dialog);
  box-shadow: var(--shadow-2xl);
}
.picker-header {
  display: flex;
  flex: none;
  align-items: flex-start;
  justify-content: space-between;
  gap: .5rem;
  padding: .9rem 1rem;
  border-bottom: 1px solid var(--color-slate-700);
}
.picker-content { flex: 1; min-height: 0; overflow: auto; overscroll-behavior: contain; padding: 1rem; }
.picker-footer { flex: none; padding: .75rem 1rem; flex-wrap: wrap; }
.step-pane-title {
  color: var(--color-slate-300);
  font-size: .75rem;
  font-weight: 650;
}
.picker-options {
  width: 100%;
  overflow: hidden;
  border: 1px solid var(--color-slate-700);
  border-radius: .55rem;
}
.picker-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: .6rem;
  width: 100%;
  padding: .6rem .75rem;
  color: var(--color-slate-100);
  text-align: left;
  font-size: .85rem;
  font-weight: 550;
}
.picker-icon { flex: none; width: 1.5rem; color: var(--active-ink); text-align: center; font-size: 1rem; line-height: 1; }
.picker-group { cursor: pointer; list-style: none; }
.picker-group::-webkit-details-marker { display: none; }
.picker-chevron {
  flex: none;
  width: .45rem;
  height: .45rem;
  margin-right: .25rem;
  border: solid var(--color-slate-400);
  border-width: 0 1.5px 1.5px 0;
  transform: rotate(-45deg);
}
details[open] > .picker-group .picker-chevron { transform: rotate(45deg); }
.picker-row + .picker-row { border-top: 1px solid var(--color-slate-700); }
.picker-row:hover:not(:disabled), .picker-row[aria-pressed="true"] { background: var(--color-raised); color: var(--color-emerald-300); }
.picker-row:disabled { opacity: .45; cursor: not-allowed; }
.picker-row:focus-visible { outline-offset: -2px; }
.workflow-log { border-top: 1px solid var(--color-slate-700); }
.workflow-log > summary { cursor: pointer; padding: .65rem 1rem; font-size: .85rem; }
.workflow-log-body { border-top: 1px solid var(--color-slate-700); }
.workflow-log-list { max-height: 14rem; overflow: auto; }
.workflow-log-data { min-width: 0; max-height: 22rem; overflow: auto; padding: .85rem; }
@media (min-width: 48rem) {
  .workflow-log-body { display: grid; grid-template-columns: minmax(10rem, 1fr) minmax(0, 2fr); }
  .workflow-log-list { max-height: 22rem; border-right: 1px solid var(--color-slate-700); }
}
.stage-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  column-gap: .8rem;
  row-gap: .55rem;
  border-top: 1px solid rgb(71 85 105 / .55);
  padding-top: .5rem;
}
.stage-footer > .primary:last-child { margin-left: auto; }
.workflow-dialog-shell {
  --dialog-padding: clamp(.75rem, 1.2vw, 1.125rem);
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: clip;
  border-radius: inherit;
}
.workflow-dialog-header {
  flex: none;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: .35rem .75rem;
  padding: .375rem var(--dialog-padding);
  border-bottom: 1px solid rgb(71 85 105 / .55);
  background: rgb(var(--overlay-rgb) / .025);
}
.workflow-dialog-status {
  flex: none;
  padding: .375rem var(--dialog-padding);
  border-bottom: 1px solid rgb(71 85 105 / .55);
}
.workflow-dialog-body, .workflow-dialog-inputs {
  min-width: 0;
  padding: var(--dialog-padding);
}
.workflow-dialog-body, .workflow-dialog-setup {
  min-height: 0;
  overflow: auto;
  overscroll-behavior: contain;
}
.workflow-dialog-setup, .workflow-dialog-setup > section {
  scrollbar-width: thin;
  scrollbar-color: var(--color-slate-600) transparent;
}
.workflow-dialog-setup > section:focus-visible {
  outline: 1px solid rgb(var(--brand-rgb) / .45);
  outline-offset: -2px;
}
.workflow-dialog-shell > .workflow-dialog-body,
.workflow-dialog-shell > .workflow-dialog-setup { flex: 1; }
.workflow-dialog-setup > .workflow-dialog-body { overflow: visible; }
.workflow-dialog-settings :deep(.scrollable-preview) {
  max-height: none;
  overflow: visible;
}
.workflow-dialog-settings :deep(pre.scrollable-preview) {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
@supports (field-sizing: content) {
  .workflow-dialog-settings :deep(textarea.field-control) {
    field-sizing: content;
    min-height: 6rem;
    resize: none;
  }
}
.comparison-fields { container-type: inline-size; }
.condition-type {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .5rem .75rem;
}
.condition-type .comparison-select { width: min(100%, 13rem); }
.comparison-case-header {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  column-gap: .5rem;
  min-height: 2rem;
}
.comparison-case-header .field-control {
  max-width: 13rem;
  min-height: 2rem;
  margin-top: 0;
  padding-block: .35rem;
}
.comparison-remove {
  display: grid;
  place-items: center;
  width: 2rem;
  height: 2rem;
  min-height: 2rem;
  padding: 0;
  font-size: 1.15rem;
  line-height: 1;
}
.comparison-add {
  display: inline-flex;
  align-items: center;
  gap: .4rem;
}
.comparison-add > span { font-size: 1rem; line-height: 1; }
.workflow-dialog-settings .comparison-fields :deep(.compact-value-control) {
  min-height: 2rem;
  max-height: 6rem;
  margin-top: 0;
  padding-block: .35rem;
}
.comparison-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: .5rem;
}
.comparison-select { margin-top: 0; }
.comparison-select :deep(.app-select-trigger) {
  min-height: 2rem;
  padding: .3rem .6rem;
  border-color: rgb(var(--overlay-rgb) / .2);
  background: var(--color-raised);
}
.comparison-select :deep(.app-select-trigger:hover),
.comparison-select :deep(.app-select-trigger:focus-visible) {
  border-color: rgb(var(--accent-rgb) / .55);
}
@container (min-width: 24rem) {
  .comparison-row { grid-template-columns: minmax(8rem, 11rem) minmax(0, 1fr); align-items: start; }
  .comparison-row-with-left { grid-template-columns: minmax(0, 1fr); }
}
@container (min-width: 32rem) {
  .comparison-row-with-left { grid-template-columns: minmax(0, 1fr) minmax(8rem, 11rem) minmax(0, 1fr); }
}
.workflow-dialog-inputs, .workflow-dialog-settings {
  border-bottom: 1px solid rgb(71 85 105 / .55);
}
.workflow-dialog-inputs, .workflow-dialog-output {
  background: rgb(2 6 23 / .16);
}
.workflow-pane-links {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  flex: none;
  gap: .35rem;
  padding: .5rem var(--dialog-padding);
  border-bottom: 1px solid rgb(71 85 105 / .55);
}
.workflow-pane-links > button { justify-content: center; min-width: 0; white-space: normal; }
.workflow-dialog-footer {
  flex: none;
  flex-wrap: wrap;
  padding: .5rem var(--dialog-padding);
  background: rgb(var(--overlay-rgb) / .025);
}
@media (min-width: 48rem) {
  .workflow-dialog-split {
    display: grid;
    grid-template-columns: minmax(11rem, 26%) minmax(0, 1fr);
    grid-template-areas: 'inputs settings' 'inputs output';
    grid-template-rows: max-content max-content;
    align-content: start;
  }
  .workflow-dialog-inputs {
    grid-area: inputs;
    border-bottom: 0;
    border-right: 1px solid rgb(71 85 105 / .55);
  }
  .workflow-dialog-settings { grid-area: settings; }
  .workflow-dialog-split > .workflow-dialog-output { grid-area: output; }
}
@media (min-width: 72rem) {
  .workflow-pane-links { display: none; }
  .workflow-dialog-split {
    grid-template-columns: clamp(13rem, 18vw, 19rem) minmax(0, 1fr) clamp(13rem, 18vw, 19rem);
    grid-template-areas: 'inputs settings output';
    grid-template-rows: minmax(0, 1fr);
    overflow: clip;
  }
  .workflow-dialog-split > .workflow-dialog-body, .workflow-dialog-split > .workflow-dialog-inputs {
    overflow: auto;
    overscroll-behavior: contain;
  }
  .workflow-dialog-settings { border-bottom: 0; }
  .workflow-dialog-output { border-left: 1px solid rgb(71 85 105 / .55); }
}
@media (max-width: 31rem) {
  .workflow-dialog-footer > div { margin-left: 0; justify-content: flex-start; }
}
.detail { border: 1px solid rgb(71 85 105 / .55); border-radius: .5rem; padding: .6rem .75rem; }
.detail summary { cursor: pointer; font-size: .8rem; color: var(--color-slate-300); }
</style>
