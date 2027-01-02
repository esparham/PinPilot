import { formTrigger } from '~/utils/forms';
import {
  bindingFor,
  bindingKey,
  bindingValue,
  isManualTrigger,
  loopOutputPathAvailable,
  pathLabel,
  usesSharedValue,
  type Binding,
  type FieldChoice,
  type OutputPath,
  type StepRun,
  type WorkflowDraft,
  type WorkflowRun,
  type WorkflowStep,
} from '~/utils/workflow';
import { publishedSourcePorts } from '~/utils/pinpilot/devices';
import type { Device, PortDefinition } from '~/types/pinpilot';

type Capability = {
  payload?: PortDefinition[];
  result?: PortDefinition[];
  sample_from_outputs?: boolean;
  dynamic_result?: boolean;
  publish_result?: boolean;
};

import type { Ref } from 'vue';

interface Options {
  draft: Ref<WorkflowDraft | null>;
  selected: Ref<WorkflowStep | undefined>;
  stepMap: Ref<Map<string, WorkflowStep>>;
  outputs: Ref<WorkflowDraft['pins']>;
  iterationPath: Ref<(string | null)[]>;
  sampleText: Ref<string>;
  store: { devices: Device[] };
  scriptedStep: Ref<boolean>;
  predecessors: Ref<WorkflowStep[]>;
  runResult: Ref<StepRun | undefined>;
  results: Ref<Record<string, StepRun>>;
  stepOutput: Ref<StepRun['output']>;
  showingLiveRun: Ref<boolean>;
  liveRun: Ref<WorkflowRun | undefined>;
  inspectionPreviewId: Ref<string>;
  javascriptCondition: Ref<boolean>;
  groupedCondition: Ref<boolean>;
  caseCondition: Ref<boolean>;
  sharedValueCondition: Ref<boolean>;
  capability: (step: WorkflowStep | undefined) => Capability | undefined;
  latestTriggerReading: () => Record<string, unknown>;
  outputOrigin: (step: WorkflowStep) => WorkflowStep;
  ancestors: (
    step: WorkflowStep | undefined,
    bindings?: boolean,
  ) => WorkflowStep[];
  label: (step: WorkflowStep) => string;
  inspectsOutput: (step: WorkflowStep | undefined) => boolean;
}

