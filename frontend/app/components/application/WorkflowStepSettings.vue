<script setup lang="ts">
import type { Route, WorkflowStep } from '~/utils/workflow';

type Option = { value: string; label: string };
defineProps<{
  step: WorkflowStep;
  label: string;
  branches: Option[];
  actions: Option[];
}>();
const emit = defineEmits<{
  rename: [string];
  branch: [Route];
  action: [string];
}>();
</script>

<template>
  <details
    class="rounded-lg border border-slate-700/60 px-3 py-2"
    :open="
      (step.kind === 'action' &&
        !actions.some((option) => option.value === step.capability)) ||
      undefined
    "
  >
    <summary class="cursor-pointer text-sm font-medium text-slate-200">
      {{ $t('stepSettings') }}
    </summary>
    <div class="mt-3 space-y-3">
      <AppText variant="plain" as="label" class="field-label">
        {{ $t('stepName') }}
        <AppInput
          variant="plain"
          :value="step.name"
          maxlength="100"
          :placeholder="label"
          class="field-control"
          @input="emit('rename', ($event.target as HTMLInputElement).value)"
        />
      </AppText>
      <div v-if="branches.length" class="field-label">
        {{ $t('branch') }}
        <AppSelect
          :label="$t('branch')"
          :model-value="step.route"
          :options="branches"
          @update:model-value="emit('branch', $event as Route)"
        />
      </div>
      <div
        v-if="
          step.kind === 'action' &&
          actions.length &&
          !['__mqtt_publish', '__webhook_send'].includes(step.capability || '')
        "
        class="field-label"
      >
        {{ $t('action') }}
        <AppSelect
          :label="$t('action')"
          :placeholder="$t('chooseAnAction')"
          :model-value="step.capability || ''"
          :options="actions"
          @update:model-value="emit('action', $event)"
        />
      </div>
    </div>
  </details>
</template>
