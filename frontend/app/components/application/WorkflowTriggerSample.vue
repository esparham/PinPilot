<script setup lang="ts">
const {
  busy,
  message,
  error,
  stepProgress,
  selectedId,
  sampleReady,
  trigger,
  sampleOutput,
  webhookReceipt,
  canUseWebhookSample,
  useWebhookSample,
  showSampleEditor,
  sampleText,
  samplePlaceholder,
  invalidate,
  run,
  review,
  stage,
} = useWorkflowEditorContext();
</script>

<template>
  <div
    v-if="busy || message || stepProgress.get(selectedId) === 'running'"
    role="status"
    class="workflow-dialog-status break-words text-sm"
    :class="error ? 'text-rose-200' : 'text-slate-200'"
  >
    {{
      stepProgress.get(selectedId) === 'running'
        ? $t('runStatus.running')
        : busy
          ? `${busy}…`
          : message
    }}
  </div>
  <div class="workflow-picker-content space-y-4">
    <AppText variant="plain" class="text-sm text-slate-300">
      {{ $t('aSampleShowsWhichValuesYouCan') }}
    </AppText>
    <div v-if="sampleReady" class="space-y-3">
      <AppText variant="plain" class="text-sm text-emerald-200">
        {{ $t('sampleReady') }}
      </AppText>
      <details v-if="trigger" class="workflow-detail">
        <summary>{{ $t('viewSample') }}</summary>
        <WorkflowOutput
          class="mt-2"
          :key="trigger.id"
          :step="trigger.id"
          :value="sampleOutput(trigger)"
        />
      </details>
    </div>
    <div class="flex flex-wrap items-center gap-3">
      <WorkflowOutputPin
        v-if="trigger"
        :step-id="trigger.id"
        :output="sampleOutput(trigger)"
        sample
      />
      <AppButton
        variant="plain"
        v-if="webhookReceipt && canUseWebhookSample"
        type="button"
        class="device-action"
        :disabled="!!busy"
        @click="useWebhookSample(webhookReceipt.payload)"
      >
        {{ $t('useLatestWebhookRequest') }}
      </AppButton>
      <AppButton
        variant="plain"
        type="button"
        class="workflow-secondary"
        :disabled="!!busy"
        @click="showSampleEditor = !showSampleEditor"
      >
        {{
          showSampleEditor ? $t('hideJsonEditor') : $t('enterSampleJson')
        }}
      </AppButton>
    </div>
    <div v-if="showSampleEditor" class="space-y-2">
      <AppText variant="plain" as="label" class="field-label">
        {{ $t('eventPayload') }}
        <AppTextarea
          variant="plain"
          v-model="sampleText"
          :placeholder="samplePlaceholder"
          rows="5"
          class="field-control font-mono text-xs"
          spellcheck="false"
          :disabled="!!busy"
          @input="trigger && invalidate(trigger.id)"
        />
      </AppText>
      <AppButton
        variant="plain"
        type="button"
        class="device-action"
        :disabled="!!busy"
        @click="run('step')"
      >
        {{ $t('useSample') }}
      </AppButton>
    </div>
  </div>
  <div class="workflow-stage-footer workflow-picker-footer">
    <AppButton
      variant="plain"
      type="button"
      class="workflow-secondary"
      :disabled="!!busy"
      @click="stage = 'trigger'"
    >
      {{ $t('back') }}
    </AppButton>
    <AppButton
      variant="plain"
      type="button"
      class="workflow-primary"
      :disabled="!!busy"
      @click="review"
    >
      {{ sampleReady ? $t('done') : $t('continueWithoutSample') }}
    </AppButton>
  </div>
</template>
