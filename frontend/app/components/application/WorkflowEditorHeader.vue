<script setup lang="ts">
import WorkflowEventTestSettings from './WorkflowEventTestSettings.vue';

const {
  draft,
  current,
  workflowLocation,
  workflowStatus,
  formatNextRun,
  busy,
  runManual,
  activeRun,
  waitingMessage,
  waitSecondsRemaining,
  cancelRun,
  eventWaitSteps,
  label,
  toggleWorkflow,
  removeWorkflow,
  stage,
  dirty,
  triggerReady,
  hasActions,
  draftTestBlocked,
  run,
  save,
  draftIsPublished,
  publish,
  manualTrigger,
} = useWorkflowEditorContext();
</script>

<template>
  <template v-if="draft && current">
    <header class="workflow-editor-header">
      <div class="workflow-editor-bar">
        <div class="flex min-w-0 flex-wrap items-center gap-2">
          <NuxtLink class="workflow-button" :to="workflowLocation()">
            {{ $t('workflows2') }}
          </NuxtLink>
          <AppBadge
            variant="plain"
            class="workflow-status"
            :class="{ 'workflow-status-running': current.enabled }"
            :title="
              current.enabled && !current.manual_trigger && !current.subworkflow
                ? $t('listeningForTriggerEvents')
                : undefined
            "
          >
            {{ workflowStatus(current) }}
          </AppBadge>
          <span v-if="current.next_run" class="text-xs text-slate-400">
            {{ $t('nextScheduledRun', [formatNextRun(current)]) }}
            <span v-if="current.schedule_timezone">
              · {{ current.schedule_timezone }}
            </span>
          </span>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <AppButton
            variant="plain"
            v-if="current.enabled && current.manual_trigger"
            type="button"
            class="workflow-button workflow-button-accent"
            :disabled="!!busy || !!activeRun"
            @click="runManual(current)"
          >
            {{ $t('runNow') }}
          </AppButton>
          <AppButton
            variant="plain"
            v-if="current.published_revision"
            type="button"
            class="workflow-button"
            :disabled="!!busy"
            @click="toggleWorkflow(current)"
          >
            {{ current.enabled ? $t('stop') : $t('start') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="button"
            class="workflow-button workflow-button-danger"
            :disabled="!!busy"
            @click="removeWorkflow(current)"
          >
            {{ $t('deleteWorkflow') }}
          </AppButton>
        </div>
      </div>
      <div v-if="activeRun" class="workflow-toolbar gap-3">
        <div class="space-y-1">
          <p role="status" class="text-sm font-medium">
            {{ waitingMessage || $t('runStatus.running') }}
          </p>
          <p v-if="waitSecondsRemaining !== null" class="text-xs text-slate-400">
            {{ $t('workflowWaitTimeRemaining', [waitSecondsRemaining]) }}
          </p>
          <p v-else-if="activeRun.waiting" class="text-xs text-slate-400">
            {{ $t('workflowNoTimeout') }}
          </p>
        </div>
        <AppButton
          variant="plain"
          type="button"
          class="workflow-button workflow-button-danger"
          :disabled="!!busy"
          @click="cancelRun"
        >
          {{ $t('workflowCancelRun') }}
        </AppButton>
      </div>
      <div v-if="stage !== 'runs'" class="workflow-toolbar">
        <div class="workflow-identity">
          <AppText
            variant="plain"
            as="label"
            for="workflow-name"
            class="text-xs font-medium text-slate-400"
          >
            {{ $t('workflowName') }}
          </AppText>
          <AppInput
            id="workflow-name"
            v-model="draft.name"
            maxlength="100"
            class="field-control workflow-name"
            :disabled="!!busy"
          />
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <span v-if="dirty" class="mr-1 text-xs text-amber-200">
            {{ $t('unsavedChanges') }}
          </span>
          <AppButton
            variant="plain"
            type="button"
            class="workflow-button"
            :disabled="
              !!busy || !triggerReady || !hasActions || draftTestBlocked
            "
            @click="run('workflow')"
          >
            {{ $t('testWholeWorkflow') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="button"
            class="workflow-button"
            :disabled="!!busy || !dirty || !draft.name.trim()"
            @click="save()"
          >
            {{ $t('saveDraft') }}
          </AppButton>
          <span v-if="draftIsPublished" class="text-xs text-slate-400">
            {{ $t('published') }}
          </span>
          <AppButton
            variant="plain"
            v-else
            type="button"
            class="workflow-primary"
            :disabled="
              !!busy ||
              !draft.name.trim() ||
              !triggerReady ||
              !hasActions ||
              draftTestBlocked
            "
            @click="publish"
          >
            {{
              current.enabled
                ? $t('publishChanges')
                : manualTrigger ||
                    draft.steps.some(
                      (step) =>
                        step.kind === 'trigger' &&
                        step.capability === '__subworkflow',
                    )
                  ? $t('publish')
                  : $t('publishStart')
            }}
          </AppButton>
        </div>
      </div>
      <details
        v-if="stage !== 'runs' && eventWaitSteps.length"
        class="workflow-detail mt-2"
      >
        <summary>{{ $t('workflowEventTestSettings') }}</summary>
        <div class="mt-2 grid gap-3 sm:grid-cols-2">
          <div
            v-for="step in eventWaitSteps"
            :key="step.id"
            class="space-y-2"
          >
            <p class="text-sm font-medium">{{ label(step) }}</p>
            <WorkflowEventTestSettings :step="step" />
          </div>
        </div>
      </details>
    </header>
  </template>
</template>
