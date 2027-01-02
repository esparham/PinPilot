<script setup lang="ts">
import WorkflowEventTestSettings from './WorkflowEventTestSettings.vue';

const {
  draft,
  selected,
  busy,
  sourceBuilder,
  label,
  parentBranches,
  actionOptions,
  waitDeviceOptions,
  allowFormWait,
  setWaitSource,
  setWaitDevice,
  setWaitEvent,
  updateWaitForm,
  activeRun,
  waitFormLink,
  changeBranch,
  setCapability,
  usesPluginForm,
  sharedSourceSettings,
  copySourceToWorkflow,
  selectedSource,
  currentDefinition,
  currentDevice,
  stepOutput,
  inputFields,
  stepInputErrors,
  bindingChoices,
  picked,
  bindingLabel,
  pluginInputSample,
  canTestStep,
  setInput,
  runSelectedStep,
  instanceSettingsPending,
  sourceSaved,
  comparisonEditor,
  recordingReading,
  hasGapOnPath,
  invalidFields,
  invalidMerges,
  pluginSettingsBlockRun,
  conditionModes,
  setConditionMode,
  allowShownOutputDrop,
  dropShownOutput,
  shownBinding,
  bindingKey,
  javascriptCondition,
  sharedValueCondition,
  comparisonRows,
  invalidate,
  removeCase,
  removeRule,
  comparisonOptions,
  groupedCondition,
  caseCondition,
  addRule,
  addCase,
  inspecting,
  expandedFields,
  needsValue,
  setInputExpanded,
  removeField,
  capability,
  scriptedStep,
  transformStep,
  conditionBinding,
  conditionSource,
  inputSourceLabel,
  pathLabel,
  conditionValueType,
  conditionMissingSources,
  fieldName,
  addField,
} = useWorkflowEditorContext();

const previousTimeout = ref<number>();
watch(() => selected.value?.id, () => { previousTimeout.value = undefined; });

function toggleWaitTimeout(noTimeout: boolean) {
  if (noTimeout) {
    const seconds = selected.value?.inputs.seconds;
    previousTimeout.value = Number.isFinite(seconds) && seconds >= 1 ? seconds : undefined;
  }
  setInput('seconds', noTimeout ? null : previousTimeout.value ?? 30);
}
</script>

