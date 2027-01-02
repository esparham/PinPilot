import {
  bindingFor,
  isManualTrigger,
  bindingValue,
  loopOutputPathAvailable,
  useWorkflowLabels,
  type WorkflowDraft,
  type WorkflowStep,
  type StepRun,
  type Route,
} from '~/utils/workflow';

import type { Ref } from 'vue';

interface Options {
  draft: Ref<WorkflowDraft | null>;
  selected: Ref<WorkflowStep | undefined>;
  selectedId: Ref<string>;
  stepMap: Ref<Map<string, WorkflowStep>>;
  runResult: Ref<StepRun | undefined>;
  addAt: Ref<{ parent: string; before?: string; gap?: string } | null>;
  label: (step: WorkflowStep) => string;
  invalidate: (id: string) => void;
}

export function useWorkflowGraph({
  draft,
  selected,
  selectedId,
  stepMap,
  runResult,
  addAt,
  label,
  invalidate,
}: Options) {
  const { t } = useI18n();
  const { branchLabel, branchOptions } = useWorkflowLabels();

  function primaryAncestors(step: WorkflowStep | undefined) {
    const lineage: WorkflowStep[] = [];
    let parent = step?.after;
    while (parent && !lineage.some((item) => item.id === parent)) {
      const node = stepMap.value.get(parent);
      if (!node) break;
      lineage.unshift(node);
      parent = node.after;
    }
    return lineage;
  }
  function ancestors(step: WorkflowStep | undefined, bindings = false) {
    const visited = new Map<string, Set<string>>();
    function collect(node: WorkflowStep | undefined): Set<string> {
      if (!node) return new Set();
      const cached = visited.get(node.id);
      if (cached) return cached;
      const result = new Set<string>();
      visited.set(node.id, result);
      const paths = [node.after, ...(node.merge_from ?? [])].flatMap((id) => {
        const parent = id ? stepMap.value.get(id) : undefined;
        return parent ? [new Set([...collect(parent), parent.id])] : [];
      });
      for (const id of paths.flatMap((path) => [...path])) {
        if (!bindings || paths.every((path) => path.has(id))) result.add(id);
      }
      return result;
    }
    return [...collect(step)].flatMap((id) => stepMap.value.get(id) ?? []);
  }
  function loopScope(step: WorkflowStep | undefined) {
    return [...primaryAncestors(step), step].flatMap((node) =>
      node?.route === 'each' ? [node.after] : [],
    );
  }
  function outputOrigin(step: WorkflowStep) {
    return step.kind === 'wait'
      ? (primaryAncestors(step).findLast((parent) => parent.kind !== 'wait') ??
          step)
      : step;
  }
  function defaultOutputBinding(step: WorkflowStep) {
    const origin = outputOrigin(step);
    if (!isManualTrigger(origin))
      return bindingFor(step.id, [
        ['trigger', 'wait_event', 'wait_form'].includes(origin.kind) ? 'payload' : 'result',
      ]);
  }
  const predecessors = computed(() => ancestors(selected.value, true));
  const previousInputStep = computed(() => {
    const parent = stepMap.value.get(selected.value?.after || '');
    if (selected.value?.kind === 'merge') return;
    return parent && parent.kind !== 'gap' && !isManualTrigger(parent)
      ? parent
      : undefined;
  });
  const hasGaps = computed(() =>
    draft.value?.steps.some((step) => step.kind === 'gap'),
  );
  const hasGapOnPath = computed(() =>
    ancestors(selected.value).some((step) => step.kind === 'gap'),
  );
  function mergeSourceOptions(step: WorkflowStep) {
    const scope = JSON.stringify(loopScope(step));
    return (draft.value?.steps ?? []).filter(
      (source) =>
        source.id !== step.id &&
        source.id !== step.after &&
        source.kind !== 'gap' &&
        source.kind !== 'trigger' &&
        (!branchOptions(source).length || source.kind === 'foreach') &&
        JSON.stringify(loopScope(source)) === scope &&
        !ancestors(source).some((parent) => parent.id === step.id),
    );
  }
  const invalidMerges = computed(
    () =>
      new Set(
        (draft.value?.steps ?? [])
          .filter((step) => {
            if (step.kind !== 'merge') return false;
            const options = mergeSourceOptions(step);
            return (
              !step.merge_from?.length ||
              step.merge_from.some(
                (id) => !options.some((source) => source.id === id),
              )
            );
          })
          .map((step) => step.id),
      ),
  );
  const mergeChoices = computed(() => {
    const step = selected.value;
    if (step?.kind !== 'merge') return [];
    const options = new Set(
      mergeSourceOptions(step).map((source) => source.id),
    );
    const connected = new Set(step.merge_from ?? []);
    return (draft.value?.steps ?? [])
      .filter((source) => options.has(source.id) || connected.has(source.id))
      .map((source) => {
        const branch = [...primaryAncestors(source), source]
          .flatMap((node) => {
            const name = branchLabel(
              stepMap.value.get(node.after || ''),
              node.route,
            );
            return name ? [name] : [];
          })
          .at(-1);
        return {
          id: source.id,
          label: branch ? `${branch} · ${label(source)}` : label(source),
          available: options.has(source.id),
          connected: connected.has(source.id),
        };
      });
  });
  const mergePrimary = computed(() =>
    stepMap.value.get(selected.value?.after || ''),
  );
  function toggleMergeSource(id: string, checked: boolean) {
    const step = selected.value;
    if (step?.kind !== 'merge') return;
    const sources = step.merge_from ?? [];
    step.merge_from = checked
      ? [...sources, id]
      : sources.filter((source) => source !== id);
    invalidate(step.id);
  }
  function containsInvalidBinding(
    value: unknown,
    allowed: Set<string>,
    step: WorkflowStep,
  ): boolean {
    if (bindingValue(value)) {
      if (!allowed.has(value.$ref.step)) return true;
      const source = outputOrigin(stepMap.value.get(value.$ref.step)!);
      return (
        source.kind === 'foreach' &&
        !loopOutputPathAvailable(
          value.$ref.path,
          loopScope(step).includes(source.id),
        )
      );
    }
    return (
      !!value &&
      typeof value === 'object' &&
      Object.values(value).some((entry) =>
        containsInvalidBinding(entry, allowed, step),
      )
    );
  }
  function activeStepInputs(step: WorkflowStep) {
    if (step.kind !== 'if') return Object.entries(step.inputs);
    const grouped = (step.rules ?? []).flatMap((rule) => [
      `${rule.id}_left`,
      `${rule.id}_right`,
    ]);
    const cases = (step.cases ?? []).flatMap((item) => [
      `${item.id}_left`,
      `${item.id}_right`,
    ]);
    const shared = step.cases?.length
      ? ['value', ...step.cases.map((item) => item.id)]
      : [];
    const inactive =
      step.condition_mode === 'match'
        ? [...grouped, ...cases, 'left', 'right', 'data']
        : step.condition_mode === 'cases'
          ? [...grouped, ...shared, 'left', 'right', 'data']
          : step.condition_mode === 'all' || step.condition_mode === 'any'
            ? [...cases, ...shared, 'left', 'right', 'data']
            : [
                ...cases,
                ...shared,
                ...grouped,
                ...(step.condition_mode === 'javascript'
                  ? ['left', 'right']
                  : ['data']),
              ];
    return Object.entries(step.inputs).filter(
      ([key]) => !inactive.includes(key),
    );
  }
  const invalidBindings = computed(() => {
    const invalid = new Map<string, string[]>();
    for (const step of draft.value?.steps ?? []) {
      if (step.kind === 'trigger' || step.kind === 'gap') continue;
      const allowed = new Set(
        ancestors(step, true)
          .filter((parent) => parent.kind !== 'gap')
          .map((parent) => parent.id),
      );
      const fields = activeStepInputs(step)
        .filter(([, value]) => containsInvalidBinding(value, allowed, step))
        .map(([key]) => key);
      if (fields.length) invalid.set(step.id, fields);
    }
    return invalid;
  });
  const invalidFields = computed(
    () => invalidBindings.value.get(selectedId.value) ?? [],
  );
  const stepInputErrors = computed(() => ({
    ...runResult.value?.input_errors,
    ...Object.fromEntries(
      invalidFields.value.map((key) => [
        key,
        t('chooseAFieldFromPreviousStep'),
      ]),
    ),
  }));
  const draftTestBlocked = computed(
    () =>
      hasGaps.value ||
      invalidBindings.value.size > 0 ||
      invalidMerges.value.size > 0,
  );
  const nextSteps = computed(() =>
    (draft.value?.steps ?? []).filter(
      (step) => step.after === selectedId.value,
    ),
  );
  const nextStepOptions = computed(() =>
    nextSteps.value.map((step) => {
      const branch = branchLabel(selected.value, step.route);
      return {
        value: step.id,
        label: branch ? `${branch} · ${label(step)}` : label(step),
      };
    }),
  );
  const iterationPath = computed(() => loopScope(selected.value));
  const addBranches = computed(() =>
    branchOptions(stepMap.value.get(addAt.value?.parent || '')),
  );
  const parentBranches = computed(() =>
    branchOptions(stepMap.value.get(selected.value?.after || '')),
  );

  return {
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
    draftTestBlocked,
    nextSteps,
    nextStepOptions,
    iterationPath,
    addBranches,
    parentBranches,
  };
}
