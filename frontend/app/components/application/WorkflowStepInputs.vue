<script setup lang="ts">
const {
  draft,
  selected,
  inspecting,
  choosingComparisonValue,
  scriptedStep,
  buildingConditionData,
  mergePrimary,
  label,
  busy,
  mergeChoices,
  toggleMergeSource,
  previousInputStep,
  inputSources,
  inputSourceLabel,
  canEditTriggerSample,
  sampleText,
  samplePlaceholder,
  trigger,
  invalidate,
  results,
  declaredOutput,
  visibleBinding,
  bindingKey,
  bindingLabel,
  pickOutput,
  picked,
  comparisonEditor,
  pathLabel,
} = useWorkflowEditorContext();
</script>

<template>
  <template v-if="draft && selected">
    <section
      id="workflow-input-pane"
      tabindex="-1"
      aria-labelledby="workflow-input-data"
      class="workflow-dialog-inputs space-y-3"
    >
      <AppText
        variant="plain"
        as="h3"
        id="workflow-input-data"
        class="workflow-step-pane-title"
      >
        {{
          inspecting
            ? $t('chooseOutputToShow')
            : choosingComparisonValue
              ? $t('valueToCheck')
              : scriptedStep && !buildingConditionData
                ? $t('chooseDataForJavascript')
                : $t('inputData')
        }}
      </AppText>
      <template v-if="selected.kind === 'merge'">
        <AppText variant="plain" class="text-sm text-slate-400">
          {{ $t('mergeBranchesBehavior') }}
        </AppText>
        <AppText variant="plain" v-if="mergePrimary" class="text-sm">
          {{ $t('mergePrimaryBranch', [label(mergePrimary)]) }}
        </AppText>
        <fieldset class="space-y-2" :disabled="!!busy">
          <legend class="mb-2 text-sm font-medium">
            {{ $t('mergeAdditionalBranches') }}
          </legend>
          <AppSwitch
            v-for="source in mergeChoices"
            :key="source.id"
            :model-value="source.connected"
            @update:model-value="toggleMergeSource(source.id, $event)"
          >
            {{ source.label }}
            <span v-if="!source.available" class="text-amber-200">
              · {{ $t('mergeBranchUnavailable') }}
            </span>
          </AppSwitch>
          <AppText
            variant="plain"
            v-if="!mergeChoices.length"
            class="text-sm text-slate-400"
          >
            {{ $t('noMergeBranches') }}
          </AppText>
        </fieldset>
      </template>
      <template v-else-if="inputSources.length">
        <WorkflowInputSource
          v-for="{ step, output } in inputSources"
          :key="`${selected.id}-${step.id}`"
          :step-id="step.id"
          :trigger-step="step.kind === 'trigger'"
          :output="output"
          :open="
            step.id === previousInputStep?.id ||
            visibleBinding?.$ref.step === step.id
          "
          :name="inputSourceLabel(step)"
          :can-edit-trigger-sample="canEditTriggerSample"
          :sample-text="sampleText"
          :sample-placeholder="samplePlaceholder"
          :busy="!!busy"
          :skipped="results[step.id]?.status === 'skipped'"
          :declared-output="output == null ? declaredOutput(step) : undefined"
          :selected-binding="
            visibleBinding ? bindingKey(visibleBinding) : undefined
          "
          @sample="sampleText = $event"
          @invalidate="trigger && invalidate(trigger.id)"
          @pick="pickOutput"
        />
        <AppText
          variant="plain"
          v-if="picked"
          class="break-words text-xs text-emerald-200"
        >
          {{
            $t(
              comparisonEditor
                ? 'selectedComparisonOutputHint'
                : 'selectedOutputHint',
              [
                bindingLabel(picked) ||
                  pathLabel(picked.$ref.path) ||
                  $t('wholeOutput'),
              ],
            )
          }}
        </AppText>
      </template>
      <AppText variant="plain" v-else class="text-sm text-slate-400">
        {{ $t('noPreviousStepOutputs') }}
      </AppText>
    </section>
  </template>
</template>
