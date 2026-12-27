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
  instanceSettingsPending,
  removeStep,
  openDefaultInputs,
  nextSteps,
  openStep,
  nextStepOptions,
  dirty,
  needsSourceSave,
  save,
  usesPluginForm,
  dialogHeading,
} = useWorkflowEditorContext();
const panes = [
  { id: 'input', label: 'inputData' },
  { id: 'settings', label: 'stepSettings' },
  { id: 'output', label: 'output' },
] as const;
const pane = ref<(typeof panes)[number]['id']>('settings');
const expanded = ref(false);
const wide = ref(false);
const docked = computed(
  () => stage.value === 'configure' && wide.value && !expanded.value,
);
const split = computed(
  () => stage.value === 'configure' && wide.value && expanded.value,
);
const canNavigate = computed(
  () =>
    !busy.value &&
    !sourceBuilder.value?.saving &&
    !instanceSettingsPending.value &&
    !selectedSource.value,
);
let desktop: MediaQueryList | undefined;
function updateWidth() {
  wide.value = !!desktop?.matches;
}
onMounted(() => {
  desktop = window.matchMedia('(min-width: 72rem)');
  updateWidth();
  desktop.addEventListener('change', updateWidth);
});
onBeforeUnmount(() => desktop?.removeEventListener('change', updateWidth));
watch([stage, selectedId], () => {
  pane.value = 'settings';
  if (stage.value !== 'configure') expanded.value = false;
});
watch(docked, () =>
  nextTick(() => dialogHeading.value?.focus({ preventScroll: true })),
);
async function testStep() {
  if (await runSelectedStep()) pane.value = 'output';
}
</script>

<template>
  <AppModalTransition :inline="docked">
    <AppModal
      v-if="draft && current && workflowDialogOpen"
      :inline="docked"
      class="w-full rounded-2xl border border-slate-400/20 bg-dialog text-slate-200 shadow-2xl"
      :class="
        docked
          ? 'workflow-inspector'
          : stage === 'configure'
            ? 'workflow-config-modal h-[min(68rem,calc(100dvh-1.5rem))] max-w-[110rem]'
            : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-[44rem]'
      "
      aria-labelledby="workflow-dialog-title"
      @dismiss="dismissWorkflowDialog"
      @keydown.esc="
        docked &&
        !$event.defaultPrevented &&
        ($event.stopPropagation(), dismissWorkflowDialog())
      "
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
            <div v-if="stage !== 'sample' && (dirty || needsSourceSave)" class="workflow-unsaved">
              {{ $t('unsavedChanges') }}
            </div>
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
              @click="testStep"
            >
              {{ $t('runToHere') }}
            </AppButton>
            <AppButton
              v-if="stage === 'configure' && wide"
              variant="plain"
              class="workflow-panel-icon"
              :aria-label="
                $t(docked ? 'expandStepSettings' : 'dockStepSettings')
              "
              :title="$t(docked ? 'expandStepSettings' : 'dockStepSettings')"
              @click="expanded = !expanded"
            >
              <svg
                viewBox="0 0 20 20"
                fill="none"
                stroke="currentColor"
                stroke-width="1.5"
                aria-hidden="true"
              >
                <path
                  :d="
                    docked
                      ? 'M7 3H3v4m10-4h4v4M3 13v4h4m10-4v4h-4'
                      : 'M3 7h4V3m10 4h-4V3M7 17v-4H3m10 4v-4h4'
                  "
                />
              </svg>
            </AppButton>
            <AppButton
              variant="plain"
              type="button"
              class="workflow-panel-icon"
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
          <div
            v-if="stage === 'configure' && !split"
            class="workflow-pane-links"
            role="group"
            :aria-label="$t('workflowStepSections')"
          >
            <AppButton
              v-for="item in panes"
              :key="item.id"
              variant="plain"
              :aria-pressed="pane === item.id"
              :aria-controls="'workflow-' + item.id + '-pane'"
              @click="pane = item.id"
            >
              {{ $t(item.label) }}
            </AppButton>
          </div>
          <div
            class="workflow-dialog-setup"
            :class="{ 'workflow-dialog-split': split }"
            :data-active-pane="
              stage === 'configure' && !split ? pane : undefined
            "
          >
            <template v-if="stage === 'configure'">
              <WorkflowStepInputs />
              <WorkflowStepConfiguration />
            </template>
            <WorkflowStepOutput />
          </div>
          <div class="workflow-inspector-footer workflow-dialog-footer">
            <div class="workflow-footer-actions">
              <AppMenu
                v-if="selected.after && !selectedSource?.copyFrom"
                :label="$t('workflowStepActions', [label(selected)])"
                :items="[
                  {
                    value: 'remove',
                    label: $t('removeStep'),
                    disabled:
                      !!busy ||
                      !!sourceBuilder?.saving ||
                      (instanceSettingsPending && !selectedSource),
                  },
                ]"
                @select="removeStep()"
              >
                <span aria-hidden="true">···</span>
              </AppMenu>
              <AppButton
                v-if="nextSteps.length === 1"
                :disabled="!canNavigate"
                @click="openStep(nextSteps[0]!.id)"
              >
                <span>{{ $t('goToNextStep') }}</span>
              </AppButton>
              <AppSelect
                v-else-if="nextSteps.length > 1"
                model-value=""
                :label="$t('goToNextStep')"
                :placeholder="$t('goToNextStep')"
                :options="nextStepOptions"
                :disabled="!canNavigate"
                @update:model-value="openStep"
              />
            </div>
            <div class="workflow-footer-actions workflow-save-actions">
              <AppButton
                v-if="stage === 'test'"
                :disabled="!!busy"
                @click="
                  stage = 'configure';
                  openDefaultInputs();
                "
              >
                {{ $t('back') }}
              </AppButton>
              <AppButton
                v-else
                :disabled="!!busy || sourceBuilder?.saving"
                @click="dismissWorkflowDialog"
              >
                {{ $t('done') }}
              </AppButton>
              <AppButton
                variant="plain"
                class="workflow-primary"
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
