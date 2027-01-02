import { formSample, formTrigger, isFormLayout, respondentPath } from '~/utils/forms';
import { canvasLayout, canvasPosition } from '~/utils/workflowCanvas';
import { automationQuery } from '~/utils/automationLocation';
import {
  definitionFor,
  deviceNameTaken,
  usesDataSourcesPage,
  numericDevicePorts,
  publishedSourcePorts,
  usePinpilot,
  type Device,
  type DeviceDefinition,
} from '~/composables/usePinpilot';
import {
  bindingFor,
  bindingKey,
  bindingValue,
  isManualTrigger,
  pathLabel,
  readDraggedOutput,
  usesSharedValue,
  useWorkflowLabels,
  workflowIcon,
  workflowOutputDragType,
  type ActiveWorkflowRun,
  type Binding,
  type ConditionMode,
  type FieldChoice,
  type OutputPath,
  type Route,
  type StepPosition,
  type StepKind,
  type StepRun,
  type Workflow,
  type WorkflowDraft,
  type WorkflowRun,
  type WorkflowStep,
} from '~/utils/workflow';
import type { InjectionKey } from 'vue';
import type { Focusable, WorkflowStage } from '~/types/workflowEditor';

const workflowEditorKey: InjectionKey<ReturnType<typeof useWorkflowEditor>> =
  Symbol('useWorkflowEditor');

export function useWorkflowEditorContext() {
  const editor = inject(workflowEditorKey);
  if (!editor)
    throw new Error('useWorkflowEditorContext requires useWorkflowEditor');
  return editor;
}

