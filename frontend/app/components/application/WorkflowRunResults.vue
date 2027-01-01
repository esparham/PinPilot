<script setup lang="ts">
import type { StepRun } from '~/utils/workflow';

const props = defineProps<{ steps: Record<string, StepRun> }>();
const { t } = useI18n();
const selectedId = ref('');

const results = computed(() => {
  const values: { value: string; label: string; output: unknown }[] = [];

  function collect(steps: Record<string, StepRun>, path: (string | number)[] = [], context: string[] = []) {
    for (const [id, step] of Object.entries(steps)) {
      if (step.kind === 'show' && (step.status === 'succeeded' || step.status === 'pinned')) {
        values.push({
          value: JSON.stringify([...path, id]),
          label: [...context, step.name || t('showResult')].join(' · '),
          output: step.output?.result,
        });
      }
      if (step.kind !== 'foreach') continue;
      for (const iteration of step.output?.result?.iterations ?? []) {
        collect(iteration.steps, [...path, id, iteration.index], [
          ...context,
          step.name || t('forEach'),
          t('workflowResultIteration', [iteration.index + 1]),
        ]);
      }
    }
  }

  collect(props.steps);
  return values;
});
const selected = computed(() =>
  results.value.find((item) => item.value === selectedId.value) ?? results.value[0],
);
</script>

<template>
  <section
    v-if="selected"
    :aria-label="$t('workflowResults')"
    class="space-y-3 rounded-lg border border-white/10 bg-inset/20 p-3"
  >
    <h3 class="text-sm font-semibold">{{ $t('workflowResults') }}</h3>
    <AppSelect
      v-if="results.length > 1"
      :label="$t('workflowResultToView')"
      :model-value="selected.value"
      :options="results"
      @update:model-value="selectedId = $event"
    />
    <p v-else class="break-words text-xs text-slate-300">{{ selected.label }}</p>
    <ResultValue v-if="selected.output !== undefined" :value="selected.output" />
    <p v-else class="text-xs text-slate-400">{{ $t('workflowResultUnavailable') }}</p>
  </section>
</template>
