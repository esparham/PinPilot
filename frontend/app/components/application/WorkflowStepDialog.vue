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
const wide = useAutomationDesktop();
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
  <AutomationInspector
    ref="dialogHeading"
    :open="!!(draft && current && workflowDialogOpen)"
    :docked="docked"
    :title="selected && stage !== 'sample' ? label(selected) : $t('getASample')"
    :modal-class="
      stage === 'configure'
        ? 'workflow-config-modal h-[min(68rem,calc(100dvh-1.5rem))] max-w-[110rem]'
        : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-[44rem]'
    "
    :close-label="$t('closeWorkflowStep')"
    :resize-label="
      stage === 'configure' && wide
        ? $t(docked ? 'expandStepSettings' : 'dockStepSettings')
        : undefined
    "
    :busy="!!busy"
    @resize="expanded = !expanded"
    @dismiss="dismissWorkflowDialog"
  >
    <template #description>
      <div
        v-if="stage !== 'sample' && (dirty || needsSourceSave)"
        class="workflow-unsaved"
      >
        {{ $t('unsavedChanges') }}
      </div>
      <AppText
        variant="plain"
        v-if="
          selected && (currentDevice || selectedSource) && stage === 'configure'
        "
        class="mt-0.5 break-words text-xs text-slate-400"
      >
        {{ selectedSource?.name || currentDevice?.name }}
        <span v-if="selectedSource || currentSource" class="ml-1">
          ·
          {{
            $t(sharedSourceSettings ? 'sharedSource' : 'workflowLocalSource')
          }}
        </span>
      </AppText>
    </template>
    <template #header-actions>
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
    </template>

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
        :data-active-pane="stage === 'configure' && !split ? pane : undefined"
      >
        <template v-if="stage === 'configure'">
          <WorkflowStepInputs />
          <WorkflowStepConfiguration />
        </template>
        <WorkflowStepOutput />
      </div>
    </template>

    <template v-if="selected && stage !== 'sample'" #footer-start>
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
    </template>
    <template v-if="selected && draft && stage !== 'sample'" #footer-end>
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
    </template>
  </AutomationInspector>
</template>
