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
const inspectorOpen = computed(() => workflowDialogOpen.value && stage.value !== 'sample');
const docked = computed(() => inspectorOpen.value && wide.value && !expanded.value);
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
watch([stage, selectedId], () => { pane.value = 'settings'; });
watch(inspectorOpen, (open) => {
  if (!open) expanded.value = false;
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
    :open="!!(draft && current && inspectorOpen)"
    :docked="docked"
    :expanded="expanded"
    :title="selected ? label(selected) : ''"
    :modal-class="
      expanded
        ? 'workflow-config-modal h-[min(68rem,calc(100dvh-1.5rem))] max-w-[110rem]'
        : 'h-[min(52rem,calc(100dvh-1.5rem))] max-w-[44rem]'
    "
    :close-label="$t('closeWorkflowStep')"
    :resize-label="
      $t(expanded ? (wide ? 'dockStepSettings' : 'collapseStepSettings') : 'expandStepSettings')
    "
    :busy="!!busy"
    @resize="expanded = !expanded"
    @dismiss="dismissWorkflowDialog"
  >
    <template #description>
      <div
        v-if="dirty || needsSourceSave"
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

    <template v-if="selected">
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

    <template v-if="selected" #footer-start>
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
    <template v-if="selected && draft" #footer-end>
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