<template>
  <template v-if="draft && selected">
    <section
      id="workflow-settings-pane"
      tabindex="-1"
      :aria-label="$t('settings')"
      class="workflow-dialog-settings workflow-dialog-body space-y-4"
    >
      <fieldset class="min-w-0" :disabled="!!busy || sourceBuilder?.saving">
        <WorkflowStepSettings
          :key="selected.id"
          :step="selected"
          :label="label(selected)"
          :branches="parentBranches"
          :actions="actionOptions"
          @rename="selected.name = $event"
          @branch="changeBranch"
          @action="setCapability"
        />
      </fieldset>
      <AppButton
        variant="plain"
        v-if="usesPluginForm && sharedSourceSettings"
        type="button"
        class="device-action"
        :disabled="!!busy"
        @click="copySourceToWorkflow"
      >
        {{ $t('copySourceToWorkflow') }}
      </AppButton>
      <AppText
        variant="plain"
        v-if="
          selectedSource?.copyFrom && currentDefinition?.kind === 'file_logger'
        "
        class="text-xs text-slate-400"
      >
        {{ $t('copiedLoggerPathHint') }}
      </AppText>
      <SourceBuilder
        v-if="selected.kind === 'action' && currentDefinition"
        v-show="usesPluginForm"
        ref="sourceBuilder"
        :key="selectedSource?.copyFrom ? selected.id + '-copy' : selected.id"
        :device="selectedSource ? undefined : currentDevice"
        :kind="currentDefinition.kind"
        :initial-name="selectedSource?.name"
        :workflow-source="!!selectedSource"
        :copy-from="selectedSource?.copyFrom"
        :shared-source="sharedSourceSettings"
        :kind-name="currentDefinition.name"
        :kind-description="currentDefinition.description"
        :definition="currentDefinition"
        :workflow-output="stepOutput"
        :disabled="!!busy"
        embedded
        :action-fields="inputFields"
        :action-inputs="selected.inputs"
        :input-errors="stepInputErrors"
        :binding-choices="bindingChoices"
        :picked="picked"
        :binding-label="bindingLabel"
        :resolve-sample="pluginInputSample"
        :can-run="canTestStep"
        @input="setInput"
        @run="runSelectedStep()"
        @settings-pending="instanceSettingsPending = $event"
        @saved="sourceSaved"
      />
      <AppText
        variant="plain"
        as="h3"
        v-if="!usesPluginForm && !comparisonEditor && selected.kind !== 'merge'"
        class="workflow-step-pane-title"
      >
        {{ $t('stepParameters') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="recordingReading"
        class="text-xs text-slate-400"
      >
        {{ $t('recordCurrentReadingHint') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="hasGapOnPath"
        class="text-xs text-amber-200"
      >
        {{ $t('resolveWorkflowGaps') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="invalidFields.length"
        role="status"
        class="text-xs text-amber-200"
      >
        {{ $t('reviewInvalidWorkflowBindings') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="invalidMerges.has(selected.id)"
        class="text-xs text-amber-200"
      >
        {{ $t('reviewMergeBranches') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="pluginSettingsBlockRun"
        class="text-xs text-amber-200"
      >
        {{ $t('savePluginSettingsBeforeRunning') }}
      </AppText>
      <div v-if="selected.kind === 'if'" class="workflow-condition-type">
        <span class="text-xs font-medium text-slate-200">
          {{ $t('conditionType') }}
        </span>
        <AppSelect
          class="workflow-comparison-select"
          :label="$t('conditionType')"
          :model-value="selected.condition_mode || 'comparison'"
          :options="conditionModes"
          :disabled="!!busy"
          @update:model-value="setConditionMode($event as ConditionMode)"
        />
      </div>

      <fieldset
        class="min-w-0 space-y-4"
        :disabled="!!busy || sourceBuilder?.saving"
      >
        <template v-if="selected.kind === 'wait_event' || selected.kind === 'wait_form'">
          <div class="field-label">
            {{ $t('workflowWaitSource') }}
            <AppSelect
              :label="$t('workflowWaitSource')"
              :model-value="selected.kind"
              :options="[
                { value: 'wait_event', label: $t('deviceEvent') },
                { value: 'wait_form', label: $t('forms.waitSource'), disabled: !allowFormWait },
              ]"
              :disabled="!!busy"
              @update:model-value="setWaitSource"
            />
            <p v-if="!allowFormWait" class="mt-1 text-xs text-slate-400">
              {{ $t('forms.waitWorkflowOnly') }}
            </p>
          </div>
          <WorkflowFormLink
            v-if="waitFormLink && activeRun?.waiting?.step_id === selected.id"
            :path="waitFormLink"
            :label="$t('forms.inviteLink')"
          />
          <p v-else-if="selected.kind === 'wait_form'" class="text-sm text-slate-400">
            {{ $t('forms.waitLinkHint') }}
          </p>
          <template v-if="selected.kind === 'wait_event'">
            <div class="field-label">
              {{ $t('device') }}
              <AppSelect
                :label="$t('device')"
                :placeholder="$t('workflowChooseEventDevice')"
                :model-value="selected.device_id || ''"
                :options="waitDeviceOptions"
                :disabled="!!busy"
                required
                @update:model-value="setWaitDevice"
              />
            </div>
            <div class="field-label">
              {{ $t('event') }}
              <AppSelect
                :label="$t('event')"
                :placeholder="$t('chooseAnEvent')"
                :model-value="selected.capability || ''"
                :options="actionOptions"
                :disabled="!!busy || !selected.device_id"
                required
                @update:model-value="setWaitEvent"
              />
            </div>
          </template>
          <WorkflowFormPicker v-else :model-value="selected.inputs.form_id" @update:model-value="updateWaitForm" />
          <label class="flex items-center gap-2 text-sm">
            <AppCheckbox
              :model-value="selected.inputs.seconds === null"
              @update:model-value="toggleWaitTimeout($event === true)"
            />
            {{ $t('workflowNoTimeout') }}
          </label>
          <div v-if="selected.inputs.seconds !== null" class="space-y-1">
            <AppInput
              :label="$t('workflowEventTimeoutSeconds')"
              type="number"
              :value="selected.inputs.seconds ?? ''"
              :min="1"
              step="any"
              required
              @input="setInput('seconds', ($event.target as HTMLInputElement).valueAsNumber || undefined)"
            />
            <p class="text-xs text-slate-400">
              {{ $t('workflowEventTimeoutMinimum') }}
            </p>
          </div>
          <WorkflowEventTestSettings :step="selected" />
        </template>
        <template v-if="selected.kind === 'show'">
          <div
            class="field-label"
            @dragover="allowShownOutputDrop"
            @drop="dropShownOutput"
          >
            {{ $t('outputToShow') }}
            <AppSelect
              :label="$t('outputToShow')"
              :model-value="shownBinding ? bindingKey(shownBinding) : ''"
              :options="bindingChoices"
              :disabled="!bindingChoices.length"
              :placeholder="
                (shownBinding && bindingLabel(shownBinding)) ||
                $t('choosePreviousStepOutput')
              "
              @update:model-value="
                setInput(
                  'value',
                  bindingChoices.find((choice) => choice.value === $event)
                    ?.binding,
                )
              "
            />
            <AppText
              v-if="stepInputErrors.value"
              variant="plain"
              role="alert"
              class="text-xs text-rose-300"
            >
              {{ stepInputErrors.value }}
            </AppText>
          </div>
          <p class="text-xs text-slate-400">{{ $t('inspectPreviousStepOutput') }}</p>
        </template>
        <section
          v-if="comparisonEditor && !javascriptCondition"
          class="workflow-comparison-fields space-y-3"
          :aria-label="$t('inputs')"
        >
          <WorkflowValue
            v-if="sharedValueCondition && inputFields[0]"
            :key="selected.id"
            embedded
            compact
            :field="inputFields[0]"
            :model-value="selected.inputs.value"
            :choices="bindingChoices"
            :picked="picked"
            :binding-label="bindingLabel"
            :error="stepInputErrors.value"
            @update:model-value="setInput('value', $event)"
          />
          <WorkflowComparisonRow
            v-for="row in comparisonRows"
            :key="`${selected.id}-${row.right.name}`"
            :row="row"
            :inputs="selected.inputs"
            :rule-removable="(selected.rules?.length || 0) > 1"
            :choices="bindingChoices"
            :picked="picked"
            :binding-label="bindingLabel"
            :errors="stepInputErrors"
            :comparison-options="comparisonOptions"
            :case-removable="
              !!(
                row.case &&
                (selected.cases?.length || 0) > 1 &&
                !draft.steps.some(
                  (step) =>
                    step.after === selected?.id && step.route === row.case.id,
                )
              )
            "
            @case-name="row.case.name = $event"
            @invalidate="invalidate(selected.id)"
            @remove-case="removeCase"
            @remove-rule="removeRule"
            @input="setInput"
            @comparison="
              row.comparison.comparison = $event;
              invalidate(selected.id);
            "
          />
          <div
            v-if="groupedCondition || sharedValueCondition || caseCondition"
            class="flex flex-wrap items-center gap-x-3 gap-y-1"
          >
            <AppButton
              variant="plain"
              v-if="groupedCondition"
              type="button"
              class="workflow-button workflow-button-accent workflow-comparison-add"
              :disabled="(selected.rules?.length || 0) >= 20"
              @click="addRule"
            >
              <span aria-hidden="true">+</span>
              {{ $t('addRule') }}
            </AppButton>
            <template v-else>
              <AppButton
                variant="plain"
                type="button"
                class="workflow-button workflow-button-accent workflow-comparison-add"
                :disabled="(selected.cases?.length || 0) >= 20"
                @click="addCase"
              >
                <span aria-hidden="true">+</span>
                {{ $t('addCase') }}
              </AppButton>
              <AppText variant="plain" class="text-xs text-slate-400">
                {{ $t('theFirstMatchingCaseRunsIfNo') }}
              </AppText>
            </template>
          </div>
        </section>
        <section
          v-else-if="inputFields.length && !usesPluginForm && !['wait_event', 'wait_form'].includes(selected.kind)"
          class="space-y-2"
          :aria-label="$t('inputs')"
        >
          <AppText
            variant="plain"
            as="h4"
            v-if="!inspecting && selected.kind !== 'if'"
            class="text-sm font-semibold text-slate-100"
          >
            {{ $t('inputs') }}
          </AppText>
          <template
            v-for="field in inputFields"
            :key="`${selected.id}-${selected.capability}-${field.name}`"
          >
            <WorkflowInputRow
              :field="field"
              :model-value="selected.inputs[field.name]"
              :choices="field.literalOnly ? [] : bindingChoices"
              :picked="field.literalOnly ? null : picked"
              :binding-label="bindingLabel"
              :open="expandedFields.has(field.name)"
              :error="stepInputErrors[field.name]"
              :clear-label="
                ['action', 'call'].includes(selected.kind) &&
                field.required === false
                  ? $t('resetInput')
                  : undefined
              "
              :inherited="
                selected.kind === 'call'
                  ? JSON.stringify(field.default)
                  : undefined
              "
              :required="needsValue(field)"
              :removable="['fields', 'return'].includes(selected.kind)"
              @toggle="setInputExpanded(field.name, $event)"
              @update:model-value="setInput(field.name, $event)"
              @remove="removeField(field.name)"
            />
          </template>
          <AppText
            variant="plain"
            v-if="selected.kind === 'foreach'"
            class="text-xs text-slate-400"
          >
            <i18n-t scope="global" keypath="loopBranchHint">
              <template #each>
                <strong>{{ $t('forEveryItem') }}</strong>
              </template>
              <template #next>
                <strong>{{ $t('afterTheLoop') }}</strong>
              </template>
            </i18n-t>
          </AppText>
        </section>
        <AppText
          variant="plain"
          v-else-if="
            ['action', 'call'].includes(selected.kind) &&
            !currentDefinition &&
            capability(selected)
          "
          class="text-sm text-slate-400"
        >
          {{ $t('thisActionHasNoInputs') }}
        </AppText>
        <div v-if="scriptedStep" class="space-y-2">
          <AppText variant="plain" as="h4" class="text-sm font-semibold">
            {{
              transformStep
                ? $t('javascriptTransform')
                : $t('javascriptCondition')
            }}
          </AppText>
          <AppText
            variant="plain"
            v-if="conditionBinding && conditionSource"
            class="break-words text-xs text-emerald-200"
          >
            {{ $t('passing') }} {{ inputSourceLabel(conditionSource) }} ·
            {{ pathLabel(conditionBinding.$ref.path) || $t('wholeOutput') }}
            {{ $t('as') }}
            <code>data</code>
            <span v-if="conditionValueType">({{ conditionValueType }})</span>
            .
          </AppText>
          <JsCodeEditor
            :model-value="selected.condition_js || ''"
            :label="
              transformStep
                ? $t('javascriptTransform')
                : $t('javascriptCondition')
            "
            described-by="condition-help"
            :max-length="20000"
            :placeholder="
              transformStep
                ? 'function transform(data) {\n  return data;\n}'
                : 'function condition(data) {\n  return data?.items?.some(item => item.active) ?? false;\n}'
            "
            @update:model-value="
              selected.condition_js = $event;
              invalidate(selected.id);
            "
          />
          <AppText
            variant="plain"
            v-if="transformStep"
            id="condition-help"
            class="text-xs text-slate-400"
          >
            <i18n-t scope="global" keypath="transformCodeHint">
              <template #transform><code>transform(data)</code></template>
              <template #result><code>result.value</code></template>
            </i18n-t>
          </AppText>
          <AppText
            variant="plain"
            v-else
            id="condition-help"
            class="text-xs text-slate-400"
          >
            <i18n-t scope="global" keypath="conditionCodeHint">
              <template #condition>
                <code>function condition(data)</code>
              </template>
              <template #true><code>true</code></template>
              <template #false><code>false</code></template>
              <template #object>
                <strong>{{ $t('buildObject') }}</strong>
              </template>
              <template #data><code>data</code></template>
            </i18n-t>
          </AppText>
          <AppText
            variant="plain"
            v-if="conditionMissingSources.length"
            class="text-xs text-slate-400"
          >
            {{ $t('thisStepNeedsOutputFrom') }}
            {{ conditionMissingSources.map(inputSourceLabel).join(', ') }}.
          </AppText>
        </div>
        <div
          v-if="['fields', 'return'].includes(selected.kind)"
          class="flex gap-2"
        >
          <AppInput
            variant="plain"
            v-model="fieldName"
            :aria-label="$t('newOutputFieldName')"
            class="field-control"
            :placeholder="$t('fieldName')"
            @keydown.enter.prevent="addField"
          />
          <AppButton
            variant="plain"
            type="button"
            class="device-action whitespace-nowrap"
            @click="addField"
          >
            {{ $t('addField') }}
          </AppButton>
        </div>
      </fieldset>
    </section>
  </template>
</template>
