<script setup lang="ts">
import type { StepRun, WorkflowRun } from '~/utils/workflow';

defineOptions({ name: 'WorkflowStepRunDetails' });
const props = defineProps<{
  item: StepRun;
  name: string;
  status: string;
  canReplay: boolean;
  busy: boolean;
}>();
const emit = defineEmits<{ replay: [] }>();
const { t } = useI18n();
const child = ref<WorkflowRun>();
const childError = ref('');
watch(
  () => props.item.subworkflow_run?.id,
  () => {
    child.value = undefined;
    childError.value = '';
  },
);
async function showChild() {
  const reference = props.item.subworkflow_run;
  if (!reference) return;
  childError.value = '';
  try {
    const runs = await $fetch<WorkflowRun[]>(
      `/api/workflows/${reference.workflow_id}/runs`,
    );
    child.value = runs.find((run) => run.id === reference.id);
    if (!child.value) childError.value = t('subworkflowRunUnavailable');
  } catch (error: any) {
    childError.value = error?.data?.detail || t('operationFailed');
  }
}
</script>

<template>
  <details class="workflow-detail">
    <summary>
      {{ name }} · {{ status }}
      <span v-if="item.duration_ms !== undefined">
        · {{ item.duration_ms }} ms
      </span>
    </summary>
    <AppText
      variant="plain"
      v-if="item.error"
      class="mt-2 text-xs text-rose-300"
    >
      {{ item.error }}
    </AppText>
    <AppText
      variant="plain"
      v-if="item.subworkflow_run"
      class="mt-2 text-xs text-slate-400"
    >
      {{ $t('subworkflowRevision', [item.subworkflow_run.revision]) }} ·
      {{ item.subworkflow_run.id }}
    </AppText>
    <AppButton
      v-if="item.subworkflow_run"
      variant="plain"
      class="workflow-secondary mt-2"
      @click="showChild"
    >
      {{ $t('viewSubworkflowRun') }}
    </AppButton>
    <AppText
      v-if="childError"
      variant="plain"
      class="mt-2 text-xs text-rose-300"
    >
      {{ childError }}
    </AppText>
    <div v-if="child" class="mt-2 space-y-2 pl-3">
      <WorkflowRunResults :steps="child.steps" />
      <WorkflowStepRunDetails
        v-for="(entry, id) in child.steps"
        :key="id"
        :item="entry"
        :name="entry.name || id"
        :status="t('runStatus.' + entry.status)"
        :can-replay="false"
        :busy="busy"
      />
    </div>
    <pre
      v-if="item.script_output"
      class="mt-2 max-h-48 overflow-auto whitespace-pre-wrap text-xs"
      :aria-label="$t('scriptOutput')"
      >{{ item.script_output }}</pre>
    <pre
      v-if="item.inputs || item.output"
      class="mt-2 max-h-64 overflow-auto whitespace-pre-wrap break-all text-xs"
      >{{
        JSON.stringify({ inputs: item.inputs, output: item.output }, null, 2)
      }}</pre>
    <AppButton
      variant="plain"
      v-if="item.status === 'failed' && canReplay"
      type="button"
      class="workflow-secondary mt-2"
      :disabled="!!busy"
      @click="emit('replay')"
    >
      {{ $t('replayInDraft') }}
    </AppButton>
  </details>
</template>