export function useWorkflowEditor() {
  const { locale, t } = useI18n();
  const { branchLabel, branchOptions, stepLabel, runStatusLabel } =
    useWorkflowLabels();

  const store = usePinpilot();
  const { forms, refresh: refreshForms } = useWorkflowForms();
  function workflowForm(id: string) {
    return forms.value.find((form) => form.id === id);
  }
  function formDesign(id: string) {
    const form = workflowForm(id);
    return form?.published ?? form?.draft;
  }
  function isEventOrFormWait(step: WorkflowStep) {
    return step.kind === 'wait_event' || step.kind === 'wait_form';
  }
  const workflows = toRef(store, 'workflows');
  const workflowSearch = ref('');
  const visibleWorkflows = computed(() => {
    const query = workflowSearch.value.trim().toLocaleLowerCase(locale.value);
    return workflows.value.filter((item) =>
      item.draft.name.toLocaleLowerCase(locale.value).includes(query),
    );
  });
  const route = useRoute();
  const router = useRouter();
  const current = ref<Workflow | null>(null);
  const testProgress = ref<{ workflowId: string; id: string }>();
  const stepProgress = computed(() => {
    const steps = new Map<string, 'running' | 'finished'>();
    const workflowId = current.value?.id;
    if (!workflowId) return steps;
    for (const event of Object.values(store.workflowStepProgress)) {
      const matchesTest =
        testProgress.value?.workflowId === workflowId &&
        event.progress_id === testProgress.value.id;
      if (event.workflow_id !== workflowId && !matchesTest) continue;
      if (event.running || !steps.has(event.step_id))
        steps.set(event.step_id, event.running ? 'running' : 'finished');
    }
    return steps;
  });
  const draft = ref<WorkflowDraft | null>(null);
  const selectedId = ref('');
  const addAt = ref<{
    parent: string;
    before?: string;
    gap?: string;
    position?: StepPosition;
  } | null>(null);
  const pickerSearch = ref('');
  const pickerCategoryId = ref('');
  const newRoute = ref<Route>('true');
  const stage = ref<WorkflowStage>('review');
  const pendingSource = ref<{
    stepId: string;
    definition: DeviceDefinition;
    name: string;
    copyFrom?: Device;
    originalInputs?: WorkflowStep['inputs'];
    replacement?: { node: WorkflowStep; routes: Map<string, Route> };
  }>();
  const sourceBuilder = ref<{
    save: () => Promise<boolean>;
    canSave: boolean;
    saving: boolean;
  }>();
  const showSampleEditor = ref(false);
  const expandedFields = ref(new Set<string>());
  const conditionModes = computed(() => [
    { value: 'comparison', label: t('compareValues') },
    { value: 'all', label: t('allRulesMatch') },
    { value: 'any', label: t('anyRuleMatches') },
    { value: 'cases', label: t('conditionCases') },
    { value: 'match', label: t('matchOneValue') },
    { value: 'javascript', label: 'JavaScript' },
  ]);
  const comparisonOptions = computed(() => [
    { value: 'eq', label: t('equals') },
    { value: 'ne', label: t('doesNotEqual') },
    { value: 'gt', label: t('greaterThan') },
    { value: 'ge', label: t('atLeast') },
    { value: 'lt', label: t('lessThan') },
    { value: 'le', label: t('atMost') },
  ]);
  const stageHeading = ref<Focusable | null>(null);
  const dialogHeading = ref<{ focus: (options?: FocusOptions) => void } | null>(null);
  const pickerOpen = computed(
    () => ['trigger', 'sample', 'pick'].includes(stage.value),
  );
  const workflowDialogOpen = computed(
    () =>
      !!draft.value && ['sample', 'configure', 'test'].includes(stage.value),
  );
  const pickerHeading = ref<HTMLHeadingElement | null>(null);
  const pickerInput = ref<Focusable | null>(null);
  const workspace = ref<HTMLElement | null>(null);
  let pickerOpener: HTMLElement | null = null;
  const runLogOpen = ref(false);
  const logStep = ref('');
  const liveRun = ref<WorkflowRun>();
  const latestTestRun = ref<WorkflowRun>();
  const activeRun = ref<ActiveWorkflowRun | null>(null);
  const clockSeconds = ref(Date.now() / 1000);
  const showingLiveRun = ref(false);
  const displayedResults = computed(() =>
    showingLiveRun.value && liveRun.value ? liveRun.value.steps : results.value,
  );
  const displayedRun = computed(() => showingLiveRun.value ? liveRun.value : latestTestRun.value);
  const inspectionPreviewId = ref('');
  const logEntries = computed(() => draft.value?.steps ?? []);
  const loggedStep = computed(
    () =>
      stepMap.value.get(logStep.value) ??
      selected.value ??
      logEntries.value.find(
        (step) => displayedResults.value[step.id]?.status === 'failed',
      ) ??
      (showingLiveRun.value
        ? logEntries.value.find(
            (step) =>
              inspectsOutput(step) && displayedResults.value[step.id]?.output,
          )
        : undefined) ??
      logEntries.value
        .filter((step) => displayedResults.value[step.id])
        .at(-1) ??
      logEntries.value[0],
  );
  const loggedResult = computed(() =>
    loggedStep.value ? displayedResults.value[loggedStep.value.id] : undefined,
  );
  const loggedPreview = computed(
    () =>
      !!loggedStep.value &&
      !showingLiveRun.value &&
      loggedStep.value.id === inspectionPreviewId.value,
  );
  const loggedOutput = computed(() => {
    const step = loggedStep.value;
    if (!step || showingLiveRun.value) return loggedResult.value?.output;
    return (
      draft.value?.pins[step.id] ??
      loggedResult.value?.output ??
      sampleOutput(step)
    );
  });
  const loggedInspection = computed(() =>
    showingLiveRun.value && !loggedOutput.value
      ? undefined
      : inspectionValue(loggedStep.value, loggedOutput.value),
  );
  function logStatus(step: WorkflowStep) {
    const result = displayedResults.value[step.id];
    if (!showingLiveRun.value) {
      if (step.id === inspectionPreviewId.value) return t('resultPreview');
      if (draft.value?.pins[step.id]) return runStatusLabel('pinned');
    }
    return result ? runStatusLabel(result.status) : t('noStepResult');
  }
  const picked = ref<Binding | null>(null);
  const sampleText = ref('');
  const eventTestRoutes = ref<Record<string, string>>({});
  const eventSampleText = ref<Record<string, string>>({});
  const eventWaitSteps = computed(
    () => draft.value?.steps.filter(isEventOrFormWait) ?? [],
  );
  const fieldName = ref('');
  const outputs = ref<Record<string, Record<string, any>>>({});
  const results = ref<Record<string, StepRun>>({});
  const history = ref<WorkflowRun[]>([]);
  const revisions = ref<{ revision: number; published_at: number }[]>([]);
  const selectedRun = ref<WorkflowRun | null>(null);
  const replay = ref<{
    id: string;
    inputs: string;
    fixtures: string;
    sample: string;
  }>();
  const replayResult = ref<WorkflowRun>();
  const busy = ref('');
  const message = ref('');
  const error = ref(false);
  const { ask } = useAppConfirm();

  const selected = computed(() =>
    draft.value?.steps.find((step) => step.id === selectedId.value),
  );
  const javascriptCondition = computed(
    () =>
      selected.value?.kind === 'if' &&
      selected.value.condition_mode === 'javascript',
  );
  const transformStep = computed(() => selected.value?.kind === 'transform');
  const scriptedStep = computed(
    () => javascriptCondition.value || transformStep.value,
  );
  const groupedCondition = computed(
    () =>
      selected.value?.kind === 'if' &&
      ['all', 'any'].includes(selected.value.condition_mode || ''),
  );
  const caseCondition = computed(
    () =>
      selected.value?.kind === 'if' &&
      selected.value.condition_mode === 'cases',
  );
  const sharedValueCondition = computed(() => usesSharedValue(selected.value));
  const comparisonEditor = computed(
    () => selected.value?.kind === 'if' || selected.value?.kind === 'switch',
  );
  const trigger = computed(() =>
    draft.value?.steps.find((step) => step.kind === 'trigger'),
  );
  const specialTriggerSet = computed(() =>
    specialTriggers.includes(trigger.value?.capability || ''),
  );
  const triggerReady = computed(
    () => manualTrigger.value || !!capability(trigger.value),
  );
  const manualTrigger = computed(() => isManualTrigger(trigger.value));
  const triggerChoice = ref('');
  const triggerName = ref('');
  const choosingTrigger = ref(true);
  const triggerEvent = ref('');
  const triggerSettings = ref<Record<string, any>>({});
  const thresholdDevice = ref('');
  const triggerSourceToCreate = ref<DeviceDefinition>();
  const triggerSourceCopy = ref<Device>();
  const sampledReading = '__sampled_reading';
  const webhookTrigger = '__webhook_received';
  const webhookSend = '__webhook_send';
  const webhookConnection = ref<{
    workflowId: string;
    url: string;
    token: string;
  }>();
  const webhookDetailsOpen = ref(false);
  const webhookOrigin = ref('');
  const webhookUrl = computed(() =>
    webhookConnection.value?.workflowId === current.value?.id &&
    webhookConnection.value
      ? webhookConnection.value.url
      : `${webhookOrigin.value}/api/webhooks/${current.value?.id || ''}`,
  );
  const webhookReceipt = computed(() =>
    store.webhookReceipts.find(
      (item) => item.workflow_id === current.value?.id,
    ),
  );
  const canUseWebhookSample = computed(
    () =>
      trigger.value?.capability === webhookTrigger &&
      !draft.value?.pins[trigger.value.id],
  );
  const subworkflowDefaultsText = ref('{}');
  const subworkflowDefaults = computed(() => {
    try {
      const value = JSON.parse(subworkflowDefaultsText.value);
      return value && typeof value === 'object' && !Array.isArray(value)
        ? value
        : undefined;
    } catch {
      return undefined;
    }
  });
  const specialTriggers = [
    '__subworkflow',
    '__schedule',
    '__threshold',
    '__mqtt_message',
    webhookTrigger,
    formTrigger,
  ];
  const specialLabels: Record<string, string> = {
    __subworkflow: 'subworkflowTrigger',
    __schedule: 'scheduledTrigger',
    __threshold: 'thresholdTrigger',
    __mqtt_message: 'mqttTrigger',
    [webhookTrigger]: 'webhookReceived',
    [formTrigger]: 'forms.trigger',
  };
  const scheduleUnits = { seconds: 604800, minutes: 10080, hours: 168 };
  const scheduleUnit = computed(
    () =>
      (triggerSettings.value.unit ?? 'minutes') as keyof typeof scheduleUnits,
  );
  const scheduleAmount = computed(
    () => triggerSettings.value.amount ?? triggerSettings.value.minutes,
  );
  const weekdays = computed(() => {
    const format = new Intl.DateTimeFormat(locale.value, {
      weekday: 'long',
      timeZone: 'UTC',
    });
    return Array.from({ length: 7 }, (_, index) => ({
      value: String(index),
      label: format.format(Date.UTC(2024, 0, 1 + index)),
    }));
  });
  const createdDeviceIds = reactive(new Set<string>());
  const dirty = computed(
    () =>
      !!current.value &&
      (createdDeviceIds.size > 0 ||
        JSON.stringify(current.value.draft) !== JSON.stringify(draft.value)),
  );
  const draftIsPublished = computed(
    () =>
      !!current.value?.published_revision &&
      current.value.published_revision === current.value.revision &&
      !dirty.value,
  );
  const runResult = computed(() =>
    inspectsOutput(selected.value)
      ? displayedResults.value[selectedId.value]
      : results.value[selectedId.value],
  );
  const stepOutput = computed(() => {
    const id = selectedId.value;
    if (showingLiveRun.value && inspectsOutput(selected.value))
      return runResult.value?.output;
    if (selected.value?.kind === 'trigger') return sampleOutput(selected.value);
    return (
      draft.value?.pins[id] ?? runResult.value?.output ?? outputs.value[id]
    );
  });
  const stepMap = computed(
    () => new Map(draft.value?.steps.map((step) => [step.id, step]) || []),
  );
  const currentDevice = computed(() =>
    store.devices.find((device) => device.id === selected.value?.device_id),
  );
  const selectedSource = computed(() =>
    pendingSource.value?.stepId === selectedId.value
      ? pendingSource.value
      : undefined,
  );
  const currentDefinition = computed(
    () =>
      selectedSource.value?.definition ??
      definitionFor(store.board, currentDevice.value),
  );
  const currentSource = computed(() =>
    currentDevice.value && usesDataSourcesPage(currentDevice.value, store.board)
      ? currentDevice.value
      : undefined,
  );
  function isSharedSource(source: Device) {
    return (
      !source.workflow_only ||
      workflows.value.some(
        (workflow) =>
          workflow.id !== current.value?.id &&
          (workflow.draft.steps.some((step) => step.device_id === source.id) ||
            workflow.published_device_ids?.includes(source.id)),
      )
    );
  }
  const sharedSourceSettings = computed(
    () =>
      !!currentSource.value &&
      !selectedSource.value &&
      isSharedSource(currentSource.value),
  );
  function sourceScopeLabel(source: Device) {
    if (!usesDataSourcesPage(source, store.board)) return '';
    return t(isSharedSource(source) ? 'sharedSource' : 'workflowLocalSource');
  }
  const instanceSettingsPending = ref(false);
  const recordReading = '__record_reading';
  const recordingReading = computed(
    () => selected.value?.capability === recordReading,
  );
  const usesPluginForm = computed(
    () =>
      selected.value?.kind === 'action' &&
      !!currentDefinition.value &&
      !recordingReading.value,
  );
  const needsSourceSave = computed(
    () =>
      usesPluginForm.value &&
      (instanceSettingsPending.value || !!selectedSource.value),
  );
  const pluginSettingsBlockRun = computed(
    () =>
      usesPluginForm.value &&
      instanceSettingsPending.value &&
      !selectedSource.value,
  );

  function capabilities(step: WorkflowStep | undefined) {
    if (!step) return [];
    const device = store.devices.find((item) => item.id === step.device_id);
    const definition = definitionFor(store.board, device);
    if (step.kind === 'call') {
      const signature = workflows.value.find(
        (item) => item.id === step.capability,
      )?.subworkflow;
      return signature
        ? [
            {
              name: step.capability,
              label: signature.name,
              parameters: Object.entries(signature.inputs).map(
                ([name, value]) => ({
                  name,
                  label: name,
                  type: 'json',
                  raw_text: true,
                  required: false,
                  default: value,
                }),
              ),
              result: signature.outputs.map((name) => ({ name })),
            },
          ]
        : [];
    }
    if (step.kind === 'wait_form' || (step.kind === 'trigger' && step.capability === formTrigger)) {
      const form = formDesign(step.inputs.form_id);
      return form ? [{
        name: step.capability,
        label: t(step.kind === 'wait_form' ? 'forms.waitSource' : 'forms.trigger'),
        payload: form.fields.filter((field) => !isFormLayout(field)).map((field) => ({
          name: field.key, label: field.label,
        })),
      }] : [];
    }
    if (step.kind !== 'trigger' && step.kind !== 'wait_event') {
      if (pendingSource.value?.stepId === step.id)
        return sourceActions(pendingSource.value.definition);
      if (step.capability === '__state_machine_event')
        return [machineEventAction.value];
      if (step.capability === '__mqtt_publish') return [mqttAction.value];
      if (step.capability === webhookSend) return [webhookAction.value];
      return deviceActions(device);
    }
    const special = step.capability || '';
    if (step.kind === 'trigger' && specialTriggers.includes(special)) {
      const fields =
        special === '__subworkflow'
          ? Object.keys(step.inputs)
          : special === '__schedule'
            ? ['scheduled_at']
            : special === '__threshold'
              ? ['value', 'port', 'unit', 'threshold']
              : special === webhookTrigger
                ? []
                : ['topic', 'text', 'json', 'retained'];
      return [
        {
          name: special,
          label: t(specialLabels[special]!),
          payload: fields.map((name) => ({ name })),
        },
      ];
    }
    return (
      definition?.events?.map((event) =>
        event.name === sampledReading
          ? { ...event, label: t('readingReceived') }
          : event,
      ) || []
    );
  }
  function capability(step: WorkflowStep | undefined): any {
    return capabilities(step).find((item) => item.name === step?.capability);
  }
  const actionOptions = computed(() =>
    capabilities(selected.value).map((choice) => ({
      value: choice.name,
      label: choice.label,
    })),
  );
  function inspectsOutput(step: WorkflowStep | undefined) {
    return (
      step?.kind === 'show' ||
      (step?.kind === 'action' && !!capability(step)?.inspection_only)
    );
  }
  function label(step: WorkflowStep) {
    if (isManualTrigger(step)) return step.name || t('manual');
    if (isEventOrFormWait(step)) return step.name || stepLabel(step.kind);
    if (step.kind === 'trigger' && step.capability === formTrigger)
      return step.name || t('forms.trigger');
    const sourceName =
      step.kind === 'trigger' && step.capability === sampledReading
        ? store.devices.find((device) => device.id === step.device_id)?.name
        : undefined;
    return (
      step.name ||
      sourceName ||
      capability(step)?.label ||
      (step.kind === 'trigger' ? t('chooseATrigger') : stepLabel(step.kind))
    );
  }
  function stepIcon(step: WorkflowStep) {
    const device = store.devices.find((item) => item.id === step.device_id);
    const definition =
      pendingSource.value?.stepId === step.id
        ? pendingSource.value.definition
        : definitionFor(store.board, device);
    return workflowIcon(step.kind, step.capability, definition?.icon);
  }
  function announce(text: string, failed = false) {
    message.value = text;
    error.value = failed;
  }
  watch([message, error], ([text, failed], _, onCleanup) => {
    if (!text || failed || workflowDialogOpen.value) return;
    const timeout = setTimeout(() => announce(''), 4500);
    onCleanup(() => clearTimeout(timeout));
  });
  watch(workflowDialogOpen, () => announce(''));
  function explain(cause: any): string {
    const detail = cause?.data?.detail;
    return typeof detail === 'string'
      ? detail
      : Array.isArray(detail)
        ? detail.map((item) => item.msg).join('. ')
        : cause?.message || t('operationFailed');
  }
  const {
    primaryAncestors,
    ancestors,
    loopScope,
    outputOrigin,
    defaultOutputBinding,
    predecessors,
    previousInputStep,
    hasGaps,
    hasGapOnPath,
    mergeSourceOptions,
    invalidMerges,
    mergeChoices,
    mergePrimary,
    toggleMergeSource,
    containsInvalidBinding,
    activeStepInputs,
    invalidBindings,
    invalidFields,
    stepInputErrors,
    draftTestBlocked: graphTestBlocked,
    nextSteps,
    nextStepOptions,
    iterationPath,
    addBranches,
    parentBranches,
  } = useWorkflowGraph({
    draft,
    selected,
    selectedId,
    stepMap,
    runResult,
    addAt,
    label,
    invalidate,
  });

  function numericPorts(device?: Device) {
    return numericDevicePorts(store.board, device);
  }
  function sourceActions(definition?: DeviceDefinition) {
    return (definition?.actions ?? [])
      .filter((action) => !action.hidden)
      .map((action) =>
        action.name === '__read_state'
          ? { ...action, label: t('readCurrentState') }
          : action,
      );
  }
  function deviceActions(device?: Device) {
    const actions = sourceActions(definitionFor(store.board, device));
    const ports = numericPorts(device);
    return ports.length
      ? [
          ...actions,
          {
            name: recordReading,
            label: t('recordReading'),
            result: [{ name: 'value', type: 'number' }],
            parameters: [
              {
                name: 'port',
                label: t('numericPort'),
                type: 'text',
                required: true,
                options: ports.map((port) => ({
                  value: port.name,
                  label: port.label || port.name,
                })),
              },
            ],
          },
        ]
      : actions;
  }
  const machineEventAction = computed(() => ({
    name: '__state_machine_event',
    label: t('smSend'),
    result: [{ name: 'accepted', type: 'boolean' }],
    parameters: [
      {
        name: 'machine_id',
        label: t('smMachines'),
        type: 'text',
        required: true,
        literalOnly: true,
        options: (store.stateMachines ?? []).map(
          (item: { id: string; draft: { name: string } }) => ({
            value: item.id,
            label: item.draft.name,
          }),
        ),
      },
      { name: 'event', label: t('smEvent'), type: 'text', required: true },
      {
        name: 'payload',
        label: t('smPayload'),
        type: 'object',
        bind_entries: true,
        required: false,
      },
    ],
  }));
  const mqttAction = computed(() => ({
    name: '__mqtt_publish',
    label: t('mqttPublish'),
    result: [{ name: 'topic', type: 'text' }],
    parameters: [
      { name: 'topic', label: t('mqttTopic'), type: 'text', required: true },
      {
        name: 'payload',
        label: t('mqttPayload'),
        type: 'json',
        raw_text: true,
        nullable: true,
        required: true,
      },
    ],
  }));
  const webhookAction = computed(() => ({
    name: webhookSend,
    label: t('sendWebhook'),
    result: [{ name: 'status_code', type: 'integer' }],
    parameters: [
      {
        name: 'url',
        label: t('destinationUrl'),
        type: 'text',
        required: true,
        literalOnly: true,
      },
      {
        name: 'body',
        label: t('webhookBody'),
        type: 'json',
        raw_text: true,
        nullable: true,
        bind_entries: true,
        required: false,
      },
      {
        name: 'headers',
        label: t('webhookHeaders'),
        type: 'object',
        bind_entries: true,
        required: false,
      },
      {
        name: 'credential_id',
        label: t('savedBearerToken'),
        type: 'text',
        saved_credential: true,
        literalOnly: true,
        required: false,
      },
    ],
  }));
  const workflowDevices = computed(() => {
    const used = new Set([
      ...(draft.value?.steps.map((step) => step.device_id) ?? []),
      ...(current.value?.draft.steps.map((step) => step.device_id) ?? []),
      ...(current.value?.published_device_ids ?? []),
    ]);
    return store.devices.filter(
      (device) =>
        !device.workflow_only ||
        used.has(device.id) ||
        createdDeviceIds.has(device.id),
    );
  });
  function analogEndpoints(device: Device) {
    const hardware =
      store.board?.devices.find((definition) => definition.kind === device.kind)
        ?.hardware_interface ??
      definitionFor(store.board, device)?.hardware_interface;
    return (
      hardware?.endpoints.filter((endpoint) =>
        endpoint.capabilities.includes('analog_read'),
      ) ?? []
    );
  }
  const thresholdDevices = computed(() =>
    workflowDevices.value.filter(
      (device) => numericPorts(device).length || analogEndpoints(device).length,
    ),
  );
  const thresholdTarget = computed(() =>
    thresholdDevices.value.find(
      (device) => device.id === thresholdDevice.value,
    ),
  );
  const thresholdPorts = computed(() => numericPorts(thresholdTarget.value));
  const selectedThresholdPort = computed(() =>
    thresholdPorts.value.find(
      (port) => port.name === triggerSettings.value.port,
    ),
  );
  const thresholdInterface = computed(() => {
    const device = thresholdTarget.value;
    if (
      device &&
      analogEndpoints(device).some(
        (endpoint) =>
          !thresholdPorts.value.some((port) => port.name === endpoint.id),
      )
    )
      return device;
  });
  const continuousThresholdInterval = computed(() => {
    const measurement = definitionFor(
      store.board,
      thresholdTarget.value,
    )?.actions?.find(
      (action) => action.always_sample && action.sample_interval_ms,
    );
    return measurement?.sample_interval_ms
      ? measurement.sample_interval_ms / 1000
      : undefined;
  });
  const triggerDevices = computed(() =>
    workflowDevices.value.filter(
      (device) => definitionFor(store.board, device)?.events?.length,
    ),
  );
  const waitDeviceOptions = computed(() =>
    triggerDevices.value.map((device) => ({
      value: device.id,
      label: device.name,
    })),
  );
  const allowFormWait = computed(() => trigger.value?.capability !== '__subworkflow');
  function eventWaitReady(step: WorkflowStep) {
    const seconds = step.inputs.seconds;
    const form = step.kind === 'wait_form';
    return (!form || allowFormWait.value) && !!capability(step) &&
      (seconds === null || (Number.isFinite(seconds) && seconds >= 1));
  }
  const incompleteEventWait = computed(() =>
    eventWaitSteps.value.some((step) => !eventWaitReady(step)),
  );
  const formPublicationRequired = computed(() =>
    draft.value?.steps.some((step) =>
      (step.kind === 'wait_form' || step.capability === formTrigger) &&
      step.inputs.form_id && !workflowForm(step.inputs.form_id)?.published,
    ) ?? false,
  );
  const draftTestBlocked = computed(() =>
    graphTestBlocked.value || incompleteEventWait.value || formPublicationRequired.value,
  );
  function setWaitSource(kind: string) {
    const step = selected.value;
    if (!step || !isEventOrFormWait(step) || step.kind === kind) return;
    if (kind !== 'wait_event' && kind !== 'wait_form') return;
    if (kind === 'wait_form' && !allowFormWait.value) return;
    const { seconds } = step.inputs;
    step.kind = kind;
    step.device_id = null;
    step.capability = null;
    step.inputs = seconds === undefined ? {} : { seconds };
    delete eventSampleText.value[step.id];
    delete eventTestRoutes.value[step.id];
    delete draft.value?.pins[step.id];
    invalidate(step.id);
  }
  function setWaitDevice(id: string) {
    const step = selected.value;
    if (step?.kind !== 'wait_event' || step.device_id === id) return;
    step.device_id = id;
    const events = capabilities(step);
    setWaitEvent(events.length === 1 ? events[0]!.name : null);
  }
  function setWaitEvent(event: string | null) {
    const step = selected.value;
    if (step?.kind !== 'wait_event') return;
    step.capability = event;
    delete eventSampleText.value[step.id];
    delete draft.value?.pins[step.id];
    invalidate(step.id);
  }
  const waitingMessage = computed(() => {
    const waiting = activeRun.value?.waiting;
    if (!waiting) return '';
    if (!waiting.event) return t('forms.waiting');
    const device = store.devices.find((item) => item.id === waiting.device_id);
    const event = definitionFor(store.board, device)?.events?.find(
      (item) => item.name === waiting.event,
    );
    return t('workflowWaitingForEvent', {
      device: device?.name || waiting.device_id,
      event: event?.name === sampledReading
        ? t('readingReceived')
        : event?.label || waiting.event,
    });
  });
  const triggerFormLink = computed(() => {
    const row = current.value;
    const form = row?.form_trigger ? workflowForm(row.form_trigger) : undefined;
    return row?.enabled && form?.key
      ? respondentPath({ workflow: row.id, key: form.key }, form.origin)
      : '';
  });
  const waitFormLink = computed(() => activeRun.value?.form_invite
    ? respondentPath({ invite: activeRun.value.form_invite }, activeRun.value.form_origin)
    : '');
  function updateWaitForm(id: string) {
    if (selected.value?.kind !== 'wait_form') return;
    const step = selected.value;
    setInput('form_id', id);
    eventSampleText.value[step.id] = JSON.stringify(formSample(formDesign(id)), null, 2);
    delete draft.value?.pins[step.id];
  }
  function waitFormSample(step: WorkflowStep) {
    return JSON.stringify(formSample(formDesign(step.inputs.form_id)), null, 2);
  }
  const waitSecondsRemaining = computed(() => {
    const deadline = activeRun.value?.waiting?.deadline;
    return deadline == null ? null : Math.max(0, Math.ceil(deadline - clockSeconds.value));
  });
  const chosenTriggerSource = computed(() =>
    workflowDevices.value.find(
      (device) =>
        device.id ===
          (triggerChoice.value === '__threshold'
            ? thresholdDevice.value
            : triggerChoice.value) && usesDataSourcesPage(device, store.board),
    ),
  );
  const thresholdSourceTypes = computed(() =>
    (store.board?.devices || []).filter(
      (source) =>
        usesDataSourcesPage(source) &&
        source.actions?.some((action) => action.sample_interval_ms) &&
        source.outputs?.some(
          (port) => port.type === 'number' || port.type === 'integer',
        ),
    ),
  );
  const matchingReadingSourceTypes = computed(() =>
    (store.board?.devices || []).filter(
      (source) =>
        source.events?.some((event) => event.name === sampledReading) &&
        matchesPicker(
          source.name,
          source.description,
          t('readingReceived'),
          t('newTriggerSource', [source.name]),
        ),
    ),
  );
  const triggerEvents = computed(
    () =>
      definitionFor(
        store.board,
        triggerDevices.value.find(
          (device) => device.id === triggerChoice.value,
        ),
      )?.events || [],
  );
  const selectedEvent = computed(() =>
    triggerEvents.value.find((event) => event.name === triggerEvent.value),
  );
  const triggerChoiceLabel = computed(() => {
    const choice = triggerChoice.value;
    if (choice === 'manual') return t('manual');
    const specialLabel = specialLabels[choice];
    return specialLabel
      ? t(specialLabel)
      : triggerDevices.value.find((device) => device.id === choice)?.name;
  });
  const triggerGroups = computed(() =>
    [
      {
        title: t('subworkflows'),
        options: [
          {
            value: '__subworkflow',
            label: t('subworkflowTrigger'),
            detail: t('subworkflowTriggerHint'),
            icon: '↳',
          },
        ],
      },
      {
        title: t('manual'),
        options: [
          {
            value: 'manual',
            label: t('manual'),
            detail: '',
            icon: workflowIcon('trigger', 'manual'),
          },
        ],
      },
      {
        title: t('timeAndThresholds'),
        options: ['__schedule', '__threshold'].map((value) => ({
          value,
          label: t(specialLabels[value]!),
          detail: '',
          icon: workflowIcon('trigger', value),
        })),
      },
      {
        title: t('integrations'),
        options: ['__mqtt_message', webhookTrigger, formTrigger].map((value) => ({
          value,
          label: t(specialLabels[value]!),
          detail: '',
          icon: workflowIcon('trigger', value),
        })),
      },
      {
        title: t('deviceEvents'),
        options: triggerDevices.value.map((device) => {
          const definition = definitionFor(store.board, device);
          return {
            value: device.id,
            label: device.name,
            detail: [definition?.name, sourceScopeLabel(device)]
              .filter(Boolean)
              .join(' · '),
            events: definition?.events || [],
            icon: workflowIcon('trigger', undefined, definition?.icon),
          };
        }),
      },
    ]
      .map((group) => ({
        ...group,
        options: group.options.filter(
          (option) =>
            matchesPicker(option.label, option.detail) ||
            ('events' in option &&
              (option.events as DeviceDefinition['events'])?.some((event) =>
                matchesPicker(
                  option.label,
                  option.detail,
                  event.label,
                  event.name,
                ),
              )),
        ),
      }))
      .filter((group) => group.options.length),
  );

  async function toggleWebhookToken(workflowId: string) {
    if (webhookConnection.value?.workflowId === workflowId) {
      webhookConnection.value = undefined;
      return;
    }
    await requestWork(t('webhookConnection'), async () => {
      const { path, token } = await $fetch<{ path: string; token: string }>(
        `/api/workflows/${workflowId}/webhook`,
      );
      webhookConnection.value = {
        workflowId,
        url: new URL(path, window.location.origin).href,
        token,
      };
    });
  }

  const {
    sampleOutput,
    conditionMissingSources,
    failedConditionPrerequisite,
    skeleton,
    declaredOutput,
    outputLabel,
    inputSourceLabel,
    bindingLabel,
    bindingChoices,
    availableInputSteps,
    inputSources,
    inspecting,
    inspectionResult,
    pickerOutput,
    inspectionValue,
    shownBinding,
    choosingComparisonValue,
    comparisonBinding,
    conditionData,
    conditionBinding,
    logicInput,
    logicBinding,
    buildingConditionData,
    visibleBinding,
    shownSource,
    conditionSource,
    canEditTriggerSample,
    boundSample,
    outputAt,
    pluginInputSample,
    shownSample,
    conditionValueType,
    showNeedsEarlierRun,
  } = useWorkflowOutputs({
    draft,
    selected,
    stepMap,
    outputs,
    iterationPath,
    sampleText,
    store,
    scriptedStep,
    predecessors,
    runResult,
    results,
    stepOutput,
    showingLiveRun,
    liveRun,
    inspectionPreviewId,
    javascriptCondition,
    groupedCondition,
    caseCondition,
    sharedValueCondition,
    capability,
    latestTriggerReading,
    outputOrigin,
    ancestors,
    label,
    inspectsOutput,
  });

  const sourceTypes = computed(() =>
    (store.board?.devices || []).filter(
      (device) =>
        usesDataSourcesPage(device) && sourceActions(device).length > 0,
    ),
  );
  const pickerSections = computed(() => {
    const builtins: {
      id: string;
      kind:
        | 'show'
        | 'fields'
        | 'merge'
        | 'if'
        | 'transform'
        | 'foreach'
        | 'wait'
        | 'wait_event'
        | 'return';
      title: string;
      detail: string;
    }[] = [
      {
        id: 'show',
        kind: 'show' as const,
        title: t('showResult'),
        detail: t('inspectPreviousStepOutput'),
      },
      {
        id: 'fields',
        kind: 'fields' as const,
        title: t('editFields'),
        detail: t('buildAJsonObject'),
      },
      {
        id: 'merge',
        kind: 'merge' as const,
        title: t('mergeBranches'),
        detail: t('mergeBranchesHint'),
      },
      {
        id: 'if',
        kind: 'if' as const,
        title: t('if'),
        detail: t('chooseABranch'),
      },
      {
        id: 'transform',
        kind: 'transform' as const,
        title: t('transform'),
        detail: t('returnAValueFromJavascript'),
      },
      {
        id: 'foreach',
        kind: 'foreach' as const,
        title: t('forEach'),
        detail: t('runStepsForEveryItem'),
      },
      {
        id: 'wait',
        kind: 'wait' as const,
        title: t('workflowWait'),
        detail: t('workflowWaitHint'),
      },
      {
        id: 'wait_event',
        kind: 'wait_event',
        title: t('workflowWaitEvent'),
        detail: t('workflowWaitEventHint'),
      },
    ];
    if (
      trigger.value?.capability === '__subworkflow' &&
      !draft.value?.steps.some((step) => step.kind === 'return')
    ) {
      builtins.push({
        id: 'return',
        kind: 'return' as const,
        title: t('returnOutputs'),
        detail: t('returnOutputsHint'),
      });
    }
    const integrations = [
      {
        id: '__state_machine_event',
        kind: 'action' as const,
        title: machineEventAction.value.label,
        detail: t('smMachines'),
        device: '__integration',
        action: '__state_machine_event',
      },
      {
        id: webhookSend,
        kind: 'action' as const,
        title: webhookAction.value.label,
        detail: 'HTTP POST',
        device: '__integration',
        action: webhookSend,
      },
      {
        id: '__mqtt_publish',
        kind: 'action' as const,
        title: mqttAction.value.label,
        detail: 'MQTT',
        device: '__integration',
        action: '__mqtt_publish',
      },
    ];
    const deviceGroups = workflowDevices.value
      .map((device) => ({
        id: device.id,
        name: device.name,
        source: usesDataSourcesPage(device, store.board),
        workflowOnly: device.workflow_only,
        options: deviceActions(device)
          .filter((action) =>
            matchesPicker(
              action.label,
              device.name,
              definitionFor(store.board, device)?.name || '',
            ),
          )
          .map((action) => ({
            id: action.name,
            kind: 'action' as const,
            title: action.label,
            device: device.id,
            action: action.name,
            icon: workflowIcon(
              'action',
              action.name,
              definitionFor(store.board, device)?.icon,
            ),
          })),
      }))
      .filter((group) => group.options.length);
    return [
      {
        id: 'shared-sources',
        title: t('useSharedSource'),
        groups: deviceGroups.filter(
          (group) => group.source && !group.workflowOnly,
        ),
      },
      {
        id: 'local-sources',
        title: t('workflowLocalSources'),
        groups: deviceGroups.filter(
          (group) => group.source && group.workflowOnly,
        ),
      },
      {
        id: 'new-sources',
        title: t('newDataSource'),
        groups: [
          {
            id: 'new-sources',
            options: sourceTypes.value
              .filter((source) =>
                matchesPicker(
                  source.name,
                  source.description,
                  ...sourceActions(source).map((action) => action.label),
                ),
              )
              .map((source) => ({
                id: source.kind,
                kind: 'source' as const,
                title: source.name,
                detail: source.description,
                source,
                icon: workflowIcon('action', undefined, source.icon),
              })),
          },
        ],
      },
      {
        id: 'integrations',
        title: t('integrations'),
        groups: [
          {
            id: 'integrations',
            options: integrations
              .filter((option) => matchesPicker(option.title, option.detail))
              .map((option) => ({
                ...option,
                icon: workflowIcon(option.kind, option.action),
              })),
          },
        ],
      },
      {
        id: 'subworkflows',
        title: t('subworkflows'),
        groups: [
          {
            id: 'subworkflows',
            options: workflows.value
              .filter(
                (item) =>
                  item.id !== current.value?.id &&
                  item.subworkflow &&
                  matchesPicker(item.subworkflow.name),
              )
              .map((item) => ({
                id: item.id,
                kind: 'call' as const,
                workflow: item.id,
                title: item.subworkflow!.name,
                icon: '↳',
              })),
          },
        ],
      },
      {
        id: 'logic',
        title: t('logicAndData'),
        groups: [
          {
            id: 'logic',
            options: builtins
              .filter((option) => matchesPicker(option.title, option.detail))
              .map((option) => ({
                ...option,
                icon: workflowIcon(option.kind),
              })),
          },
        ],
      },
      {
        id: 'devices',
        title: t('devices'),
        groups: deviceGroups.filter((group) => !group.source),
      },
    ].map((section) => ({
      ...section,
      groups: section.groups.filter((group) => group.options.length),
    }));
  });
  const pickerCategory = computed(() =>
    pickerSections.value.find(
      (section) => section.id === pickerCategoryId.value,
    ),
  );
  const visiblePickerSections = computed(() =>
    pickerSearch.value.trim()
      ? pickerSections.value.filter((section) => section.groups.length)
      : pickerSections.value,
  );
  function matchesPicker(...words: string[]) {
    const searchable = words.join(' ').toLocaleLowerCase(locale.value);
    return pickerSearch.value
      .trim()
      .toLocaleLowerCase(locale.value)
      .split(/\s+/)
      .every((word) => searchable.includes(word));
  }
  function newSourceName(source: Pick<Device, 'name'>) {
    const base = source.name.slice(0, 94);
    let name = base;
    for (let suffix = 2; deviceNameTaken(store.devices, name); suffix++)
      name = `${base} ${suffix}`;
    return name;
  }
  const specialTrigger = computed(() =>
    specialTriggers.includes(triggerChoice.value),
  );
  const triggerChoiceReady = computed(() => {
    const settings = triggerSettings.value;
    if (triggerChoice.value === '__subworkflow')
      return !!subworkflowDefaults.value;
    if (triggerChoice.value === '__schedule') {
      if (settings.mode === 'interval') {
        const amount = scheduleAmount.value;
        return (
          Number.isInteger(amount) &&
          amount >= 1 &&
          amount <= scheduleUnits[scheduleUnit.value]
        );
      }
      const localTimeReady =
        /^(?:[01]\d|2[0-3]):[0-5]\d$/.test(settings.at) &&
        Boolean(settings.timezone);
      return (
        localTimeReady &&
        (settings.mode === 'daily' ||
          (settings.mode === 'monthly' &&
            Number.isInteger(settings.day) &&
            settings.day >= 1 &&
            settings.day <= 31) ||
          (settings.mode === 'weekly' &&
            Number.isInteger(settings.weekday) &&
            settings.weekday >= 0 &&
            settings.weekday <= 6))
      );
    }
    if (triggerChoice.value === '__threshold')
      return (
        !!selectedThresholdPort.value &&
        [settings.value, settings.reset, settings.seconds].every(
          Number.isFinite,
        ) &&
        settings.seconds >= 0 &&
        settings.seconds <= 86400 &&
        (settings.direction === 'above'
          ? settings.reset < settings.value
          : settings.reset > settings.value)
      );
    if (triggerChoice.value === webhookTrigger) return true;
    if (triggerChoice.value === formTrigger) return !!workflowForm(settings.form_id);
    if (triggerChoice.value === '__mqtt_message')
      return Boolean(settings.topic?.trim()) && !/[#+]/.test(settings.topic);
    return (
      triggerChoice.value === 'manual' ||
      triggerEvents.value.some((event) => event.name === triggerEvent.value)
    );
  });
  function triggerSelection(node?: WorkflowStep) {
    if (isManualTrigger(node)) return 'manual';
    if (node?.capability && specialTriggers.includes(node.capability))
      return node.capability;
    return node?.device_id || '';
  }
  const triggerSourceChanged = computed(
    () =>
      triggerChoice.value !== triggerSelection(trigger.value) ||
      (triggerChoice.value === '__threshold' &&
        thresholdDevice.value !== trigger.value?.device_id) ||
      (!specialTrigger.value &&
        triggerChoice.value !== 'manual' &&
        triggerEvent.value !== (trigger.value?.capability || '')),
  );
  const triggerConfigurationChanged = computed(
    () =>
      triggerSourceChanged.value ||
      (triggerChoice.value === '__subworkflow' &&
        JSON.stringify(subworkflowDefaults.value) !==
          JSON.stringify(trigger.value?.inputs)) ||
      (specialTrigger.value &&
        JSON.stringify(triggerSettings.value) !==
          JSON.stringify(trigger.value?.inputs)),
  );
  const triggerChanged = computed(
    () =>
      triggerConfigurationChanged.value ||
      triggerName.value.trim() !== (trigger.value?.name || ''),
  );
  const triggerConsumers = computed(() => {
    const id = trigger.value?.id;
    if (!id) return [];
    function usesTrigger(value: unknown): boolean {
      if (bindingValue(value)) return value.$ref.step === id;
      return (
        !!value &&
        typeof value === 'object' &&
        Object.values(value).some(usesTrigger)
      );
    }
    return (
      draft.value?.steps.filter(
        (item) => item.after && usesTrigger(item.inputs),
      ) || []
    );
  });
  const hasActions = computed(
    () => !!draft.value?.steps.some((step) => step.kind !== 'trigger'),
  );
  const sampleReady = computed(
    () => !!trigger.value && !!sampleOutput(trigger.value),
  );
  const inputFields = computed<any[]>(() => {
    const step = selected.value;
    if (!step || step.kind === 'trigger' || step.kind === 'show') return [];
    if (step.kind === 'action' || step.kind === 'call')
      return capability(step)?.parameters || [];
    if (scriptedStep.value)
      return [
        {
          name: 'data',
          label: t('dataForJavascript'),
          type: 'json',
          raw_text: true,
          required: false,
        },
      ];
    if (groupedCondition.value)
      return (step.rules || []).flatMap((rule, index) => [
        {
          name: `${rule.id}_left`,
          label: t('valueToCheck'),
          type: 'json',
          raw_text: true,
          rule,
          number: index + 1,
        },
        {
          name: `${rule.id}_right`,
          label: t('compareAgainst'),
          type: 'json',
          raw_text: true,
        },
      ]);
    if (caseCondition.value)
      return (step.cases || []).flatMap((item, index) => [
        {
          name: `${item.id}_left`,
          label: t('valueToCheck'),
          type: 'json',
          raw_text: true,
          case: item,
          number: index + 1,
        },
        {
          name: `${item.id}_right`,
          label: t('compareAgainst'),
          type: 'json',
          raw_text: true,
        },
      ]);
    if (sharedValueCondition.value)
      return [
        {
          name: 'value',
          label: t('valueToMatch'),
          type: 'json',
          raw_text: true,
        },
        ...(step.cases || []).map((item, index) => ({
          name: item.id,
          label: t('compareAgainst'),
          type: 'json',
          raw_text: true,
          case: item,
          number: index + 1,
        })),
      ];
    if (step.kind === 'if')
      return [
        {
          name: 'left',
          label: t('valueToCheck'),
          type: 'json',
          raw_text: true,
        },
        {
          name: 'right',
          label: t('compareAgainst'),
          type: 'json',
          raw_text: true,
        },
      ];
    if (step.kind === 'foreach')
      return [{ name: 'items', label: t('arrayToProcess'), type: 'array' }];
    if (step.kind === 'wait' || isEventOrFormWait(step))
      return [
        {
          name: 'seconds',
          label: t(step.kind === 'wait' ? 'workflowWaitSeconds' : 'workflowEventTimeoutSeconds'),
          type: 'number',
          min: step.kind === 'wait' ? 0 : 1,
          max: step.kind === 'wait' ? 300 : undefined,
          literalOnly: true,
        },
      ];
    return Object.keys(step.inputs).map((name) => ({
      name,
      label: name,
      type: 'json',
      raw_text: true,
    }));
  });
  const comparisonRows = computed(() => {
    const step = selected.value;
    if (!step || !comparisonEditor.value || javascriptCondition.value)
      return [];
    const fields = inputFields.value;
    if (sharedValueCondition.value) {
      return fields.slice(1).map((field) => ({
        left: undefined,
        right: field,
        comparison: field.case,
        case: field.case,
        rule: undefined,
        number: field.number,
      }));
    }
    return fields
      .filter((_, index) => index % 2 === 0)
      .map((field, index) => ({
        left: field,
        right: fields[index * 2 + 1],
        comparison: field.case ?? field.rule ?? step,
        case: field.case,
        rule: field.rule,
        number: field.number,
      }));
  });
  function needsValue(field: any) {
    return (
      (field.required ?? field.default === undefined) &&
      selected.value?.inputs[field.name] === undefined
    );
  }
  const stepNeedsInput = computed(() => inputFields.value.some(needsValue));
  function stepsThrough(item: WorkflowStep) {
    const path = [item, ...ancestors(item)];
    const fullLoops = new Set(
      path
        .filter(
          (node) =>
            node.kind === 'foreach' &&
            (node.id === item.id ||
              path.some(
                (next) =>
                  (next.after === node.id && next.route === 'next') ||
                  next.merge_from?.includes(node.id),
              )),
        )
        .map((node) => node.id),
    );
    return (draft.value?.steps ?? []).filter(
      (node) =>
        path.includes(node) ||
        loopScope(node).some((id) => id && fullLoops.has(id)),
    );
  }
  const canTestStep = computed(() => {
    const item = selected.value;
    if (!item) return false;
    return (
      !hasGapOnPath.value &&
      !invalidFields.value.length &&
      !stepNeedsInput.value &&
      !stepsThrough(item).some(
        (node) =>
          invalidMerges.value.has(node.id) ||
          invalidBindings.value.has(node.id) ||
          (isEventOrFormWait(node) && !eventWaitReady(node)),
      ) &&
      (item.kind !== 'fields' || !!inputFields.value.length) &&
      (!['action', 'call'].includes(item.kind) || !!capability(item)) &&
      (selectedSource.value?.definition.setup_editor !== 'http' ||
        !!selectedSource.value.copyFrom ||
        !!item.inputs.url) &&
      (item.kind !== 'show' || !!shownSource.value) &&
      (!(caseCondition.value || sharedValueCondition.value) ||
        !!item.cases?.length) &&
      (!scriptedStep.value || !!item.condition_js?.trim())
    );
  });
  const runOptions = computed(() =>
    history.value.map((item) => ({
      value: item.id,
      label: `${runStatusLabel(item.status)} · ${new Date(item.started_at * 1000).toLocaleString(locale.value)}`,
    })),
  );
  const hasEffects = computed(() =>
    draft.value?.steps.some(
      (item) =>
        (item.kind === 'action' || item.kind === 'call') &&
        !inspectsOutput(item) &&
        !draft.value?.pins[item.id],
    ),
  );

  function select(id: string) {
    selectedId.value = id;
    picked.value = null;
    fieldName.value = '';
    expandedFields.value.clear();
  }
  function selectCanvasStep(id: string) {
    if (workflowDialogOpen.value && selectedId.value === id) return;
    openStep(id);
  }
  function selectLogStep(id: string) {
    if (!workflowDialogOpen.value) select(id);
    logStep.value = id;
    runLogOpen.value = true;
  }
  function load(item: Workflow) {
    createdDeviceIds.clear();
    webhookConnection.value = undefined;
    webhookDetailsOpen.value = false;
    pendingSource.value = undefined;
    current.value = item;
    activeRun.value = null;
    draft.value = JSON.parse(JSON.stringify(item.draft));
    sampleText.value = triggerExample();
    eventTestRoutes.value = {};
    eventSampleText.value = {};
    outputs.value = {};
    results.value = {};
    liveRun.value = undefined;
    latestTestRun.value = undefined;
    showingLiveRun.value = false;
    runLogOpen.value = false;
    inspectionPreviewId.value = '';
    logStep.value = '';
    history.value = [];
    selectedRun.value = null;
    replay.value = undefined;
    replayResult.value = undefined;
    showSampleEditor.value = false;
    select(triggerReady.value ? trigger.value!.id : '');
    review();
  }
  async function discardDraft() {
    if (busy.value || sourceBuilder.value?.saving) return false;
    if (!dirty.value) return true;
    if (
      !(await ask({
        title: t('discardWorkflowChanges'),
        description: t('changesSinceTheLastSaveWillBe'),
        action: t('discardChanges'),
      }))
    )
      return false;
    if (busy.value || sourceBuilder.value?.saving) return false;
    if (createdDeviceIds.size) {
      await requestWork(t('deleting'), async () => {
        await $fetch('/api/workflows/cleanup-sources', {
          method: 'POST',
          body: [...createdDeviceIds],
        });
        createdDeviceIds.clear();
      });
      if (createdDeviceIds.size) return false;
    }
    return true;
  }
  function workflowLocation(id?: string) {
    return {
      path: route.path,
      query: automationQuery(route.query, 'workflows', id),
      hash: route.hash,
    };
  }
  function clearWorkflow() {
    createdDeviceIds.clear();
    webhookConnection.value = undefined;
    webhookDetailsOpen.value = false;
    current.value = null;
    draft.value = null;
  }
  function openStep(id: string) {
    select(id);
    if (selected.value?.kind === 'gap') {
      chooseAdd(selected.value.after!, undefined, workflowDialogOpen.value, id);
      return;
    }
    if (selected.value?.kind === 'trigger') {
      pickerSearch.value = '';
      triggerChoice.value = triggerSelection(selected.value);
      triggerName.value = selected.value.name;
      choosingTrigger.value = !triggerChoiceLabel.value;
      triggerEvent.value = manualTrigger.value
        ? ''
        : selected.value.capability || '';
      triggerSettings.value = { ...selected.value.inputs };
      subworkflowDefaultsText.value = JSON.stringify(
        selected.value.inputs,
        null,
        2,
      );
      thresholdDevice.value = selected.value.device_id || '';
      stage.value = 'trigger';
      return;
    }
    stage.value = 'configure';
    openDefaultInputs();
  }
  function selectTriggerDevice(value: string) {
    choosingTrigger.value = false;
    if (triggerChoice.value === value) return;
    triggerChoice.value = value;
    subworkflowDefaultsText.value = '{}';
    triggerEvent.value =
      triggerEvents.value.find((event) => event.name === sampledReading)
        ?.name ??
      (triggerEvents.value.length === 1 ? triggerEvents.value[0]!.name : '');
    triggerSettings.value =
      value === '__schedule'
        ? { mode: 'interval', amount: 5, unit: 'minutes' }
        : value === '__threshold'
          ? {
              port: '',
              direction: 'above',
              value: '',
              reset: '',
              seconds: 0,
              sample_seconds: 1,
            }
          : value === '__mqtt_message'
            ? { topic: '', retained: false }
            : {};
    thresholdDevice.value = '';
  }
  function setScheduleMode(mode: string) {
    const settings = triggerSettings.value;
    settings.mode = mode;
    if (mode === 'interval') {
      settings.amount ??= settings.minutes ?? 5;
      settings.unit ??= 'minutes';
    } else {
      settings.at ??= '09:00';
      settings.timezone ??=
        Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
      if (mode === 'weekly') settings.weekday ??= 0;
      if (mode === 'monthly') settings.day ??= 1;
    }
  }
  function triggerExample() {
    const settings = trigger.value?.inputs || {};
    if (trigger.value?.capability === formTrigger)
      return JSON.stringify(formSample(formDesign(settings.form_id)), null, 2);
    const example =
      trigger.value?.capability === '__subworkflow'
        ? settings
        : trigger.value?.capability === '__schedule'
          ? { scheduled_at: new Date().toISOString() }
          : trigger.value?.capability === '__threshold'
            ? {
                value: settings.value,
                threshold: settings.value,
                port: settings.port,
                unit: null,
              }
            : trigger.value?.capability === webhookTrigger
              ? { value: true }
              : trigger.value?.capability === '__mqtt_message'
                ? {
                    topic: settings.topic,
                    text: '',
                    json: null,
                    retained: false,
                  }
                : undefined;
    return example ? JSON.stringify(example, null, 2) : '';
  }
  function applyTrigger(skipSample = false) {
    if (!trigger.value || !draft.value || !triggerChoiceReady.value) return;
    const id = trigger.value.id;
    const wasConfigured = !!trigger.value.capability;
    if (triggerConfigurationChanged.value) {
      const manual = triggerChoice.value === 'manual';
      trigger.value.device_id =
        triggerChoice.value === '__threshold'
          ? thresholdDevice.value
          : manual || specialTrigger.value
            ? null
            : triggerChoice.value;
      trigger.value.capability =
        manual || specialTrigger.value
          ? triggerChoice.value
          : triggerEvent.value;
      trigger.value.inputs =
        triggerChoice.value === '__subworkflow'
          ? subworkflowDefaults.value
          : specialTrigger.value
            ? { ...triggerSettings.value }
            : {};
      delete draft.value.pins[id];
      invalidate(id);
      sampleText.value = triggerExample();
      showSampleEditor.value = false;
    }
    trigger.value.name = triggerName.value.trim();
    if (
      skipSample ||
      wasConfigured ||
      manualTrigger.value ||
      specialTrigger.value
    )
      review();
    else stage.value = 'sample';
  }
  function openDefaultInputs() {
    expandedFields.value = new Set(
      inputFields.value
        .filter((field) => {
          return (
            !!stepInputErrors.value[field.name] ||
            inputFields.value.length === 1 ||
            selected.value?.inputs[field.name] !== undefined ||
            needsValue(field)
          );
        })
        .map((field) => field.name),
    );
  }
  function setInputExpanded(name: string, event: Event) {
    if ((event.currentTarget as HTMLDetailsElement).open)
      expandedFields.value.add(name);
    else expandedFields.value.delete(name);
  }
  function review() {
    const returningFromStep = workflowDialogOpen.value;
    closeTriggerSourceBuilder();
    addAt.value = null;
    stage.value = 'review';
    if (returningFromStep)
      nextTick(() =>
        workspace.value
          ?.querySelector<HTMLElement>('.step-card[aria-pressed="true"]')
          ?.focus(),
      );
  }
  async function dismissWorkflowDialog() {
    if (busy.value || sourceBuilder.value?.saving) return;
    const pending = selectedSource.value;
    const inputs = selected.value?.inputs ?? {};
    const inputsChanged = pending?.copyFrom
      ? JSON.stringify(inputs) !== JSON.stringify(pending.originalInputs)
      : Object.keys(inputs).length > 0;
    if (
      (instanceSettingsPending.value || (pending && inputsChanged)) &&
      !(await ask({
        title: t('discardSourceChanges'),
        description: t('changesSinceTheLastSaveWillBe'),
        action: t('discardChanges'),
      }))
    )
      return;
    if (pending?.copyFrom && selected.value) {
      selected.value.inputs = pending.originalInputs ?? {};
      pendingSource.value = undefined;
      review();
    } else if (selectedSource.value) removeStep(false);
    else review();
  }
  function upsert(row: Workflow) {
    const index = workflows.value.findIndex((item) => item.id === row.id);
    if (index === -1) workflows.value = [row, ...workflows.value];
    else workflows.value[index] = row;
  }
  function workflowStatus(item: Workflow) {
    if (item.enabled)
      return item.manual_trigger || item.subworkflow
        ? t('ready')
        : t('running');
    return item.published_revision ? t('stopped') : t('draft');
  }
  async function requestWork(label: string, handler: () => Promise<void>) {
    if (busy.value) return;
    busy.value = label;
    announce('');
    try {
      await handler();
    } catch (cause) {
      announce(explain(cause), true);
    } finally {
      busy.value = '';
    }
  }
  function step(
    kind: StepKind,
    after: string | null = null,
    route: Route = 'next',
  ): WorkflowStep {
    const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (value) =>
      value.toString(16).padStart(2, '0'),
    ).join('');
    return {
      id,
      kind,
      after,
      route,
      name: '',
      device_id: null,
      capability: null,
      inputs: {},
      comparison: 'eq',
    };
  }
  async function start() {
    if (busy.value || !(await discardDraft())) return;
    await requestWork(t('creating'), async () => {
      const row = await $fetch<Workflow>('/api/workflows', {
        method: 'POST',
        body: {
          name: t('untitledWorkflow'),
          steps: [step('trigger')],
          pins: {},
        },
      });
      upsert(row);
      load(row);
      await router.push(workflowLocation(row.id));
    });
  }
  async function saveDraft() {
    const row = await $fetch<Workflow>(`/api/workflows/${current.value!.id}`, {
      method: 'PUT',
      body: {
        ...draft.value,
        revision: current.value!.revision,
        removed_device_ids: [...createdDeviceIds],
      },
    });
    createdDeviceIds.clear();
    current.value = row;
    draft.value = JSON.parse(JSON.stringify(row.draft));
    upsert(row);
  }
  async function save() {
    if (!draft.value || busy.value || sourceBuilder.value?.saving) return;
    const savingSource = needsSourceSave.value;
    if (savingSource && !(await sourceBuilder.value?.save())) return;
    await requestWork(t('saving'), async () => {
      if (dirty.value) {
        await saveDraft();
        announce(t('draftSaved'));
      } else if (savingSource) {
        announce(t('sourceSettingsSaved'));
      }
    });
  }
  async function publish() {
    if (!draft.value || !current.value || draftTestBlocked.value) return;
    await requestWork(t('publishing'), async () => {
      if (dirty.value) await saveDraft();
      const row = await $fetch<Workflow>(
        `/api/workflows/${current.value!.id}/publish`,
        {
          method: 'POST',
          body: { revision: current.value!.revision },
        },
      );
      if (!row.webhook_trigger) {
        webhookDetailsOpen.value = false;
        webhookConnection.value = undefined;
      }
      current.value = row;
      upsert(row);
      announce(
        row.manual_trigger
          ? t('workflowPublishedAndReadyToRun')
          : t('workflowPublishedAndListeningForEvents'),
      );
    });
  }
  async function toggleWorkflow(item: Workflow) {
    const stopping = item.enabled;
    await requestWork(stopping ? t('stopping') : t('starting'), async () => {
      const row = await $fetch<Workflow>(
        `/api/workflows/${item.id}/${stopping ? 'pause' : 'resume'}`,
        { method: 'POST' },
      );
      if (current.value?.id === row.id) {
        current.value = row;
      }
      upsert(row);
      if (row.enabled)
        announce(
          row.manual_trigger
            ? t('workflowReadyToRun')
            : t('workflowStartedAndListeningForEvents'),
        );
      else announce(t('workflowStoppedInProgressRunsCanFinish'));
    });
  }
  async function runManual(item: Workflow) {
    await requestWork(t('runningWorkflow'), async () => {
      const result = await $fetch<WorkflowRun | { status: 'skipped' }>(
        `/api/workflows/${item.id}/run`,
        { method: 'POST' },
      );
      if (!('id' in result)) {
        announce(t('workflowRunAlreadyActive'));
        return;
      }
      if (result.status === 'running') {
        if (current.value?.id === item.id) {
          activeRun.value = result;
          await refreshActiveRun(item.id);
        }
        announce(t('workflowRunStarted'));
        return;
      }
      if (current.value?.id === item.id && stage.value === 'runs') {
        history.value = [result, ...history.value].slice(0, 30);
        selectedRun.value = result;
      }
      if (result.status === 'failed') {
        announce(
          Object.values(result.steps).find((step) => step.error)?.error ||
            t('workflowFailed'),
          true,
        );
      } else announce(t('workflowRunFinished'));
    });
  }
  async function cancelRun() {
    const workflowId = current.value?.id;
    const runId = activeRun.value?.id;
    if (!workflowId || !runId) return;
    await requestWork(t('workflowCancelRun'), async () => {
      const run = await $fetch<WorkflowRun>(
        `/api/workflows/${workflowId}/runs/${runId}/cancel`,
        { method: 'POST' },
      );
      if (current.value?.id === workflowId) {
        activeRun.value = null;
        displayLiveRun(run);
      }
      announce(t('workflowRunCancelled'));
    });
  }
  async function removeWorkflow(item: Workflow) {
    if (sourceBuilder.value?.saving) return;
    const name =
      current.value?.id === item.id ? draft.value?.name : item.draft.name;
    if (
      !(await ask({
        title: t('deleteValue2', [name]),
        description: t('theWorkflowAndItsRunHistoryWill'),
        action: t('deleteWorkflow'),
      }))
    )
      return;
    await requestWork(t('deleting'), async () => {
      await $fetch(`/api/workflows/${item.id}`, {
        method: 'DELETE',
        body: current.value?.id === item.id ? [...createdDeviceIds] : undefined,
      });
      workflows.value = workflows.value.filter((row) => row.id !== item.id);
      if (current.value?.id === item.id) {
        clearWorkflow();
        await router.replace(workflowLocation());
      }
      announce(t('workflowDeleted'));
    });
  }
  function invalidate(id: string) {
    if (!draft.value) return;
    for (const item of draft.value.steps) {
      if (item.id !== id && !ancestors(item).some((parent) => parent.id === id))
        continue;
      delete outputs.value[item.id];
      delete results.value[item.id];
    }
  }
  function stepSourceSaved(deviceId: string) {
    for (const step of draft.value?.steps || []) {
      if (step.device_id === deviceId) invalidate(step.id);
    }
  }

  function setInput(key: string, value: any) {
    if (!selected.value) return;
    if (
      value === undefined &&
      !['fields', 'return'].includes(selected.value.kind)
    )
      delete selected.value.inputs[key];
    else selected.value.inputs[key] = value;
    invalidate(selected.value.id);
    if (key === 'value' && inspecting.value) {
      inspectionPreviewId.value = selected.value.id;
      logStep.value = selected.value.id;
      runLogOpen.value = true;
    }
  }
  function removeField(key: string) {
    const node = selected.value;
    if (!node || !['fields', 'return'].includes(node.kind)) return;
    delete node.inputs[key];
    invalidate(node.id);
  }
  function pickOutput(binding: Binding) {
    if (busy.value || bindingLabel(binding) === undefined) return;
    if (inspecting.value) setInput('value', binding);
    else if (choosingComparisonValue.value) {
      setInput('left', binding);
      expandedFields.value.delete('left');
    } else if (scriptedStep.value && !buildingConditionData.value) {
      setInput('data', binding);
      picked.value = null;
    } else if (logicInput.value) {
      setInput(logicInput.value, binding);
      picked.value = null;
    } else if (!javascriptCondition.value) picked.value = binding;
  }
  function canDropShownOutput(event: DragEvent) {
    return (
      stage.value === 'configure' &&
      selected.value?.kind === 'show' &&
      !busy.value &&
      event.dataTransfer?.types.includes(workflowOutputDragType)
    );
  }
  function allowShownOutputDrop(event: DragEvent) {
    if (canDropShownOutput(event)) event.preventDefault();
  }
  function dropShownOutput(event: DragEvent) {
    if (!canDropShownOutput(event)) return;
    event.preventDefault();
    try {
      const binding = readDraggedOutput(event);
      const source = availableInputSteps.value.find(
        (step) => step.id === binding?.$ref.step,
      );
      if (
        !binding ||
        !source ||
        bindingLabel(binding) === undefined ||
        outputAt(
          pickerOutput(source) ?? declaredOutput(source),
          binding.$ref.path,
        ) === undefined
      ) {
        announce(t('chooseAFieldFromPreviousStep'), true);
        return;
      }
      announce('');
      pickOutput(binding);
    } catch {
      announce(t('couldNotReadThisOutputBinding'), true);
    }
  }
  function setConditionMode(mode: ConditionMode) {
    const node = selected.value;
    if (node?.kind !== 'if' || !draft.value || mode === node.condition_mode)
      return;
    const usesCases = mode === 'cases' || mode === 'match';
    const hadCases =
      node.condition_mode === 'cases' || node.condition_mode === 'match';
    if (usesCases || hadCases) {
      const children = nextSteps.value;
      if (usesCases) {
        if (!node.cases?.length) {
          node.cases = [
            { id: 'case_1', name: '', comparison: node.comparison },
          ];
        }
        const firstCase = node.cases[0]!.id;
        const inputs = node.inputs;
        function copyInput(target: string, ...sources: string[]) {
          const source = sources.find((key) => Object.hasOwn(inputs, key));
          if (source && !Object.hasOwn(inputs, target))
            inputs[target] = inputs[source];
        }
        if (mode === 'match') {
          copyInput('value', `${firstCase}_left`, 'left');
          copyInput(firstCase, `${firstCase}_right`, 'right');
          for (const item of node.cases) copyInput(item.id, `${item.id}_right`);
        } else {
          copyInput(`${firstCase}_left`, 'value', 'left');
          copyInput(`${firstCase}_right`, firstCase, 'right');
          for (const item of node.cases.slice(1)) {
            copyInput(`${item.id}_left`, 'value');
            copyInput(`${item.id}_right`, item.id);
          }
        }
        if (!hadCases) {
          for (const child of children)
            child.route = child.route === 'true' ? firstCase : 'default';
        }
      } else {
        const firstCase = node.cases?.[0]?.id;
        if (
          children.some(
            (child) => child.route !== firstCase && child.route !== 'default',
          )
        ) {
          announce(t('reassignCasesBeforeChangingCondition'), true);
          return;
        }
        for (const child of children)
          child.route = child.route === 'default' ? 'false' : 'true';
      }
      delete draft.value.pins[node.id];
    }
    picked.value = null;
    node.condition_mode = mode;
    const parent = node.after ? stepMap.value.get(node.after) : undefined;
    if (mode === 'javascript' && node.inputs.data === undefined && parent) {
      const binding = defaultOutputBinding(parent);
      if (binding) node.inputs.data = binding;
    }
    if ((mode === 'all' || mode === 'any') && !node.rules?.length) {
      node.rules = [{ id: 'rule_1', comparison: node.comparison }];
      for (const side of ['left', 'right']) {
        if (Object.hasOwn(node.inputs, side))
          node.inputs[`rule_1_${side}`] = node.inputs[side];
      }
    }
    invalidate(node.id);
    openDefaultInputs();
  }
  function addCase() {
    const node = selected.value;
    if (!node || (!sharedValueCondition.value && !caseCondition.value)) return;
    const cases = (node.cases ??= []);
    if (cases.length >= 20) return;
    let next = 1;
    while (cases.some((item) => item.id === `case_${next}`)) next += 1;
    const id = `case_${next}` as const;
    cases.push({ id, name: '', comparison: 'eq' });
    invalidate(node.id);
  }
  function removeCase(id: string) {
    const node = selected.value;
    if (
      !node?.cases ||
      node.cases.length <= 1 ||
      draft.value?.steps.some(
        (step) => step.after === node.id && step.route === id,
      )
    )
      return;
    node.cases = node.cases.filter((item) => item.id !== id);
    delete node.inputs[id];
    delete node.inputs[`${id}_left`];
    delete node.inputs[`${id}_right`];
    if (draft.value?.pins[node.id]?.result?.branch === id)
      delete draft.value.pins[node.id];
    invalidate(node.id);
  }
  function addRule() {
    const node = selected.value;
    if (node?.kind !== 'if') return;
    const rules = (node.rules ??= []);
    if (rules.length >= 20) return;
    let next = 1;
    while (rules.some((item) => item.id === `rule_${next}`)) next += 1;
    const id = `rule_${next}` as const;
    rules.push({ id, comparison: 'eq' });
    invalidate(node.id);
  }
  function removeRule(id: string) {
    const node = selected.value;
    if (!node?.rules || node.rules.length <= 1) return;
    node.rules = node.rules.filter((item) => item.id !== id);
    delete node.inputs[`${id}_left`];
    delete node.inputs[`${id}_right`];
    invalidate(node.id);
  }
  function setCapability(value: string) {
    const node = selected.value!;
    const ports =
      value === recordReading ? numericPorts(currentDevice.value) : [];
    node.capability = value;
    node.inputs = ports.length === 1 ? { port: ports[0]!.name } : {};
    if (draft.value) delete draft.value.pins[node.id];
    invalidate(node.id);
    openDefaultInputs();
  }
  function pinOutput(
    id: string,
    value: Record<string, unknown>,
    override = false,
  ) {
    const item = stepMap.value.get(id);
    if (!draft.value || !item || item.kind === 'foreach' || busy.value) return;
    draft.value.pins[id] = JSON.parse(JSON.stringify(value));
    if (override || showingLiveRun.value) {
      showingLiveRun.value = false;
      invalidate(id);
      if (inspectionPreviewId.value === id) inspectionPreviewId.value = '';
    }
  }
  function unpinOutput(id: string) {
    if (!draft.value || busy.value || !Object.hasOwn(draft.value.pins, id))
      return;
    delete draft.value.pins[id];
    showingLiveRun.value = false;
    invalidate(id);
  }
  function chooseAdd(
    parent: string,
    before?: string,
    fromDialog = false,
    gap?: string,
  ) {
    if (!triggerReady.value && trigger.value) {
      openStep(trigger.value.id);
      return;
    }
    pickerSearch.value = '';
    pickerCategoryId.value = '';
    newRoute.value =
      branchOptions(stepMap.value.get(parent))[0]?.value || 'next';
    addAt.value = { parent, before, gap };
    stage.value = 'pick';
    if (fromDialog)
      nextTick(() => {
        pickerOpener = null;
        pickerInput.value?.focus();
      });
  }
  function chooseAddOnBranch(
    parent: string,
    branch: Route,
    position?: StepPosition,
  ) {
    chooseAdd(parent);
    newRoute.value = branch;
    if (addAt.value) addAt.value.position = position;
  }
  function openPickerCategory(id: string) {
    pickerCategoryId.value = id;
    nextTick(() => pickerHeading.value?.focus());
  }
  async function backToPickerCategories() {
    const id = pickerCategoryId.value;
    pickerCategoryId.value = '';
    await nextTick();
    const target =
      document.getElementById(`step-picker-category-${id}`) ??
      pickerInput.value;
    target?.focus();
  }
  function sourceSaved(deviceId: string) {
    if (selectedSource.value && selected.value) {
      const stepId = selected.value.id;
      if (selectedSource.value.copyFrom && draft.value) {
        for (const item of draft.value.steps) {
          if (
            item.id === stepId ||
            ancestors(item).some((parent) => parent.id === stepId)
          ) {
            delete draft.value.pins[item.id];
          }
        }
      }
      createdDeviceIds.add(deviceId);
      selected.value.device_id = deviceId;
      pendingSource.value = undefined;
      instanceSettingsPending.value = false;
    }
    stepSourceSaved(deviceId);
  }
  function copySourceToWorkflow() {
    if (
      !sharedSourceSettings.value ||
      !selected.value ||
      !currentSource.value ||
      !currentDefinition.value
    )
      return;
    pendingSource.value = {
      stepId: selected.value.id,
      definition: currentDefinition.value,
      name: newSourceName(currentSource.value),
      copyFrom: currentSource.value,
      originalInputs: JSON.parse(JSON.stringify(selected.value.inputs)),
    };
  }
  function triggerSourceSaved(deviceId: string) {
    createdDeviceIds.add(deviceId);
    if (triggerSourceCopy.value) {
      if (triggerChoice.value === '__threshold') {
        thresholdDevice.value = deviceId;
        if (
          !thresholdPorts.value.some(
            (port) => port.name === triggerSettings.value.port,
          )
        )
          triggerSettings.value.port = '';
      } else {
        triggerChoice.value = deviceId;
      }
      return;
    }
    if (!choosingTrigger.value && triggerChoice.value === '__threshold') {
      thresholdDevice.value = deviceId;
      triggerSettings.value.port =
        thresholdPorts.value.length === 1 ? thresholdPorts.value[0]!.name : '';
      return;
    }
    selectTriggerDevice(deviceId);
    if (!trigger.value?.capability) applyTrigger(true);
  }
  function copyTriggerSource() {
    const source = chosenTriggerSource.value;
    const definition = definitionFor(store.board, source);
    if (!source || !definition || !isSharedSource(source)) return;
    triggerSourceCopy.value = source;
    triggerSourceToCreate.value = definition;
  }
  function closeTriggerSourceBuilder() {
    triggerSourceToCreate.value = undefined;
    triggerSourceCopy.value = undefined;
  }
  async function ensureSelectedSource() {
    return !selectedSource.value || !!(await sourceBuilder.value?.save());
  }
  async function runSelectedStep() {
    if (
      busy.value ||
      !canTestStep.value ||
      !(await ensureSelectedSource()) ||
      !canTestStep.value
    )
      return;
    await run('through');
    return true;
  }
  function insertStep(
    option:
      | { kind: 'source'; source: DeviceDefinition }
      | { kind: 'action'; device: string; action: string }
      | { kind: 'call'; workflow: string }
      | {
          kind:
            | 'fields'
            | 'if'
            | 'transform'
            | 'foreach'
            | 'wait'
            | 'wait_event'
            | 'show'
            | 'merge'
            | 'return';
        },
  ) {
    if (
      !draft.value ||
      !addAt.value ||
      (!addAt.value.gap && draft.value.steps.length >= 50)
    )
      return;
    const parent = stepMap.value.get(addAt.value.parent);
    const before = addAt.value.before
      ? stepMap.value.get(addAt.value.before)
      : undefined;
    const gap = addAt.value.gap
      ? stepMap.value.get(addAt.value.gap)
      : undefined;
    if (!parent) return;
    const node = step(
      option.kind === 'source' ? 'action' : option.kind,
      parent.id,
      gap?.route ?? before?.route ?? newRoute.value,
    );
    if (addAt.value.position) {
      // The drop becomes a layout change only after a step is picked.
      for (const placed of canvasLayout(draft.value.steps, branchOptions)) {
        placed.step.position ??= canvasPosition(placed.x, placed.y);
      }
      node.position = addAt.value.position;
    }
    const children = gap
      ? draft.value.steps.filter((child) => child.after === gap.id)
      : [];
    if (gap) {
      node.id = gap.id;
      node.position = gap.position;
    }
    if (option.kind === 'call') {
      node.capability = option.workflow;
      node.name =
        workflows.value.find((item) => item.id === option.workflow)?.subworkflow
          ?.name || '';
    } else if (option.kind === 'source') {
      node.capability = sourceActions(option.source)[0]!.name;
      pendingSource.value = {
        stepId: node.id,
        definition: option.source,
        name: newSourceName(option.source),
        replacement: gap && {
          node: gap,
          routes: new Map(children.map((child) => [child.id, child.route])),
        },
      };
    } else if (option.kind === 'action') {
      node.device_id = option.device === '__integration' ? null : option.device;
      node.capability = option.action;
      if (option.action === recordReading)
        node.inputs.port = numericPorts(
          store.devices.find((device) => device.id === option.device),
        )[0]?.name;
    }
    if (inspectsOutput(node) || node.kind === 'transform') {
      const binding = defaultOutputBinding(parent);
      if (binding)
        node.inputs[inspectsOutput(node) ? 'value' : 'data'] = binding;
    }
    if (node.kind === 'wait') node.inputs.seconds = 1;
    if (node.kind === 'wait_event') node.inputs.seconds = 30;
    const defaultChildRoute = node.kind === 'if' ? 'true' :
      isEventOrFormWait(node) ? 'received' : 'next';
    if (gap) {
      draft.value.steps = draft.value.steps.map((item) =>
        item.id === gap.id ? node : item,
      );
      const routes = branchOptions(node).map((option) => option.value);
      for (const child of children) {
        if (!routes.includes(child.route)) child.route = defaultChildRoute;
        invalidate(child.id);
      }
    } else draft.value.steps.push(node);
    if (before) {
      before.after = node.id;
      before.route = defaultChildRoute;
      invalidate(before.id);
    }
    addAt.value = null;
    openStep(node.id);
  }
  function canReconnect(sourceId: string, route: Route, targetId: string) {
    const source = stepMap.value.get(sourceId);
    const target = stepMap.value.get(targetId);
    if (
      !source ||
      !target?.after ||
      source.kind === 'gap' ||
      source === target ||
      (target.after === sourceId && target.route === route) ||
      target.merge_from?.includes(sourceId) ||
      ancestors(source).some((parent) => parent.id === targetId)
    )
      return false;
    const routes = branchOptions(source);
    if (
      routes.length
        ? !routes.some((port) => port.value === route)
        : route !== 'next'
    )
      return false;

    // Reparenting also moves the target's descendants between loop scopes.
    function scope(node: WorkflowStep): string {
      const owners: string[] = [];
      let current: WorkflowStep | undefined = node;
      const seen = new Set<string>();
      while (current?.after && !seen.has(current.id)) {
        seen.add(current.id);
        const moved = current.id === targetId;
        const after: string = moved ? sourceId : current.after;
        if ((moved ? route : current.route) === 'each') owners.push(after);
        current = stepMap.value.get(after);
      }
      return JSON.stringify(owners);
    }
    return draft.value!.steps.every((node) => {
      if (node.kind === 'return') return scope(node) === '[]';
      if (!node.merge_from?.length) return true;
      const group = scope(node);
      return node.merge_from.every((id) => {
        const other = stepMap.value.get(id);
        return other && scope(other) === group;
      });
    });
  }
  function reconnect(source: string, route: Route, id: string) {
    if (busy.value || !canReconnect(source, route, id)) return;
    const target = stepMap.value.get(id)!;
    target.after = source;
    target.route = route;
    for (const step of draft.value!.steps) {
      if (step.id === id || ancestors(step).some((parent) => parent.id === id))
        delete draft.value!.pins[step.id];
    }
    invalidate(id);
  }
  function changeBranch(route: Route) {
    if (!selected.value) return;
    selected.value.route = route;
    invalidate(selected.value.id);
  }
  function removeStep(leaveGap = true, id = selectedId.value) {
    const node = stepMap.value.get(id);
    if (busy.value || !draft.value || !node?.after) return;
    const pending =
      pendingSource.value?.stepId === id ? pendingSource.value : undefined;
    const children = draft.value.steps.filter((child) => child.after === id);
    const replacement = pending?.replacement;
    const gap =
      replacement?.node ??
      (leaveGap && !pending && children.length
        ? { ...step('gap', node.after, node.route), position: node.position }
        : undefined);

    if (!pending) {
      // A pin can hide a broken binding or use the old branch's output.
      for (const item of draft.value.steps) {
        if (
          item.id === id ||
          ancestors(item).some((parent) => parent.id === id)
        )
          delete draft.value.pins[item.id];
      }
    }
    invalidate(id);
    for (const child of children) {
      child.after = gap?.id ?? node.after;
      child.route =
        replacement?.routes.get(child.id) ?? (gap ? child.route : node.route);
    }
    for (const item of draft.value.steps) {
      if (item.merge_from?.includes(id))
        item.merge_from = item.merge_from.filter((source) => source !== id);
    }
    if (pending) pendingSource.value = undefined;
    draft.value.steps = draft.value.steps.flatMap((item) =>
      item.id === id ? (gap ? [gap] : []) : [item],
    );
    const nextId = gap?.id ?? node.after;
    select(nextId);
    if (logStep.value === id) logStep.value = nextId;
    review();
  }
  function removeCanvasStep(id: string, leaveGap = true) {
    removeStep(leaveGap, id);
    nextTick(() =>
      workspace.value
        ?.querySelector<HTMLElement>('.step-card[aria-pressed="true"]')
        ?.focus({ preventScroll: true }),
    );
  }
  function addField() {
    const name = fieldName.value.trim();
    if (!name || !selected.value) return;
    if (Object.hasOwn(selected.value.inputs, name)) {
      announce(t('chooseAUniqueFieldName'), true);
      return;
    }
    setInput(name, '');
    expandedFields.value.add(name);
    fieldName.value = '';
  }
  function latestTriggerReading() {
    const step = trigger.value;
    const device = store.devices.find((item) => item.id === step?.device_id);
    const ports = device?.ports;
    if (!device || !ports || device.available === false || device.sensor_error)
      return {};
    const definition = definitionFor(store.board, device);
    const event = definition?.events?.find(
      (event) => event.name === step?.capability,
    );
    const useOutputs = event?.sample_from_outputs === true;
    if (
      !useOutputs &&
      !definition?.actions?.some(
        (action) =>
          action.sample_interval_ms &&
          (step?.capability === 'value_changed' ||
            step?.capability === `completed_${action.name}`),
      )
    )
      return {};
    const fields = event?.payload ?? [];
    return Object.fromEntries(
      fields
        .filter(
          (field) =>
            Object.hasOwn(ports, field.name) &&
            (!useOutputs || field.nullable || ports[field.name] !== null),
        )
        .map((field) => [field.name, ports[field.name]]),
    );
  }
  const samplePlaceholder = computed(() =>
    JSON.stringify(latestTriggerReading(), null, 2),
  );
  function parseSample() {
    if (!sampleText.value.trim()) return;
    const sample = JSON.parse(sampleText.value);
    if (!sample || Array.isArray(sample) || typeof sample !== 'object')
      throw new Error(t('triggerSamplesMustBeAJsonObject'));
    return sample;
  }
  function useTriggerSample(payload: Record<string, unknown>) {
    const id = trigger.value?.id;
    if (!id) return;
    sampleText.value = JSON.stringify(payload, null, 2);
    invalidate(id);
    const snapshot = { payload };
    outputs.value[id] = snapshot;
    results.value[id] = { status: 'succeeded', output: snapshot };
    announce(t('eventCaptured'));
  }
  function useWebhookSample(payload: Record<string, unknown>) {
    useTriggerSample(payload);
    showingLiveRun.value = false;
    logStep.value = trigger.value?.id || '';
    runLogOpen.value = true;
    showSampleEditor.value = true;
  }
  async function run(mode: 'step' | 'through' | 'workflow') {
    const stepId = mode === 'through' ? selectedId.value : trigger.value?.id;
    if (
      !current.value ||
      !draft.value ||
      !stepId ||
      (mode === 'workflow' && draftTestBlocked.value) ||
      (pluginSettingsBlockRun.value && stepId === selectedId.value)
    )
      return;
    const testDraft = draft.value;
    const workflowId = current.value.id;
    await requestWork(t('running'), async () => {
      const event_samples: Record<string, Record<string, unknown>> = {};
      const selectedStep = stepMap.value.get(stepId);
      const eventTestSteps = mode === 'workflow' ? eventWaitSteps.value :
        mode === 'through' && selectedStep ? stepsThrough(selectedStep) : [];
      for (const step of eventTestSteps) {
        if (!isEventOrFormWait(step)) continue;
        if (step.inputs.seconds !== null && eventTestRoutes.value[step.id] !== 'received') continue;
        try {
          const sample = JSON.parse(eventSampleText.value[step.id] ?? (step.kind === 'wait_form' ? waitFormSample(step) : '{}'));
          if (!sample || typeof sample !== 'object' || Array.isArray(sample)) throw new Error();
          event_samples[step.id] = sample;
        } catch {
          throw new Error(t('workflowEventSampleInvalid', [label(step)]));
        }
      }
      const triggerPinned =
        !!trigger.value && Object.hasOwn(testDraft.pins, trigger.value.id);
      const sample = triggerPinned ? undefined : parseSample();
      const fallback_sample =
        sample === undefined && !triggerPinned
          ? latestTriggerReading()
          : undefined;
      const progressId = Array.from(
        crypto.getRandomValues(new Uint8Array(16)),
        (value) => value.toString(16).padStart(2, '0'),
      ).join('');
      testProgress.value = { workflowId, id: progressId };
      const result = await $fetch<WorkflowRun>('/api/workflows/test', {
        method: 'POST',
        body: {
          draft: testDraft,
          workflow_id: workflowId,
          mode,
          step_id: stepId,
          sample,
          fallback_sample,
          event_samples,
          progress_id: progressId,
        },
      });
      showingLiveRun.value = false;
      latestTestRun.value = result;
      if (result.steps[inspectionPreviewId.value])
        inspectionPreviewId.value = '';
      if (mode === 'workflow') {
        results.value = {};
        outputs.value = {};
      } else {
        // Invalidate only paths whose inputs actually changed in this run.
        const changed = Object.entries(result.steps).filter(
          ([id, item]) =>
            JSON.stringify(item.output) !== JSON.stringify(outputs.value[id]),
        );
        for (const [id] of changed) invalidate(id);
      }
      for (const [id, item] of Object.entries(result.steps)) {
        results.value[id] = item;
        if (item.output) outputs.value[id] = item.output;
        else delete outputs.value[id];
      }
      if (Object.keys(result.steps).length) {
        runLogOpen.value = true;
        if (mode !== 'workflow') logStep.value = stepId;
      }
      if (result.status === 'failed') {
        announce(
          Object.values(result.steps).find((item) => item.error)?.error ||
            t('aStepFailed'),
          true,
        );
      } else if (
        result.steps[stepId]?.status === 'skipped' &&
        mode === 'through'
      ) {
        announce(t('thisSampleTookADifferentBranchThe'));
      } else {
        announce(t('draftRunFinished'));
      }
    });
  }
  const { showHistory, prepareReplay, replayStep, restoreRevision } =
    useWorkflowHistory({
      current,
      draft,
      stage,
      history,
      revisions,
      selectedRun,
      replay,
      replayResult,
      stepMap,
      trigger,
      ancestors,
      requestWork,
      upsert,
      review,
      announce,
    });

  function formatNextRun(workflow: Workflow) {
    if (!workflow.next_run) return '';
    return new Date(workflow.next_run * 1000).toLocaleString(locale.value, {
      dateStyle: 'medium',
      timeStyle:
        (workflow.schedule_interval_seconds || 60) % 60 ? 'medium' : 'short',
      timeZone: workflow.schedule_timezone || undefined,
    });
  }
  let scheduleTimer: ReturnType<typeof setInterval> | undefined;
  let scheduleRefreshing = false;
  watch(pickerOpen, async (open, wasOpen) => {
    if (open) pickerOpener = document.activeElement as HTMLElement | null;
    await nextTick();
    if (open && stage.value !== 'trigger')
      (pickerInput.value ?? pickerHeading.value)?.focus();
    else if (wasOpen && stage.value === 'review' && pickerOpener?.isConnected)
      pickerOpener.focus();
  });
  const latestRunActivity = computed(
    () =>
      store.activity.find(
        (entry) =>
          entry.kind === 'workflow' &&
          entry.detail.workflow_id === current.value?.id &&
          entry.detail.run_id,
      )?.id,
  );

  function displayLiveRun(run: WorkflowRun) {
    if (run.id === liveRun.value?.id && run.status === liveRun.value.status)
      return;
    liveRun.value = run;
    showingLiveRun.value = true;
    runLogOpen.value = true;
    if (stage.value === 'runs') {
      history.value = [
        run,
        ...history.value.filter((item) => item.id !== run.id),
      ].slice(0, 30);
      if (!selectedRun.value || selectedRun.value.id === run.id)
        selectedRun.value = run;
    }
  }
  async function refreshLiveRun(id: string, signal?: AbortSignal) {
    try {
      const [run] = await $fetch<WorkflowRun[]>(`/api/workflows/${id}/runs`, {
        query: { limit: 1 },
        signal,
      });
      if (run && !signal?.aborted && current.value?.id === id)
        displayLiveRun(run);
    } catch {
      // Retry on the next run update.
    }
  }
  async function refreshActiveRun(id: string) {
    try {
      const run = await $fetch<ActiveWorkflowRun | null>(`/api/workflows/${id}/active-run`);
      if (current.value?.id !== id) return;
      const completed = activeRun.value && !run;
      activeRun.value = run;
      if (completed) await refreshLiveRun(id);
    } catch {
      // Keep the last known run during a connection interruption.
    }
  }
  watch(
    [() => current.value?.id, () => current.value?.published_revision, latestRunActivity],
    ([id], _, onCleanup) => {
      if (!id || !current.value?.published_revision) return;
      const controller = new AbortController();
      onCleanup(() => controller.abort());
      void refreshLiveRun(id, controller.signal);
    },
  );
  watch(
    [() => current.value?.id, () => current.value?.published_revision],
    ([id, revision], _, onCleanup) => {
      if (!id || !revision) return;
      let disposed = false;
      let timer: ReturnType<typeof setTimeout>;
      async function poll() {
        clockSeconds.value = Date.now() / 1000;
        await refreshActiveRun(id!);
        if (!disposed) timer = setTimeout(poll, 1000);
      }
      void poll();
      onCleanup(() => {
        disposed = true;
        clearTimeout(timer);
      });
    },
  );

  watch(webhookReceipt, (receipt) => {
    const node = trigger.value;
    if (
      !receipt ||
      node?.capability !== webhookTrigger ||
      (liveRun.value?.started_at ?? 0) >= receipt.received_at
    )
      return;
    results.value[node.id] = {
      status: 'succeeded',
      output: { payload: receipt.payload },
    };
    showingLiveRun.value = false;
    runLogOpen.value = true;
  });
  watch(
    [stage, choosingTrigger, triggerSourceToCreate],
    () => {
      if (stage.value === 'trigger' && !triggerSourceToCreate.value)
        (choosingTrigger.value
          ? pickerInput.value
          : pickerHeading.value
        )?.focus();
    },
    { flush: 'post' },
  );
  watch(
    [stage, selectedId],
    () => {
      if (workflowDialogOpen.value)
        dialogHeading.value?.focus({ preventScroll: true });
      else if (stage.value === 'runs') stageHeading.value?.focus();
    },
    { flush: 'post' },
  );
  onBeforeRouteUpdate(async (to, from) => {
    if (
      to.query.workflow === from.query.workflow ||
      to.query.workflow === current.value?.id
    )
      return;
    return await discardDraft();
  });
  onBeforeRouteLeave(() => !store.authenticated || discardDraft());

  function loadWorkflowFromRoute() {
    const match = workflows.value.find(
      (item) => item.id === route.query.workflow,
    );
    if (match?.id === current.value?.id) return;
    if (match) load(match);
    else clearWorkflow();
    announce('');
  }
  watch(() => route.query.workflow, loadWorkflowFromRoute);

  onMounted(async () => {
    webhookOrigin.value = window.location.origin;
    void refreshForms().then(() => {
      if (trigger.value?.capability === formTrigger && sampleText.value === '{}')
        sampleText.value = triggerExample();
    }).catch(() => undefined);
    await requestWork(t('loading'), async () => {
      await store.load();
      loadWorkflowFromRoute();
    });
    scheduleTimer = setInterval(async () => {
      const selected = current.value;
      const now = Date.now() / 1000;
      if (!selected?.next_run || selected.next_run > now) return;
      const seconds = selected.schedule_interval_seconds;
      if (seconds) {
        selected.next_run = (Math.floor(now / seconds) + 1) * seconds;
        return;
      }
      if (scheduleRefreshing) return;
      scheduleRefreshing = true;
      try {
        const list = await $fetch<Workflow[]>('/api/workflows');
        const fresh = list.find((item) => item.id === selected.id);
        if (current.value === selected && fresh)
          selected.next_run = fresh.next_run;
      } catch {
        /* Keep the last known schedule during a connection interruption. */
      } finally {
        scheduleRefreshing = false;
      }
    }, 1000);
  });
  onBeforeUnmount(() => clearInterval(scheduleTimer));

  const editor = {
    workflowDialogOpen,
    busy,
    message,
    error,
    announce,
    draft,
    current,
    start,
    workflows,
    workflowSearch,
    visibleWorkflows,
    workflowLocation,
    workflowStatus,
    runManual,
    activeRun,
    waitingMessage,
    waitSecondsRemaining,
    cancelRun,
    eventWaitSteps,
    incompleteEventWait,
    formPublicationRequired,
    eventTestRoutes,
    eventSampleText,
    waitDeviceOptions,
    allowFormWait,
    setWaitSource,
    setWaitDevice,
    setWaitEvent,
    toggleWorkflow,
    removeWorkflow,
    formatNextRun,
    stage,
    dirty,
    triggerReady,
    hasActions,
    draftTestBlocked,
    run,
    save,
    draftIsPublished,
    publish,
    manualTrigger,
    review,
    showHistory,
    history,
    selectedRun,
    runOptions,
    stepMap,
    label,
    runStatusLabel,
    prepareReplay,
    replay,
    replayStep,
    replayResult,
    revisions,
    locale,
    restoreRevision,
    hasGaps,
    invalidBindings,
    invalidMerges,
    hasEffects,
    trigger,
    openStep,
    selectedId,
    displayedResults,
    displayedRun,
    stepProgress,
    stepIcon,
    showingLiveRun,
    selectCanvasStep,
    selectLogStep,
    removeCanvasStep,
    chooseAdd,
    chooseAddOnBranch,
    canReconnect,
    reconnect,
    runLogOpen,
    logEntries,
    loggedStep,
    logStatus,
    loggedPreview,
    loggedResult,
    loggedOutput,
    loggedInspection,
    pickerOpen,
    triggerSourceToCreate,
    pickerCategory,
    backToPickerCategories,
    dismissWorkflowDialog,
    addAt,
    choosingTrigger,
    triggerChoiceLabel,
    pickerSearch,
    triggerGroups,
    triggerChoice,
    selectTriggerDevice,
    matchingReadingSourceTypes,
    workflowIcon,
    triggerDevices,
    triggerName,
    triggerEvents,
    triggerEvent,
    sampledReading,
    selectedEvent,
    triggerSettings,
    setScheduleMode,
    scheduleAmount,
    scheduleUnits,
    scheduleUnit,
    weekdays,
    thresholdSourceTypes,
    thresholdDevice,
    thresholdDevices,
    sourceScopeLabel,
    thresholdPorts,
    selectedThresholdPort,
    thresholdInterface,
    continuousThresholdInterval,
    webhookTrigger,
    formTrigger,
    triggerFormLink,
    waitFormLink,
    updateWaitForm,
    waitFormSample,
    webhookDetailsOpen,
    chosenTriggerSource,
    isSharedSource,
    copyTriggerSource,
    triggerSourceChanged,
    triggerChoiceReady,
    triggerConsumers,
    triggerChanged,
    showSampleEditor,
    specialTriggerSet,
    applyTrigger,
    subworkflowDefaultsText,
    pickerCategoryId,
    addBranches,
    newRoute,
    insertStep,
    visiblePickerSections,
    openPickerCategory,
    newSourceName,
    triggerSourceCopy,
    triggerSourceSaved,
    closeTriggerSourceBuilder,
    webhookUrl,
    webhookConnection,
    toggleWebhookToken,
    selected,
    currentDevice,
    selectedSource,
    currentSource,
    sharedSourceSettings,
    sourceBuilder,
    pluginSettingsBlockRun,
    canTestStep,
    runSelectedStep,
    sampleReady,
    sampleOutput,
    pinOutput,
    unpinOutput,
    webhookReceipt,
    canUseWebhookSample,
    useWebhookSample,
    sampleText,
    samplePlaceholder,
    invalidate,
    inspecting,
    choosingComparisonValue,
    scriptedStep,
    buildingConditionData,
    mergePrimary,
    mergeChoices,
    toggleMergeSource,
    previousInputStep,
    inputSources,
    inputSourceLabel,
    canEditTriggerSample,
    capability,
    results,
    declaredOutput,
    visibleBinding,
    bindingKey,
    pickOutput,
    picked,
    comparisonEditor,
    pathLabel,
    parentBranches,
    actionOptions,
    changeBranch,
    setCapability,
    usesPluginForm,
    copySourceToWorkflow,
    currentDefinition,
    stepOutput,
    inputFields,
    stepInputErrors,
    bindingChoices,
    bindingLabel,
    pluginInputSample,
    setInput,
    instanceSettingsPending,
    sourceSaved,
    recordingReading,
    hasGapOnPath,
    invalidFields,
    conditionModes,
    setConditionMode,
    allowShownOutputDrop,
    dropShownOutput,
    shownBinding,
    javascriptCondition,
    sharedValueCondition,
    comparisonRows,
    removeCase,
    removeRule,
    comparisonOptions,
    groupedCondition,
    caseCondition,
    addRule,
    addCase,
    expandedFields,
    needsValue,
    setInputExpanded,
    removeField,
    transformStep,
    conditionBinding,
    conditionSource,
    conditionValueType,
    conditionMissingSources,
    fieldName,
    addField,
    iterationPath,
    inspectsOutput,
    runResult,
    inspectionResult,
    failedConditionPrerequisite,
    branchLabel,
    inspectionPreviewId,
    shownSource,
    shownSample,
    showNeedsEarlierRun,
    removeStep,
    openDefaultInputs,
    nextSteps,
    nextStepOptions,
    needsSourceSave,
    stageHeading,
    workspace,
    pickerHeading,
    pickerInput,
    dialogHeading,
  };
  provide(workflowEditorKey, editor);
  return editor;
}
