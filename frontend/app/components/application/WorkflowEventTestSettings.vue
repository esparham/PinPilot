<script setup lang="ts">
import type { WorkflowStep } from '~/utils/workflow';

defineProps<{ step: WorkflowStep }>();
const { eventTestRoutes, eventSampleText, busy } = useWorkflowEditorContext();
</script>

<template>
  <fieldset class="space-y-2" :disabled="!!busy">
    <div class="field-label">
      {{ $t('workflowEventTestOutcome') }}
      <AppSelect
        :label="$t('workflowEventTestOutcome')"
        :model-value="eventTestRoutes[step.id] || 'timeout'"
        :options="[
          { value: 'timeout', label: $t('workflowSimulateTimeout') },
          { value: 'received', label: $t('workflowSupplyEventSample') },
        ]"
        :disabled="!!busy"
        @update:model-value="eventTestRoutes[step.id] = $event"
      />
    </div>
    <label v-if="eventTestRoutes[step.id] === 'received'" class="field-label">
      {{ $t('eventPayload') }}
      <AppTextarea
        variant="plain"
        :model-value="eventSampleText[step.id] ?? '{}'"
        rows="4"
        class="field-control font-mono text-xs"
        spellcheck="false"
        @update:model-value="eventSampleText[step.id] = $event ?? ''"
      />
    </label>
  </fieldset>
</template>
