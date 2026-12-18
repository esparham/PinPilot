<script setup lang="ts">
import '~/assets/css/workflow-editor.css'

const {
  workflowDialogOpen, busy, message, error, announce, draft,
  current, stage, triggerSourceToCreate, newSourceName, triggerSourceCopy, triggerSourceSaved,
  closeTriggerSourceBuilder, sourceBuilder
} = useWorkflowEditor()
</script>

<template>
  <section class="mx-auto max-w-[1500px] space-y-4">
    <Teleport to="body">
      <div v-if="!workflowDialogOpen && (busy || message)" class="fixed bottom-3 right-3 z-40 flex w-max max-w-[calc(100%-1.5rem)] items-start gap-4 rounded-xl border bg-dialog px-4 py-3 text-sm shadow-xl sm:max-w-sm"
        :class="error ? 'border-rose-400/35 text-rose-200' : 'border-emerald-400/25 text-slate-100'">
        <AppText variant="plain" :role="error ? 'alert' : 'status'" class="min-w-0 break-words">{{ busy ? `${busy}…` : message }}</AppText>
        <AppButton variant="plain" v-if="!busy" type="button" :aria-label="$t('dismissNotification')" class="shrink-0 leading-5 text-slate-400 hover:text-white" @click="announce('')">×</AppButton>
      </div>
    </Teleport>

    <WorkflowList v-if="!draft || !current" />

    <template v-else>
      <WorkflowEditorHeader />

      <WorkflowRunHistory />

      <WorkflowWorkspace />

      <WorkflowStepPicker />
      <SourceBuilder v-if="stage === 'trigger' && triggerSourceToCreate" ref="sourceBuilder" workflow-source
        :kind="triggerSourceToCreate.kind" :kind-name="triggerSourceToCreate.name" :kind-description="triggerSourceToCreate.description"
        :initial-name="newSourceName(triggerSourceCopy || triggerSourceToCreate)" :definition="triggerSourceToCreate" :copy-from="triggerSourceCopy"
        @saved="triggerSourceSaved" @close="closeTriggerSourceBuilder" />
    </template>

    <WorkflowWebhookDialog />

    <WorkflowStepDialog />
  </section>
</template>
