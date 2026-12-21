<script setup lang="ts">
const {
  draft, selected, inspecting, choosingComparisonValue, scriptedStep, buildingConditionData,
  mergePrimary, label, busy, mergeChoices, toggleMergeSource, previousInputStep, inputSources, inputSourceLabel,
  canEditTriggerSample, sampleText, samplePlaceholder, trigger, invalidate, canCaptureTriggerSample,
  capture, capability, results, declaredOutput, visibleBinding,
  bindingKey, bindingLabel, pickOutput, picked, comparisonEditor, pathLabel
} = useWorkflowEditorContext()
</script>

<template>
  <template v-if="draft && selected">
    <section id="workflow-input-pane" tabindex="-1" aria-labelledby="workflow-input-data" class="workflow-dialog-inputs space-y-3">
      <AppText variant="plain" as="h3" id="workflow-input-data" class="workflow-step-pane-title">{{ inspecting ? $t('chooseOutputToShow') : choosingComparisonValue ? $t('valueToCheck') : scriptedStep && !buildingConditionData ? $t('chooseDataForJavascript') : $t('inputData') }}</AppText>
      <template v-if="selected.kind === 'merge'">
        <AppText variant="plain" class="text-sm text-slate-400">{{ $t('mergeBranchesBehavior') }}</AppText>
        <AppText variant="plain" v-if="mergePrimary" class="text-sm">{{ $t('mergePrimaryBranch', [label(mergePrimary)]) }}</AppText>
        <fieldset class="space-y-2" :disabled="!!busy">
          <legend class="mb-2 text-sm font-medium">{{ $t('mergeAdditionalBranches') }}</legend>
          <AppSwitch v-for="source in mergeChoices" :key="source.id"
            :model-value="source.connected" @update:model-value="toggleMergeSource(source.id, $event)">
            {{ source.label }}<span v-if="!source.available" class="text-amber-200"> · {{ $t('mergeBranchUnavailable') }}</span>
          </AppSwitch>
          <AppText variant="plain" v-if="!mergeChoices.length" class="text-sm text-slate-400">{{ $t('noMergeBranches') }}</AppText>
        </fieldset>
      </template>
      <template v-else-if="inputSources.length">
        <details v-for="{ step, output } in inputSources" :key="`${selected.id}-${step.id}`"
          class="workflow-detail" :open="step.id === previousInputStep?.id || visibleBinding?.$ref.step === step.id">
          <summary>{{ inputSourceLabel(step) }}</summary>
          <div class="mt-2 space-y-2">
            <template v-if="step.kind === 'trigger'">
              <details v-if="canEditTriggerSample" class="workflow-detail">
                <summary>{{ $t('enterSampleJson') }}</summary>
                <AppText variant="plain" as="label" class="field-label mt-2">{{ $t('eventPayload') }}
                  <AppTextarea variant="plain" v-model="sampleText" :placeholder="samplePlaceholder" rows="5" class="field-control font-mono text-xs" spellcheck="false"
                    :disabled="!!busy" @input="trigger && invalidate(trigger.id)" />
                </AppText>
              </details>
              <AppButton variant="plain" v-if="canCaptureTriggerSample" type="button" class="device-action text-xs" :disabled="!!busy" @click="capture">
                {{ $t('captureNextEvent') }}
              </AppButton>
              <AppText variant="plain" v-if="canCaptureTriggerSample && capability(step)?.sample_from_outputs
                && !output && !sampleText.trim()" class="text-xs text-slate-400">{{ $t('captureOrEnterTriggerSample') }}</AppText>
            </template>
            <AppText variant="plain" v-if="results[step.id]?.status === 'skipped'" class="text-xs text-slate-400">{{ $t('thisSampleTookADifferentBranchThe') }}</AppText>
            <WorkflowOutput :step="step.id" :value="output ?? declaredOutput(step)" :fields-only="!output"
              :selected-binding="visibleBinding ? bindingKey(visibleBinding) : undefined"
              map @pick="pickOutput" />
          </div>
        </details>
        <AppText variant="plain" v-if="picked" class="break-words text-xs text-emerald-200">
          {{ $t(comparisonEditor ? 'selectedComparisonOutputHint' : 'selectedOutputHint', [bindingLabel(picked) || pathLabel(picked.$ref.path) || $t('wholeOutput')]) }}
        </AppText>
      </template>
      <AppText variant="plain" v-else class="text-sm text-slate-400">{{ $t('noPreviousStepOutputs') }}</AppText>
    </section>
  </template>
</template>
