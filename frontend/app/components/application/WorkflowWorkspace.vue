<script setup lang="ts">
const {
  draft,
  current,
  stage,
  hasGaps,
  invalidBindings,
  invalidMerges,
  incompleteEventWait,
  formPublicationRequired,
  hasEffects,
  trigger,
  busy,
  workflowDialogOpen,
  selectedSource,
  instanceSettingsPending,
  sourceBuilder,
  selectLogStep,
  openStep,
  showHistory,
  selectedId,
  displayedResults,
  displayedRun,
  stepProgress,
  label,
  stepIcon,
  showingLiveRun,
  triggerReady,
  selectCanvasStep,
  removeCanvasStep,
  canReconnect,
  reconnect,
  chooseAdd,
  chooseAddOnBranch,
  stepMap,
  runLogOpen,
  logEntries,
  loggedStep,
  logStatus,
  loggedPreview,
  loggedResult,
  loggedOutput,
  loggedInspection,
  workspace,
} = useWorkflowEditorContext();
const canvasLocked = computed(
  () =>
    !!busy.value ||
    (workflowDialogOpen.value &&
      (!!selectedSource.value ||
        instanceSettingsPending.value ||
        !!sourceBuilder.value?.saving)),
);
</script>

<template>
  <template v-if="draft && current">
    <AutomationBoardBar v-if="stage !== 'runs'" :title="$t('workflowCanvas')">
      <template #description>
        <AppText
          variant="plain"
          v-if="hasGaps"
          class="mt-1 text-xs text-amber-200"
        >
          {{ $t('resolveWorkflowGaps') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="invalidBindings.size"
          class="mt-1 text-xs text-amber-200"
        >
          {{ $t('reviewInvalidWorkflowBindings') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="invalidMerges.size"
          class="mt-1 text-xs text-amber-200"
        >
          {{ $t('reviewMergeBranches') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="incompleteEventWait"
          class="mt-1 text-xs text-amber-200"
        >
          {{ $t('workflowCompleteEventWait') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="formPublicationRequired"
          class="mt-1 text-xs text-amber-200"
        >
          {{ $t('forms.publishBeforeWorkflow') }}
        </AppText>
        <AppText
          variant="plain"
          v-if="hasEffects"
          class="mt-1 text-xs text-slate-400"
        >
          {{ $t('testsExecuteDeviceActionsAndCanSend') }}
        </AppText>
      </template>
      <AppButton
        variant="plain"
        v-if="trigger?.capability"
        type="button"
        class="workflow-button"
        :disabled="canvasLocked"
        @click="openStep(trigger.id)"
      >
        {{ $t('editTrigger') }}
      </AppButton>
      <AppButton
        variant="plain"
        type="button"
        class="workflow-button"
        :disabled="canvasLocked"
        @click="showHistory"
      >
        {{ $t('runHistory') }}
      </AppButton>
    </AutomationBoardBar>
    <section v-if="stage !== 'runs'" ref="workspace" class="workflow-workspace">
      <div class="min-w-0">
        <WorkflowCanvas
          :key="current.id"
          :name="draft.name"
          :steps="draft.steps"
          :selected="selectedId"
          :results="displayedResults"
          :step-progress="stepProgress"
          :label="label"
          :icon="stepIcon"
          :pins="showingLiveRun ? {} : draft.pins"
          :invalid-bindings="invalidBindings"
          :disabled="canvasLocked"
          :trigger-ready="triggerReady"
          :allow-add="triggerReady && !canvasLocked && draft.steps.length < 50"
          :can-reconnect="canReconnect"
          @reconnect="reconnect"
          @select="selectCanvasStep"
          @edit="openStep"
          @remove="removeCanvasStep"
          @skip="removeCanvasStep($event, false)"
          @append-branch="chooseAddOnBranch"
          @insert="(id) => chooseAdd(stepMap.get(id)!.after!, id)"
          @move="
            (id, position) => {
              if (stepMap.get(id)) stepMap.get(id)!.position = position;
            }
          "
        >
          <template #inspector><WorkflowStepDialog /></template>
        </WorkflowCanvas>
        <WorkflowRunResults
          v-if="displayedRun"
          :key="displayedRun.id"
          :steps="displayedRun.steps"
          class="workflow-log"
        />
        <details
          class="workflow-log"
          :open="runLogOpen"
          @toggle="
            runLogOpen = ($event.currentTarget as HTMLDetailsElement).open
          "
        >
          <summary>
            {{ $t(showingLiveRun ? 'latestWorkflowRun' : 'testResults') }}
            <span v-if="logEntries.length" class="ml-2 text-xs text-slate-400">
              {{ logEntries.length }}
            </span>
          </summary>
          <div v-if="loggedStep" class="workflow-log-body">
            <div class="workflow-log-list">
              <WorkflowLogEntry
                v-for="item in logEntries"
                :key="item.id"
                :name="label(item)"
                :status="logStatus(item)"
                :selected="loggedStep.id === item.id"
                @select="selectLogStep(item.id)"
              />
            </div>
            <section class="workflow-log-data" :aria-label="$t('stepResult')">
              <div
                class="mb-2 flex flex-wrap items-center justify-between gap-2"
              >
                <AppText
                  variant="plain"
                  as="h3"
                  class="break-words text-sm font-semibold"
                >
                  {{ label(loggedStep) }}
                </AppText>
                <WorkflowOutputPin
                  :step-id="loggedStep.id"
                  :output="loggedOutput"
                  :sample="loggedStep.kind === 'trigger'"
                />
              </div>
              <AppText
                variant="plain"
                v-if="loggedPreview || loggedResult || loggedOutput"
                class="mb-2 text-xs text-slate-400"
              >
                {{ logStatus(loggedStep) }}
                <template
                  v-if="
                    !loggedPreview && loggedResult?.duration_ms !== undefined
                  "
                >
                  · {{ loggedResult.duration_ms }} ms
                </template>
              </AppText>
              <AppText
                variant="plain"
                v-if="loggedResult?.error"
                class="mb-2 break-words text-sm text-rose-300"
              >
                {{ loggedResult.error }}
              </AppText>
              <pre
                v-if="loggedResult?.script_output"
                class="mb-2 whitespace-pre-wrap break-words text-xs"
                >{{ loggedResult.script_output }}</pre>
              <WorkflowOutput
                v-if="
                  loggedInspection !== null &&
                  typeof loggedInspection === 'object'
                "
                :key="loggedStep.id"
                :step="loggedStep.id"
                :value="loggedInspection"
              />
              <ResultValue
                v-else-if="loggedInspection !== undefined"
                :value="loggedInspection"
              />
              <AppText
                variant="plain"
                v-else-if="loggedPreview"
                class="text-xs text-slate-400"
              >
                {{ $t('theCurrentSampleDoesNotContainThis') }}
              </AppText>
              <WorkflowOutput
                v-else-if="loggedOutput"
                :key="loggedStep.id"
                :step="loggedStep.id"
                :value="loggedOutput"
              />
              <AppText
                variant="plain"
                v-else-if="!loggedResult"
                class="text-xs text-slate-400"
              >
                {{ $t('noStepResult') }}
              </AppText>
              <details v-if="loggedResult?.inputs" class="workflow-detail mt-2">
                <summary>{{ $t('resolvedInputs') }}</summary>
                <pre class="mt-2 whitespace-pre-wrap break-all text-xs">{{
                  JSON.stringify(loggedResult.inputs, null, 2)
                }}</pre>
              </details>
            </section>
          </div>
          <AppText variant="plain" v-else class="p-5 text-sm text-slate-400">
            {{ $t('noTestResults') }}
          </AppText>
        </details>
      </div>
    </section>
  </template>
</template>
