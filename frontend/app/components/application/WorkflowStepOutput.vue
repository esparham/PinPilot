<script setup lang="ts">
const {
  draft,
  selected,
  allowShownOutputDrop,
  dropShownOutput,
  stepOutput,
  iterationPath,
  inspectsOutput,
  runResult,
  inspectionResult,
  failedConditionPrerequisite,
  label,
  results,
  transformStep,
  sharedValueCondition,
  caseCondition,
  branchLabel,
  inspectionPreviewId,
  inspecting,
  shownBinding,
  shownSource,
  inputSourceLabel,
  pathLabel,
  shownSample,
  showNeedsEarlierRun,
} = useWorkflowEditorContext();
</script>

<template>
  <template v-if="draft && selected">
    <section
      id="workflow-output-pane"
      tabindex="-1"
      class="workflow-dialog-body workflow-dialog-output space-y-3"
      :aria-label="$t('output')"
      @dragover="allowShownOutputDrop"
      @drop="dropShownOutput"
    >
      <div class="flex flex-wrap items-center justify-between gap-2">
        <AppText variant="plain" as="h3" class="workflow-step-pane-title">
          {{ $t('output') }}
        </AppText>
        <WorkflowOutputPin :step-id="selected.id" :output="stepOutput" />
      </div>
      <AppText
        variant="plain"
        v-if="selected.kind === 'foreach'"
        class="text-xs text-slate-400"
      >
        {{ $t('testingThisLoopRunsItsPerItem') }}
      </AppText>
      <AppText
        variant="plain"
        v-else-if="iterationPath.length"
        class="text-xs text-slate-400"
      >
        {{ $t('testingThisStepAlsoRunsEarlierSteps') }}
      </AppText>
      <AppText
        variant="plain"
        v-else-if="
          selected.kind === 'action' &&
          !inspectsOutput(selected) &&
          !draft.pins[selected.id]
        "
        class="text-xs text-slate-400"
      >
        {{ $t('testingThisStepRunsTheDeviceAction') }}
      </AppText>
      <div
        v-if="runResult || stepOutput || inspectionResult !== undefined"
        class="space-y-3"
      >
        <AppText
          variant="plain"
          v-if="draft.pins[selected.id]"
          class="text-xs text-emerald-200"
        >
          {{ $t('pinnedForDraftTests') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="runResult?.error"
          class="break-words text-sm text-rose-300"
        >
          {{ runResult.error }}
        </AppText>
        <AppText
          variant="plain"
          v-else-if="failedConditionPrerequisite"
          class="break-words text-sm text-rose-300"
        >
          {{ label(failedConditionPrerequisite) }} {{ $t('failed') }}
          {{ results[failedConditionPrerequisite.id]?.error }}
        </AppText>
        <AppText
          variant="plain"
          v-else-if="runResult?.status === 'skipped'"
          class="text-sm text-slate-400"
        >
          {{ $t('skippedOnThisRun') }}
        </AppText>
        <details v-if="runResult?.subworkflow_run" class="workflow-detail">
          <summary>
            {{
              $t('subworkflowRevision', [runResult.subworkflow_run.revision])
            }}
          </summary>
          <AppText
            v-for="(item, id) in runResult.subworkflow_run.steps"
            :key="id"
            variant="plain"
            class="mt-1 text-xs"
          >
            {{ item.name || id }} · {{ $t('runStatus.' + item.status) }}
          </AppText>
        </details>
        <pre
          v-if="runResult?.script_output"
          class="max-h-48 overflow-auto whitespace-pre-wrap text-xs"
          :aria-label="$t('scriptOutput')"
          >{{ runResult.script_output }}</pre>
        <WorkflowOutput
          v-if="
            inspectionResult !== null && typeof inspectionResult === 'object'
          "
          :key="selected.id"
          :step="selected.id"
          :value="inspectionResult"
        />
        <ResultValue
          v-else-if="inspectionResult !== undefined"
          :value="inspectionResult"
        />
        <ResultValue
          v-else-if="
            transformStep &&
            stepOutput?.result &&
            Object.hasOwn(stepOutput.result, 'value')
          "
          :value="stepOutput.result.value"
        />
        <AppText
          variant="plain"
          v-else-if="
            (sharedValueCondition || caseCondition) && stepOutput?.result?.case
          "
          class="rounded-lg border border-slate-700/60 p-3 text-sm"
        >
          {{ $t('takesThe') }}
          <strong>
            {{
              branchLabel(selected, stepOutput.result.branch) ||
              stepOutput.result.case
            }}
          </strong>
          {{ $t('branch2') }}
        </AppText>
        <AppText
          variant="plain"
          v-else-if="
            selected.kind === 'if' &&
            typeof stepOutput?.result?.matched === 'boolean'
          "
          class="rounded-lg border border-slate-700/60 p-3 text-sm"
        >
          {{ $t('takesThe') }}
          <strong>
            {{ stepOutput.result.matched ? $t('true') : $t('false') }}
          </strong>
          {{ $t('branch2') }}
        </AppText>
        <WorkflowOutput
          v-else-if="stepOutput && selected.id !== inspectionPreviewId"
          :key="selected.id"
          :step="selected.id"
          :value="stepOutput"
        />
        <details v-if="runResult?.inputs" class="workflow-detail">
          <summary>{{ $t('resolvedInputs') }}</summary>
          <pre
            class="mt-2 max-h-64 overflow-auto whitespace-pre-wrap break-all text-xs"
            >{{ JSON.stringify(runResult.inputs, null, 2) }}</pre>
        </details>
      </div>
      <section
        v-else-if="inspecting && shownBinding"
        class="space-y-2 rounded-lg border border-slate-700/60 p-3"
        :aria-label="$t('resultPreview')"
      >
        <AppText
          variant="plain"
          as="h4"
          class="text-sm font-semibold text-slate-100"
        >
          {{ $t('resultPreview') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="shownSource"
          class="break-words text-xs text-slate-400"
        >
          {{ inputSourceLabel(shownSource) }} ·
          {{ pathLabel(shownBinding.$ref.path) || $t('wholeOutput') }}
        </AppText>
        <WorkflowOutput
          v-if="
            shownSource &&
            shownSample !== null &&
            typeof shownSample === 'object'
          "
          :key="shownSource.id"
          :step="shownSource.id"
          :value="shownSample"
        />
        <ResultValue
          v-else-if="shownSource && shownSample !== undefined"
          :value="shownSample"
        />
        <AppText
          variant="plain"
          v-else-if="!shownSource"
          class="text-xs text-slate-400"
        >
          {{ $t('choosePreviousStepOutput') }}
        </AppText>
        <AppText
          variant="plain"
          v-else-if="showNeedsEarlierRun"
          class="text-xs text-slate-400"
        >
          {{ $t('runThisPathToGetTheResult') }}
        </AppText>
        <AppText variant="plain" v-else class="text-xs text-slate-400">
          {{ $t('theCurrentSampleDoesNotContainThis') }}
        </AppText>
      </section>
      <AppText variant="plain" v-else class="text-sm text-slate-400">
        {{ $t('noStepOutput') }}
      </AppText>
    </section>
  </template>
</template>