export function useWorkflowOutputs({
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
}: Options) {
  const { t } = useI18n();

  function sampleOutput(step: WorkflowStep) {
    const origin = outputOrigin(step);
    if (origin.kind === 'foreach' && iterationPath.value.includes(origin.id))
      return iterationSample(origin);
    const pinned = draft.value?.pins[step.id];
    if (pinned !== undefined) return pinned;
    const sample = outputs.value[step.id];
    if (
      step.kind === 'trigger' &&
      !Object.keys(sample?.payload ?? {}).length &&
      !sampleText.value.trim() &&
      capability(step)?.sample_from_outputs === true
    ) {
      const payload = latestTriggerReading();
      if (Object.keys(payload).length) return { payload };
    }
    return sample;
  }
  function iterationSample(loop: WorkflowStep) {
    const binding = loop.inputs.items;
    const source = bindingValue(binding)
      ? ancestors(loop, true).find((step) => step.id === binding.$ref.step)
      : undefined;
    const items = source
      ? outputAt(pickerOutput(source), binding.$ref.path)
      : binding;
    if (!Array.isArray(items) || !items.length) return;
    const entry = showingLiveRun.value
      ? liveRun.value?.steps[loop.id]
      : results.value[loop.id];
    const lastIndex = entry?.output?.result?.iterations?.at(-1)?.index;
    const index =
      Number.isInteger(lastIndex) && lastIndex >= 0 && lastIndex < items.length
        ? lastIndex
        : 0;
    return { result: { item: items[index], index } };
  }
  const conditionMissingSources = computed(() => {
    if (!scriptedStep.value) return [];
    const pending = [selected.value?.inputs.data];
    const sources = new Set<string>();
    for (const value of pending) {
      if (bindingValue(value)) sources.add(value.$ref.step);
      else if (value && typeof value === 'object') {
        for (const entry of Object.values(value)) pending.push(entry);
      }
    }
    return predecessors.value.filter(
      (step) =>
        step.kind !== 'trigger' &&
        sources.has(step.id) &&
        sampleOutput(step) === undefined,
    );
  });
  const failedConditionPrerequisite = computed(() =>
    runResult.value?.status === 'skipped'
      ? ancestors(selected.value).find(
          (step) => results.value[step.id]?.status === 'failed',
        )
      : undefined,
  );
  function skeleton(fields: any[]) {
    return Object.fromEntries(fields.map((field) => [field.name, null]));
  }
  function declaredOutput(step: WorkflowStep): Record<string, any> {
    step = outputOrigin(step);
    const spec = capability(step);
    if (step.kind === 'trigger') {
      const device = store.devices.find((item) => item.id === step.device_id);
      return {
        payload: skeleton(spec?.payload ?? device?.configured_outputs ?? []),
      };
    }
    if (step.kind === 'wait_event' || step.kind === 'wait_form')
      return { payload: skeleton(spec?.payload ?? []), result: { received: null } };
    if (step.kind === 'call') return { result: skeleton(spec?.result || []) };
    if (step.kind === 'action') {
      const device = store.devices.find((item) => item.id === step.device_id);
      if (spec?.dynamic_result && spec.publish_result && device) {
        return {
          result: Object.fromEntries(
            publishedSourcePorts(device).map(([name]) => [name, null]),
          ),
          state: { available: null },
        };
      }
      return {
        result: skeleton(spec?.result || []),
        state: {
          ports: skeleton(device?.configured_outputs ?? []),
          value: null,
        },
      };
    }
    if (usesSharedValue(step))
      return {
        result: {
          value: null,
          branch: null,
          case: null,
          ...(step.kind === 'if' ? { matched: null } : {}),
        },
      };
    if (step.kind === 'if')
      return {
        result:
          step.condition_mode === 'cases'
            ? { matched: null, branch: null, case: null }
            : { matched: null },
      };
    if (step.kind === 'transform') return { result: { value: null } };
    if (step.kind === 'merge') return { result: { branches: {} } };
    if (step.kind === 'foreach')
      return {
        result: iterationPath.value.includes(step.id)
          ? { item: null, index: null }
          : { count: null, iterations: null },
      };
    if (step.kind === 'show') return { result: null };
    return {
      result: skeleton(Object.keys(step.inputs).map((name) => ({ name }))),
    };
  }
  const availableInputSteps = computed(() =>
    selected.value?.kind === 'merge'
      ? []
      : [...predecessors.value]
          .reverse()
          .filter((step) => step.kind !== 'gap' && !isManualTrigger(step)),
  );
  const inputSources = computed(() =>
    availableInputSteps.value.map((step) => ({
      step,
      output: pickerOutput(step),
    })),
  );
  function inputSourceLabel(step: WorkflowStep) {
    const sourceName = store.devices.find(
      (device) => device.id === step.device_id,
    )?.name;
    const stepLabel = label(step);
    return sourceName && sourceName !== stepLabel
      ? `${sourceName} · ${stepLabel}`
      : stepLabel;
  }
  function outputLabel(step: WorkflowStep, path: OutputPath) {
    const origin = outputOrigin(step);
    const field = (origin.kind === 'wait_form' || origin.capability === formTrigger) && path[0] === 'payload'
      ? capability(origin)?.payload?.find((port) => port.name === path[1])
      : undefined;
    const name = field?.label
      ? [field.label, pathLabel(path.slice(2))].filter(Boolean).join(' · ')
      : pathLabel(path) || t('wholeOutput');
    return `${inputSourceLabel(step)} · ${name}`;
  }
  function bindingLabel(binding: Binding) {
    const source = availableInputSteps.value.find(
      (step) => step.id === binding.$ref.step,
    );
    if (!source) return;
    const origin = outputOrigin(source);
    if (
      origin.kind === 'foreach' &&
      !loopOutputPathAvailable(
        binding.$ref.path,
        iterationPath.value.includes(origin.id),
      )
    )
      return;
    return outputLabel(source, binding.$ref.path);
  }
  const bindingChoices = computed<FieldChoice[]>(() =>
    inputSources.value.flatMap(({ step, output: sample }) => {
      const output = ['wait_event', 'wait_form'].includes(outputOrigin(step).kind) && sample?.payload === null
        ? { ...sample, payload: declaredOutput(step).payload }
        : sample ?? declaredOutput(step);
      const choices: FieldChoice[] = [];
      const addChoice = (path: OutputPath) => {
        const binding = bindingFor(step.id, path);
        const label = bindingLabel(binding);
        if (label === undefined) return;
        choices.push({ binding, value: bindingKey(binding), label });
      };
      const queue: { value: unknown; path: OutputPath }[] = [
        { value: output, path: [] },
      ];
      // List fields near the root first so a large response body cannot hide sibling outputs.
      for (const { value, path } of queue) {
        addChoice(path);
        const remaining = 350 - queue.length;
        if (
          !remaining ||
          path.length >= 16 ||
          !value ||
          typeof value !== 'object'
        )
          continue;
        const entries = Array.isArray(value)
          ? value
              .slice(0, Math.min(remaining, 100))
              .map((item, index) => [index, item] as const)
          : Object.entries(value).slice(0, remaining);
        for (const [key, item] of entries)
          queue.push({ value: item, path: [...path, key] });
      }
      // Keep the selected field visible in the selector even past its list limit.
      for (const bound of Object.values(selected.value?.inputs ?? {}).filter(
        bindingValue,
      )) {
        if (
          bound.$ref.step === step.id &&
          !choices.some((item) => item.value === bindingKey(bound)) &&
          outputAt(output, bound.$ref.path) !== undefined
        )
          addChoice(bound.$ref.path);
      }
      return choices;
    }),
  );
  const inspecting = computed(() => inspectsOutput(selected.value));
  const inspectionResult = computed(() =>
    inspectionValue(selected.value, stepOutput.value),
  );

  function pickerOutput(step: WorkflowStep) {
    const origin = outputOrigin(step);
    if (origin.kind === 'foreach' && iterationPath.value.includes(origin.id))
      return sampleOutput(step) ?? declaredOutput(step);
    if (inspecting.value && showingLiveRun.value)
      return liveRun.value?.steps[step.id]?.output;
    return sampleOutput(step);
  }

  function inspectionValue(
    step: WorkflowStep | undefined,
    recordedOutput: StepRun['output'],
  ) {
    if (!step || !inspectsOutput(step)) return;
    const binding = step.inputs.value;
    if (bindingValue(binding)) {
      const source = stepMap.value.get(binding.$ref.step);
      const sourceOutput = source ? pickerOutput(source) : undefined;
      if (sourceOutput !== undefined)
        return outputAt(sourceOutput, binding.$ref.path);
    }
    if (inspectionPreviewId.value !== step.id) {
      return step.kind === 'show'
        ? recordedOutput?.result
        : recordedOutput?.result?.value;
    }
  }
  const shownBinding = computed(() => {
    const input = selected.value?.inputs.value;
    return bindingValue(input) ? input : undefined;
  });
  const choosingComparisonValue = computed(
    () =>
      selected.value?.kind === 'if' &&
      !javascriptCondition.value &&
      !groupedCondition.value &&
      !caseCondition.value &&
      !sharedValueCondition.value &&
      !!availableInputSteps.value.length,
  );
  const comparisonBinding = computed(() => {
    const input = selected.value?.inputs.left;
    return bindingValue(input) ? input : undefined;
  });
  const conditionData = computed(() => selected.value?.inputs.data);
  const conditionBinding = computed(() =>
    bindingValue(conditionData.value) ? conditionData.value : undefined,
  );
  const logicInput = computed(() =>
    sharedValueCondition.value
      ? 'value'
      : selected.value?.kind === 'foreach'
        ? 'items'
        : undefined,
  );
  const logicBinding = computed(() => {
    const input = logicInput.value
      ? selected.value?.inputs[logicInput.value]
      : undefined;
    return bindingValue(input) ? input : undefined;
  });
  const buildingConditionData = computed(() => {
    const value = conditionData.value;
    return (
      !!value &&
      typeof value === 'object' &&
      !Array.isArray(value) &&
      !conditionBinding.value
    );
  });
  const visibleBinding = computed(() => {
    if (inspecting.value) return shownBinding.value;
    if (scriptedStep.value) return conditionBinding.value;
    if (choosingComparisonValue.value) return comparisonBinding.value;
    return logicBinding.value;
  });
  const shownSource = computed(() =>
    predecessors.value.find(
      (step) =>
        step.id === shownBinding.value?.$ref.step && step.kind !== 'gap',
    ),
  );
  const conditionSource = computed(() =>
    predecessors.value.find(
      (step) =>
        step.id === conditionBinding.value?.$ref.step && step.kind !== 'gap',
    ),
  );

  const triggerInput = computed(() =>
    availableInputSteps.value.find((step) => step.kind === 'trigger'),
  );
  const canEditTriggerSample = computed(
    () => !!triggerInput.value && !draft.value?.pins[triggerInput.value.id],
  );

  function boundSample(
    binding: Binding | undefined,
    source: WorkflowStep | undefined,
  ) {
    if (!binding || !source) return;
    return outputAt(sampleOutput(source), binding.$ref.path);
  }
  function outputAt(value: any, path: OutputPath) {
    for (const part of path) {
      if (!value || typeof value !== 'object' || !Object.hasOwn(value, part))
        return;
      value = value[part];
    }
    return value;
  }
  function pluginInputSample(binding: Binding) {
    return boundSample(
      binding,
      predecessors.value.find((step) => step.id === binding.$ref.step),
    );
  }
  const shownSample = computed(() =>
    shownSource.value && shownBinding.value
      ? outputAt(pickerOutput(shownSource.value), shownBinding.value.$ref.path)
      : undefined,
  );
  const conditionValueType = computed(() => {
    const value = boundSample(conditionBinding.value, conditionSource.value);
    if (Array.isArray(value)) return t('arrayItemCount', value.length);
    if (value === null) return 'null';
    if (value !== undefined) return typeof value;
  });
  const showNeedsEarlierRun = computed(
    () =>
      inspecting.value &&
      !!shownSource.value &&
      !pickerOutput(shownSource.value),
  );

  return {
    sampleOutput,
    conditionMissingSources,
    failedConditionPrerequisite,
    skeleton,
    declaredOutput,
    inputSourceLabel,
    outputLabel,
    availableInputSteps,
    inputSources,
    bindingLabel,
    bindingChoices,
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
  };
}
