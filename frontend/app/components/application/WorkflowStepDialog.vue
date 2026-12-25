<script setup lang="ts">
const {
  draft,
  current,
  workflowDialogOpen,
  stage,
  dismissWorkflowDialog,
  selected,
  label,
  currentDevice,
  selectedSource,
  currentSource,
  sharedSourceSettings,
  busy,
  sourceBuilder,
  pluginSettingsBlockRun,
  canTestStep,
  runSelectedStep,
  message,
  stepProgress,
  selectedId,
  error,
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
  jumpToWorkflowPane,
  instanceSettingsPending,
  removeStep,
  openDefaultInputs,
  appendAfterSelected,
  nextSteps,
  openStep,
  nextStepOptions,
  dirty,
  needsSourceSave,
  save,
  usesPluginForm,
  dialogHeading,
} = useWorkflowEditorContext();
</script>

<template>
  <AppModalTransition>
    <AppModal
      v-if="draft && current && workflowDialogOpen"
      class="w-full rounded-2xl border border-slate-400/20 bg-dialog text-slate-200 shadow-2xl"
      :class="
        stage === 'configure'
          ? 'h-[min(68rem,calc(100dvh-1.5rem))] max-w-[110rem]'
          : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-[44rem]'
      "
      aria-labelledby="workflow-dialog-title"
      @dismiss="dismissWorkflowDialog"
    >
      <div class="workflow-dialog-shell">
        <header class="workflow-dialog-header">
          <div class="min-w-0 flex-1">
            <AppText
              variant="plain"
              as="h2"
              id="workflow-dialog-title"
              ref="dialogHeading"
              data-modal-focus
              tabindex="-1"
              class="wrap-anywhere text-base font-semibold leading-tight text-white focus:outline-none"
            >
              {{
                selected && stage !== 'sample'
                  ? label(selected)
                  : $t('getASample')
              }}
            </AppText>
            <AppText
              variant="plain"
              v-if="
                selected &&
                (currentDevice || selectedSource) &&
                stage === 'configure'
              "
              class="mt-0.5 break-words text-xs text-slate-400"
            >
              {{ selectedSource?.name || currentDevice?.name }}
              <span v-if="selectedSource || currentSource" class="ml-1">
                ·
                {{
                  $t(
                    sharedSourceSettings
                      ? 'sharedSource'
                      : 'workflowLocalSource',
                  )
                }}
              </span>
            </AppText>
          </div>
          <div class="flex shrink-0 items-center gap-2">
            <AppButton
              variant="plain"
              v-if="stage !== 'sample'"
              type="button"
              class="workflow-primary"
              :disabled="
                !!busy ||
                sourceBuilder?.saving ||
                pluginSettingsBlockRun ||
                !canTestStep
              "
              @click="runSelectedStep()"
            >
              {{ $t('runToHere') }}
            </AppButton>
            <AppButton
              variant="plain"
              type="button"
              class="rounded-lg px-2 py-1 text-xl text-slate-400 hover:bg-white/5"
              :aria-label="$t('closeWorkflowStep')"
              :disabled="!!busy"
              @click="dismissWorkflowDialog"
            >
              ×
            </AppButton>
          </div>
        </header>
        <div
          v-if="busy || message || stepProgress.get(selectedId) === 'running'"
          role="status"
          class="workflow-dialog-status break-words text-sm"
          :class="
            stepProgress.get(selectedId) === 'running'
              ? 'text-emerald-300'
              : error
                ? 'text-rose-200'
                : 'text-slate-200'
          "
        >
          {{
            stepProgress.get(selectedId) === 'running'
              ? $t('runStatus.running')
              : busy
                ? `${busy}…`
                : message
          }}
        </div>

        <template v-if="stage === 'sample'">
          <div class="workflow-dialog-body space-y-4">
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
                  showSampleEditor
                    ? $t('hideJsonEditor')
                    : $t('enterSampleJson')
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
          <div class="workflow-stage-footer workflow-dialog-footer">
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

        <template v-else-if="selected">
          <nav
            v-if="stage === 'configure'"
            class="workflow-pane-links"
            :aria-label="$t('workflowStepSections')"
          >
            <AppButton
              variant="plain"
              type="button"
              class="device-action"
              aria-controls="workflow-input-pane"
              @click="jumpToWorkflowPane('workflow-input-pane')"
            >
              {{ $t('inputData') }}
            </AppButton>
            <AppButton
              variant="plain"
              type="button"
              class="device-action"
              aria-controls="workflow-settings-pane"
              @click="jumpToWorkflowPane('workflow-settings-pane')"
            >
              {{ $t('settings') }}
            </AppButton>
            <AppButton
              variant="plain"
              type="button"
              class="device-action"
              aria-controls="workflow-output-pane"
              @click="jumpToWorkflowPane('workflow-output-pane')"
            >
              {{ $t('output') }}
            </AppButton>
          </nav>
          <div
            class="workflow-dialog-setup"
            :class="{ 'workflow-dialog-split': stage === 'configure' }"
          >
            <template v-if="stage === 'configure'">
              <WorkflowStepInputs />
              <WorkflowStepConfiguration />
            </template>

            <WorkflowStepOutput />
          </div>
          <div class="workflow-stage-footer workflow-dialog-footer">
            <div class="flex flex-wrap items-center gap-2">
              <AppButton
                variant="plain"
                v-if="selected.after && !selectedSource?.copyFrom"
                type="button"
                class="device-action text-rose-300! hover:text-rose-200! disabled:opacity-40"
                :disabled="
                  !!busy ||
                  sourceBuilder?.saving ||
                  (instanceSettingsPending && !selectedSource)
                "
                @click="removeStep()"
              >
                {{ $t('removeStep') }}
              </AppButton>
              <AppButton
                variant="plain"
                v-if="stage === 'test'"
                type="button"
                class="device-action disabled:opacity-40"
                :disabled="!!busy"
                @click="
                  stage = 'configure';
                  openDefaultInputs();
                "
              >
                {{ $t('back') }}
              </AppButton>
              <AppButton
                variant="plain"
                v-else
                type="button"
                class="device-action disabled:opacity-40"
                :disabled="!!busy"
                @click="dismissWorkflowDialog"
              >
                {{ $t('backToWorkflow') }}
              </AppButton>
            </div>
            <div
              class="ml-auto flex min-w-0 flex-wrap items-center justify-end gap-2"
            >
              <AppButton
                variant="plain"
                type="button"
                class="device-action disabled:opacity-40"
                :disabled="
                  !!busy ||
                  instanceSettingsPending ||
                  !!selectedSource ||
                  draft.steps.length >= 50
                "
                @click="appendAfterSelected"
              >
                {{ $t('addNextStep') }}
              </AppButton>
              <AppButton
                variant="plain"
                v-if="nextSteps.length === 1"
                type="button"
                class="workflow-primary"
                :disabled="
                  !!busy || instanceSettingsPending || !!selectedSource
                "
                @click="openStep(nextSteps[0]!.id)"
              >
                {{ $t('goToNextStep') }}
              </AppButton>
              <AppSelect
                v-else-if="nextSteps.length > 1"
                model-value=""
                :label="$t('goToNextStep')"
                :placeholder="$t('goToNextStep')"
                :options="nextStepOptions"
                :disabled="
                  !!busy || instanceSettingsPending || !!selectedSource
                "
                class="mt-0! w-52! max-w-full"
                @update:model-value="openStep"
              />
              <AppButton
                variant="plain"
                type="button"
                class="device-action device-action-on disabled:opacity-40"
                :disabled="
                  !!busy ||
                  sourceBuilder?.saving ||
                  !draft.name.trim() ||
                  !(dirty || needsSourceSave) ||
                  (needsSourceSave && !sourceBuilder?.canSave)
                "
                @click="save()"
              >
                {{ $t(usesPluginForm ? 'saveChanges' : 'saveDraft') }}
              </AppButton>
            </div>
          </div>
        </template>
      </div>
    </AppModal>
  </AppModalTransition>
</template>
