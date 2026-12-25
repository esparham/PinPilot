import { bindingValue, type Binding } from '~/utils/workflow';
import {
  deviceNameTaken,
  usePinpilot,
  type Device,
  type FieldMapping,
  type PreviewResult,
} from '~/composables/usePinpilot';
import type {
  SourceBuilderEvents,
  SourceBuilderProps,
} from '~/types/sourceBuilder';

export function useSourceBuilder(
  props: SourceBuilderProps,
  events: SourceBuilderEvents,
) {
  const { t } = useI18n();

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
  const store = usePinpilot();
  const { ask } = useAppConfirm();

  const validPanel = ref(true);
  const workflowOnly = computed(
    () => props.workflowSource || props.device?.workflow_only,
  );
  const isHttp = computed(() => props.definition?.setup_editor === 'http');
  const isAi = computed(() => props.kind === 'ai_source');
  const schema = computed(() => {
    const fields = props.definition?.options_schema || [];
    if (!isAi.value) return fields;
    return fields.map((field: any) => {
      if (field.name === 'system_prompt')
        return {
          ...field,
          label: t('aiSystemInstructions'),
          help: t('aiSystemInstructionsHelp'),
        };
      if (field.name === 'prompt')
        return {
          ...field,
          label: t('aiDefaultPrompt'),
          help: t('aiDefaultPromptHelp'),
        };
      return field;
    });
  });
  const fieldByName = computed(() =>
    Object.fromEntries(
      (props.actionFields ?? []).map((field) => [field.name, field]),
    ),
  );
  const actionPrompt = computed(() =>
    isAi.value ? fieldByName.value.prompt : undefined,
  );
  const otherActionFields = computed(() =>
    (props.actionFields ?? []).filter(
      (field) => !(isAi.value && field.name === 'prompt'),
    ),
  );
  function actionBinding(field: any) {
    const scriptInput =
      props.kind === 'script_source' && field.name === 'input';
    return {
      field: scriptInput
        ? { ...field, label: t('scriptInput'), help: t('scriptInputHelp') }
        : field,
      preferObject: scriptInput,
      modelValue: props.actionInputs?.[field.name],
      choices: field.literalOnly ? [] : (props.bindingChoices ?? []),
      picked: field.literalOnly ? null : props.picked,
      bindingLabel: props.bindingLabel,
      error: props.inputErrors?.[field.name],
      clearable: field.required === false,
      resolveSample: props.resolveSample,
    };
  }
  function actionText(name: string, fallback: string) {
    return props.actionInputs?.[name] ?? fallback;
  }
  function reviewRequestValue(name: 'url' | 'method') {
    const input = props.actionInputs?.[name];
    if (!bindingValue(input)) return input ?? options.value[name];
    return (
      props.resolveSample?.(input) ??
      props.bindingLabel?.(input) ??
      t('fromAStep')
    );
  }
  function textInput(name: string, value: string) {
    events.input(name, value === '' ? undefined : value);
  }
  const workflowBodyFormat = ref<'json' | 'text'>();
  const bodyFormat = computed(
    () =>
      workflowBodyFormat.value ??
      (typeof props.actionInputs?.body === 'string' ||
      (props.actionInputs?.body === undefined &&
        options.value.body_format === 'text')
        ? 'text'
        : 'json'),
  );
  function bodyText() {
    const value =
      props.actionInputs?.body === undefined
        ? savedRequestValue('body')
        : props.actionInputs.body;
    if (value === undefined) return '';
    return bodyFormat.value === 'text' && typeof value === 'string'
      ? value
      : JSON.stringify(value, null, 2);
  }
  function setBody(input: HTMLTextAreaElement) {
    input.setCustomValidity('');
    if (bodyFormat.value === 'text') {
      textInput('body', input.value);
      return;
    }
    try {
      events.input(
        'body',
        input.value.trim() ? JSON.parse(input.value) : undefined,
      );
    } catch {
      input.setCustomValidity(t('enterValidJson'));
      input.reportValidity();
    }
  }
  function savedRequestValue(name: string) {
    const values = options.value;
    const raw = name === 'body' ? values.body_json : values[name + '_json'];
    if (
      typeof raw !== 'string' ||
      (name === 'body' && values.body_format === 'text')
    )
      return raw;
    try {
      return JSON.parse(raw);
    } catch {
      return undefined;
    }
  }

  const hasSetupFields = computed(() =>
    schema.value.some((field: { hidden?: boolean }) => !field.hidden),
  );
  const hasScriptEditor = computed(() =>
    schema.value.some(
      (option: { editor?: string }) => option.editor === 'javascript',
    ),
  );
  const runtimeStatus = ref<Record<string, string>>({});
  onMounted(async () => {
    if (!hasScriptEditor.value) return;
    try {
      runtimeStatus.value = await $fetch<Record<string, string>>(
        '/api/diagnostics/runtimes',
      );
    } catch {
      runtimeStatus.value = {};
    }
  });
  const declaredOutputs = computed(() => props.definition?.outputs || []);

  const step = ref(1);
  const busy = ref(false);
  const message = ref('');
  const messageLevel = ref<'ok' | 'error'>('ok');

  const name = ref(props.device?.name || props.initialName || props.kindName);
  const pinCount = computed(() =>
    props.workflowSource && !props.device ? (props.definition?.pins ?? 0) : 0,
  );
  const fixedPins = computed<number[] | undefined>(
    () => props.definition?.pin_constraints?.fixed_bcm,
  );
  const pins = ref<number[]>(fixedPins.value?.slice() ?? []);
  const validPins = computed(
    () =>
      !pinCount.value ||
      (pins.value.length === pinCount.value &&
        Array.from(pins.value).every(
          (pin) => Number.isInteger(pin) && pin >= 0,
        ) &&
        new Set(pins.value).size === pinCount.value),
  );
  const options = ref<Record<string, any>>(initialOptions(props.device));
  const fields = ref<FieldMapping[]>(normaliseFields(options.value.fields));

  const preview = ref<PreviewResult | null>(null);
  let testingWorkflowRequest = false;
  function useWorkflowResponse() {
    const result = props.workflowOutput?.result;
    preview.value =
      result && Object.hasOwn(result, 'response_body')
        ? {
            status_code: result.status_code,
            ok: result.ok,
            content_type: '',
            data: result.response_body,
            paths: [],
            ports: props.workflowOutput?.state?.ports,
          }
        : null;
    if (preview.value?.ok && testingWorkflowRequest && !props.sharedSource)
      step.value = 2;
    testingWorkflowRequest = false;
  }
  watch(
    () => props.workflowOutput,
    () => {
      if (props.embedded && isHttp.value) useWorkflowResponse();
    },
    { immediate: true },
  );
  const genericPreview = ref<Record<string, any> | null>(null);
  const previewError = ref('');
  const previewLoading = ref(false);
  const configurationForm = ref<Pick<
    HTMLFormElement,
    'checkValidity' | 'reportValidity'
  > | null>(null);

  const dirty = ref(false);
  const initialSnapshot = ref('');

  function defaultsFromSchema(): Record<string, any> {
    const options = props.definition?.options_schema || [];
    return Object.fromEntries(
      options
        .filter((option: { default?: unknown }) => option.default !== undefined)
        .map((option: { name: string; default: unknown }) => [
          option.name,
          option.default,
        ]),
    );
  }
  function initialOptions(device?: Device | null) {
    const saved = device ?? props.copyFrom;
    const initial = {
      ...defaultsFromSchema(),
      ...(props.workflowSource && isHttp.value ? { url: '' } : {}),
      ...JSON.parse(JSON.stringify(saved?.options ?? {})),
    };
    return initial;
  }

  function setHttpCredential(id: string | undefined) {
    options.value.credential_id = id || '';
    if (id)
      Object.assign(options.value, {
        token: '',
        password: '',
        api_key_value: '',
      });
  }

  function mappingType(type: string) {
    if (type === 'string') return 'text';
    if (type === 'null') return 'json';
    return type || 'json';
  }

  function normaliseFields(raw: any): FieldMapping[] {
    let list = raw;
    if (typeof list === 'string') {
      try {
        list = JSON.parse(list);
      } catch {
        list = [];
      }
    }
    if (!Array.isArray(list)) return [];
    return list.map((field: any) => ({
      name: field.name || '',
      path: field.path || '',
      type: mappingType(field.type),
      reduce: field.reduce || '',
      map: field.map || '',
      label: field.label || '',
      unit: field.unit || '',
    }));
  }

  const mappedPaths = computed(() =>
    fields.value.map((field) => field.path).filter(Boolean),
  );
  const livePorts = computed(() => preview.value?.ports || {});
  const fieldErrors = computed(() => preview.value?.field_errors || {});

  /** Ports produced by the custom JavaScript transform, reported by the editor. */
  const transformPorts = ref<Record<string, any>>({});
  const transformPending = ref(false);
  const invalidTransformNames = ref(false);

  /**
   * The full port list the source will actually publish.
   *
   * Mapped fields first, then transform ports on top, because a transform key
   * with the same name overrides the mapping. Showing only the mapped fields in
   * the Publish step understated the real contract.
   */
  const publishedPorts = computed(() => ({
    ...livePorts.value,
    ...transformPorts.value,
  }));
  const publishedCount = computed(
    () => Object.keys(publishedPorts.value).length,
  );

  /** Ports the non-HTTP preview actually returned. */
  const genericPorts = computed(() => genericPreview.value || {});

  const canTest = computed(() =>
    isHttp.value ? Boolean(options.value.url?.trim()) : true,
  );
  const hasRequestUrl = computed(() => {
    const url = props.actionInputs?.url;
    return (
      bindingValue(url) ||
      canTest.value ||
      !String(options.value.url || '').trim()
    );
  });
  const duplicateName = computed(() =>
    deviceNameTaken(store.devices, name.value, props.device?.id),
  );
  const canSave = computed(
    () =>
      validPanel.value &&
      validPins.value &&
      !duplicateName.value &&
      Boolean(name.value.trim()) &&
      (!isHttp.value ||
        (hasRequestUrl.value &&
          !transformPending.value &&
          !invalidTransformNames.value)),
  );

  /* ------------------------------------------------------------ step navigation */

  /** The HTTP flow has three steps; every other plugin is configured in one. */
  const lastStep = computed(() => (isHttp.value ? 3 : 1));
  const isLastStep = computed(() => step.value >= lastStep.value);

  /**
   * Whether the current step is complete enough to move on.
   */
  const canAdvance = computed(() => {
    if (!isHttp.value) return canSave.value;
    if (step.value === 1)
      return (
        !duplicateName.value &&
        Boolean(name.value.trim()) &&
        hasRequestUrl.value
      );
    if (step.value === 2) {
      return !transformPending.value && !invalidTransformNames.value;
    }
    return canSave.value;
  });

  const nextLabel = computed(() => {
    if (step.value === 1) return t('nextResponse');
    if (step.value === 2) return t('nextReview');
    return t('save');
  });

  /** Why the current step cannot advance, so the button is never a dead end. */
  const advanceHint = computed(() => {
    if (!isHttp.value || canAdvance.value) return '';
    if (step.value === 1) {
      if (!name.value.trim()) return t('giveTheSourceANameToContinue');
      return t('addARequestUrlToContinue');
    }
    if (step.value === 2) {
      if (transformPending.value) return t('checkingJavascriptOutputs');
      if (invalidTransformNames.value)
        return t('giveEachJavascriptOutputAUniqueName');
    }
    return '';
  });

  async function nextStep() {
    if (!canAdvance.value) return;
    // A non-HTTP plugin has a single step, so the primary button saves directly.
    // Without this guard it fell into the HTTP branch below and ran an HTTP
    // request against a source that has no URL.
    if (!isHttp.value) {
      await save();
      return;
    }
    if (step.value === 1) {
      step.value = 2;
      return;
    }
    if (step.value === 2) {
      step.value = 3;
      return;
    }
    await save();
  }

  function previousStep() {
    if (step.value > 1) step.value -= 1;
  }

  watch([dirty, busy], () => {
    if (props.embedded) events.settingsPending(dirty.value || busy.value);
  });
  onBeforeUnmount(() => {
    if (props.embedded) events.settingsPending(false);
  });

  function snapshot() {
    return JSON.stringify({
      name: name.value,
      options: options.value,
      fields: fields.value,
      pins: pins.value,
    });
  }

  watch(
    [name, options, fields, pins],
    () => {
      dirty.value = snapshot() !== initialSnapshot.value;
    },
    { deep: true },
  );

  onMounted(() => {
    initialSnapshot.value = snapshot();
  });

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
    step.value = 1;
    busy.value = false;
    message.value = '';
    messageLevel.value = 'ok';
    name.value = device?.name || props.initialName || props.kindName;
    pins.value = fixedPins.value?.slice() ?? [];
    validPanel.value = true;
    options.value = initialOptions(device);
    fields.value = normaliseFields(options.value.fields);
    if (props.embedded && isHttp.value) useWorkflowResponse();
    else preview.value = null;
    genericPreview.value = null;
    transformPorts.value = {};
    transformPending.value = false;
    invalidTransformNames.value = false;
    previewError.value = '';
    previewLoading.value = false;
    dirty.value = false;
    initialSnapshot.value = snapshot();
  }

  watch(
    [() => props.kind, () => props.device?.id],
    ([kind, id], [oldKind, oldId]) => {
      if (props.embedded && kind === oldKind && !oldId && id) return;
      resetFor(props.device);
    },
  );

  function addFieldFromTree(path: string, value: any, type: string) {
    // Strip wildcard and index markers before deriving a name, so
    // "slideshow.slides[*]" becomes "slides" rather than "_".
    const base = (
      path
        .replace(/\[\*\]/g, '')
        .replace(/\[\d+\]/g, '')
        .split(/[.[\]]+/)
        .filter(Boolean)
        .pop() || 'value'
    )
      .replace(/[^A-Za-z0-9_]/g, '_')
      .replace(/^(\d)/, 'f_$1')
      .toLowerCase();
    let portName = base || 'value';
    let suffix = 2;
    while (fields.value.some((field) => field.name === portName))
      portName = `${base}_${suffix++}`;
    fields.value = [
      ...fields.value,
      {
        name: portName,
        path,
        type: mappingType(type === 'object' ? 'json' : type),
        reduce: '',
        map: '',
        label: portName,
        unit: '',
      },
    ];
  }

  function testWorkflowRequest() {
    testingWorkflowRequest = true;
    events.run();
  }

  async function testRequest() {
    previewLoading.value = true;
    previewError.value = '';
    message.value = '';
    try {
      const result: PreviewResult = await store.previewHttpSource(
        { ...options.value, js_transform: '', fields: fields.value },
        (props.device ?? props.copyFrom)?.id,
      );
      preview.value = result;
      if (result.ok) {
        if (step.value === 1) step.value = 2;
      }
    } catch (error: any) {
      previewError.value =
        error?.data?.detail || error?.message || t('couldNotRunThisRequest');
      preview.value = null;
    } finally {
      previewLoading.value = false;
    }
  }

  /**
   * Re-resolve the mapped ports against the response already in hand.
   *
   * Step 3 shows the values a source will publish, so it must follow the field
   * list. Without this, adding a field in step 2 left step 3 claiming "No ports
   * mapped yet" until the request was run again.
   */
  let resolveTimer: ReturnType<typeof setTimeout> | null = null;
  function scheduleResolve() {
    if (!preview.value) return;
    if (resolveTimer) clearTimeout(resolveTimer);
    resolveTimer = setTimeout(async () => {
      const response = preview.value;
      const mappings = fields.value;
      if (!response) return;
      try {
        const result = await store.resolveHttpFields(
          { ...options.value, js_transform: '', fields: mappings },
          response.data,
        );
        // Keep the response body we already have; only the resolved ports change.
        if (preview.value === response && fields.value === mappings) {
          preview.value = {
            ...response,
            ports: result.ports || {},
            field_errors: result.field_errors || {},
          };
        }
      } catch {
        // A half-typed path must not blank the panel; the mapper shows the error.
      }
    }, 350);
  }

  watch(fields, scheduleResolve, { deep: true });
  onBeforeUnmount(() => {
    if (resolveTimer) clearTimeout(resolveTimer);
  });
  /** Read one live sample from any non-HTTP source plugin. */
  async function testSource() {
    if (!(await validateConfiguration())) return;
    previewLoading.value = true;
    previewError.value = '';
    if (hasScriptEditor.value) genericPreview.value = null;
    try {
      const result = await $fetch<{ preview: Record<string, any> }>(
        '/api/plugin-packages/preview/' + props.kind,
        {
          method: 'POST',
          body: {
            options: options.value,
            instance_id: (props.device ?? props.copyFrom)?.id,
          },
        },
      );
      genericPreview.value = result.preview || {};
      if (!hasScriptEditor.value) {
        const count = Object.keys(genericPreview.value).length;
        message.value = t('portsRead', { source: props.kindName }, count);
        messageLevel.value = 'ok';
      }
    } catch (error: any) {
      previewError.value =
        error?.data?.detail || error?.message || t('couldNotReadThisSource');
      genericPreview.value = null;
    } finally {
      previewLoading.value = false;
    }
  }

  async function validateConfiguration() {
    const form = configurationForm.value;
    if (!form || form.checkValidity()) return true;
    await nextTick();
    return form.reportValidity();
  }

  async function save() {
    if (props.sharedSource || busy.value || !canSave.value) return false;
    busy.value = true;
    try {
      if (!(await validateConfiguration())) return false;
      const payload = {
        name: name.value.trim(),
        kind: props.kind,
        pins:
          props.device?.pins ??
          (props.device?.pin != null
            ? [props.device.pin]
            : pinCount.value
              ? pins.value
              : undefined),
        workflow_only: props.workflowSource,
        copy_source_id: props.copyFrom?.id,
        options: isHttp.value
          ? { ...options.value, fields: fields.value }
          : options.value,
      };
      let deviceId: string;
      if (props.device) {
        deviceId = props.device.id;
        await store.updateDevice(deviceId, payload);
      } else {
        const created = await store.createDevice(payload);
        deviceId = created.id;
      }
      dirty.value = false;
      initialSnapshot.value = snapshot();
      events.saved(deviceId);
      if (!props.embedded) events.close();
      return true;
    } catch (error: any) {
      message.value =
        error?.data?.detail || error?.message || t('couldNotSaveThisSource');
      messageLevel.value = 'error';
      return false;
    } finally {
      busy.value = false;
    }
  }

  async function confirmDiscard() {
    return (
      !busy.value &&
      (!dirty.value ||
        (await ask({
          title: t('discardSourceChanges'),
          description: t('changesSinceTheLastSaveWillBe'),
          action: t('discardChanges'),
        })))
    );
  }

  async function requestClose() {
    if (await confirmDiscard()) events.close();
  }

  const httpSteps = computed(() => [
    { id: 1, label: t('request'), hint: t('whereToCall') },
    { id: 2, label: t('response2'), hint: t('mapFieldsAndShapeTheData') },
    { id: 3, label: t('review'), hint: t('confirmWhatItPublishes') },
  ]);

  function portPreview(value: any): string {
    if (value === null || value === undefined) return 'null';
    if (Array.isArray(value)) {
      // Summarise object arrays: dumping whole records here is unreadable.
      if (value.some((item) => item !== null && typeof item === 'object')) {
        return `[${t('itemCount', value.length)}]`;
      }
      return `[${value
        .slice(0, 4)
        .map((item) => JSON.stringify(item))
        .join(', ')}${value.length > 4 ? ', …' : ''}]`;
    }
    if (typeof value === 'object') {
      const keys = Object.keys(value);
      return `{${t('fieldCount', keys.length)}: ${keys.slice(0, 4).join(', ')}${keys.length > 4 ? ', …' : ''}}`;
    }
    const text = String(value);
    return text.length > 90 ? `${text.slice(0, 90)}…` : text;
  }

  /**
   * Type badge for a published port. The plugin's declared output type wins,
   * because a null reading still has a real type ("number", not "json").
   */
  function portType(name: string, value: any): string {
    const declared = declaredOutputs.value.find(
      (port: any) => port.name === name,
    )?.type;
    if (declared) return declared === 'integer' ? 'number' : declared;
    if (value === null || value === undefined) return '—';
    if (Array.isArray(value)) return 'array';
    if (typeof value === 'number') return 'number';
    if (typeof value === 'boolean') return 'bool';
    if (typeof value === 'string') return 'text';
    return 'json';
  }

  return {
    requestClose,
    hasScriptEditor,
    isHttp,
    httpSteps,
    step,
    canAdvance,
    advanceHint,
    message,
    messageLevel,
    previewError,
    options,
    fieldByName,
    actionBinding,
    actionText,
    textInput,
    workflowOnly,
    setHttpCredential,
    savedRequestValue,
    bodyFormat,
    workflowBodyFormat,
    bodyText,
    setBody,
    name,
    duplicateName,
    canTest,
    previewLoading,
    testRequest,
    preview,
    dirty,
    canSave,
    busy,
    testWorkflowRequest,
    fields,
    mappedPaths,
    addFieldFromTree,
    livePorts,
    fieldErrors,
    transformPorts,
    transformPending,
    invalidTransformNames,
    publishedPorts,
    portPreview,
    publishedCount,
    reviewRequestValue,
    pinCount,
    pins,
    fixedPins,
    validPanel,
    hasSetupFields,
    schema,
    isAi,
    actionPrompt,
    runtimeStatus,
    otherActionFields,
    testSource,
    genericPreview,
    genericPorts,
    portType,
    declaredOutputs,
    previousStep,
    isLastStep,
    nextStep,
    nextLabel,
    configurationForm,
    save,
  };
}
