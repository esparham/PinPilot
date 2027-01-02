<script setup lang="ts">
import type { WorkflowStep } from '~/utils/workflow';

defineProps<{ step: WorkflowStep }>();
const { eventTestRoutes, eventSampleText, busy, waitFormSample } = useWorkflowEditorContext();
</script>

<template>
  <fieldset class="space-y-2" :disabled="!!busy">
    <div v-if="step.inputs.seconds !== null" class="field-label">
      {{ $t('workflowEventTestOutcome') }}
      <AppSelect
        :label="$t('workflowEventTestOutcome')"
        :model-value="eventTestRoutes[step.id] || 'timeout'"
        :options="[
          { value: 'timeout', label: $t('workflowSimulateTimeout') },
          { value: 'received', label: $t(step.kind === 'wait_form' ? 'forms.testSample' : 'workflowSupplyEventSample') },
        ]"
        :disabled="!!busy"
        @update:model-value="eventTestRoutes[step.id] = $event"
      />
    </div>
    <label v-if="step.inputs.seconds === null || eventTestRoutes[step.id] === 'received'" class="field-label">
      {{ $t(step.kind === 'wait_form' ? 'forms.answers' : 'eventPayload') }}
      <AppTextarea
        variant="plain"
        :model-value="eventSampleText[step.id] ?? (step.kind === 'wait_form' ? waitFormSample(step) : '{}')"
        rows="4"
        class="field-control font-mono text-xs"
        spellcheck="false"
        @update:model-value="eventSampleText[step.id] = $event ?? ''"
      />
    </label>
  </fieldset>
</template>
