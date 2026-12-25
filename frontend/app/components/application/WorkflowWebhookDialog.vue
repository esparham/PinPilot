<script setup lang="ts">
const {
  webhookDetailsOpen,
  current,
  webhookUrl,
  webhookConnection,
  busy,
  toggleWebhookToken,
} = useWorkflowEditorContext();
</script>

<template>
  <AppModalTransition>
    <AppModal
      v-if="webhookDetailsOpen && current"
      aria-labelledby="webhook-dialog-title"
      class="max-h-[calc(100dvh-1.5rem)] w-full max-w-xl overflow-auto rounded-2xl border border-slate-400/20 bg-dialog text-slate-200 shadow-2xl"
      @dismiss="webhookDetailsOpen = false"
    >
      <header
        class="flex items-center justify-between gap-3 border-b border-slate-700 px-5 py-3"
      >
        <AppText
          variant="plain"
          as="h2"
          id="webhook-dialog-title"
          tabindex="-1"
          data-modal-focus
          class="text-xl font-semibold"
        >
          {{ $t('webhookConnection') }}
        </AppText>
        <AppButton
          variant="plain"
          type="button"
          class="workflow-secondary px-2 text-xl leading-none"
          :aria-label="$t('close')"
          @click="webhookDetailsOpen = false"
        >
          ×
        </AppButton>
      </header>
      <div class="p-5">
        <WorkflowWebhookRequest
          :url="webhookUrl"
          :token="
            current.webhook_trigger ? webhookConnection?.token : undefined
          "
          :published="current.webhook_trigger"
          :enabled="current.enabled"
          :busy="!!busy"
          @toggle-token="toggleWebhookToken(current.id)"
        />
      </div>
    </AppModal>
  </AppModalTransition>
</template>
