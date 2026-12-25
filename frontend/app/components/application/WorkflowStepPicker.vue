<script setup lang="ts">
const {
  draft,
  current,
  pickerOpen,
  triggerSourceToCreate,
  stage,
  pickerCategory,
  backToPickerCategories,
  dismissWorkflowDialog,
  addAt,
  choosingTrigger,
  triggerChoiceLabel,
  stepMap,
  label,
  busy,
  review,
  trigger,
  pickerSearch,
  triggerGroups,
  triggerChoice,
  selectTriggerDevice,
  matchingReadingSourceTypes,
  workflowIcon,
  triggerDevices,
  triggerName,
  triggerEvents,
  triggerEvent,
  sampledReading,
  selectedEvent,
  triggerSettings,
  setScheduleMode,
  scheduleAmount,
  scheduleUnits,
  scheduleUnit,
  weekdays,
  thresholdSourceTypes,
  thresholdDevice,
  thresholdDevices,
  sourceScopeLabel,
  thresholdPorts,
  selectedThresholdPort,
  thresholdInterface,
  continuousThresholdInterval,
  webhookTrigger,
  webhookDetailsOpen,
  chosenTriggerSource,
  isSharedSource,
  copyTriggerSource,
  triggerSourceChanged,
  triggerChoiceReady,
  triggerConsumers,
  triggerReady,
  manualTrigger,
  subworkflowDefaultsText,
  triggerChanged,
  showSampleEditor,
  specialTriggerSet,
  applyTrigger,
  pickerCategoryId,
  addBranches,
  newRoute,
  insertStep,
  visiblePickerSections,
  openPickerCategory,
  pickerHeading,
  pickerInput,
} = useWorkflowEditorContext();
const {
  openEdit: editThresholdInterface,
  deviceModalOpen: hardwareDialogOpen,
} = useHardwareEditor({ followRoute: false });
</script>

<template>
  <template v-if="draft && current">
    <Teleport to="body">
      <Transition
        name="menu"
        @before-leave="(element) => element.setAttribute('inert', '')"
      >
        <aside
          v-if="pickerOpen"
          class="workflow-picker"
          data-select-overlay
          aria-labelledby="workflow-picker-title"
          :inert="!!triggerSourceToCreate || hardwareDialogOpen"
          @keydown.esc.stop="
            stage === 'pick' && pickerCategory
              ? backToPickerCategories()
              : dismissWorkflowDialog()
          "
        >
          <header class="workflow-picker-header">
            <div class="min-w-0">
              <AppText
                variant="plain"
                as="h2"
                id="workflow-picker-title"
                ref="pickerHeading"
                tabindex="-1"
                class="text-base font-semibold"
              >
                {{
                  stage === 'pick'
                    ? pickerCategory?.title ||
                      $t(
                        addAt?.gap
                          ? 'replaceWorkflowStep'
                          : addAt?.before
                            ? 'insertStep'
                            : 'addStep',
                      )
                    : choosingTrigger
                      ? $t('chooseATrigger')
                      : triggerChoiceLabel
                }}
              </AppText>
              <AppText
                variant="plain"
                v-if="stage === 'pick' && stepMap.get(addAt?.parent || '')"
                class="mt-1 break-words text-xs text-slate-400"
              >
                {{ $t('runsAfter') }} {{ label(stepMap.get(addAt!.parent)!) }}
              </AppText>
            </div>
            <AppButton
              variant="plain"
              type="button"
              class="workflow-secondary px-2 text-xl leading-none"
              :aria-label="$t('close')"
              :disabled="!!busy"
              @click="review"
            >
              ×
            </AppButton>
          </header>
          <template v-if="stage === 'trigger' && trigger">
            <div
              :key="choosingTrigger ? 'trigger-list' : 'trigger-settings'"
              class="workflow-picker-content"
            >
              <fieldset
                v-if="choosingTrigger"
                class="min-w-0 space-y-4"
                :disabled="!!busy"
              >
                <AppInput
                  variant="plain"
                  ref="pickerInput"
                  v-model="pickerSearch"
                  type="search"
                  class="field-control"
                  :aria-label="$t('searchTriggers')"
                  :placeholder="$t('searchTriggers')"
                />
                <WorkflowTriggerGroup
                  v-for="group in triggerGroups"
                  :key="group.title"
                  :group="group"
                  :choice="triggerChoice"
                  @select="selectTriggerDevice"
                />
                <section v-if="matchingReadingSourceTypes.length">
                  <AppText
                    variant="plain"
                    as="h3"
                    class="mb-1 text-xs font-semibold text-slate-400"
                  >
                    {{ $t('createSourceForWorkflow') }}
                  </AppText>
                  <div class="workflow-picker-options">
                    <AppButton
                      variant="plain"
                      v-for="source in matchingReadingSourceTypes"
                      :key="source.kind"
                      type="button"
                      class="workflow-picker-row"
                      aria-haspopup="dialog"
                      @click="triggerSourceToCreate = source"
                    >
                      <span class="workflow-picker-icon" aria-hidden="true">
                        {{ workflowIcon('trigger', undefined, source.icon) }}
                      </span>
                      <span class="min-w-0 flex-1 break-words">
                        {{ $t('newTriggerSource', [source.name]) }}
                        <small class="block text-slate-400">
                          {{ $t('runsOnEachReading') }}
                        </small>
                      </span>
                      <span aria-hidden="true">+</span>
                    </AppButton>
                  </div>
                </section>
                <AppText
                  variant="plain"
                  v-if="
                    !triggerGroups.length && !matchingReadingSourceTypes.length
                  "
                  class="text-sm text-slate-400"
                >
                  {{ $t('noMatchingSteps') }}
                </AppText>
                <NuxtLink
                  v-if="!triggerDevices.length && !pickerSearch"
                  to="/hardware"
                  class="workflow-secondary"
                >
                  {{ $t('addADevice') }}
                </NuxtLink>
              </fieldset>
              <fieldset v-else class="min-w-0 space-y-4" :disabled="!!busy">
                <AppText variant="plain" as="label" class="field-label">
                  {{ $t('stepName') }}
                  <AppInput
                    variant="plain"
                    v-model="triggerName"
                    maxlength="100"
                    class="field-control"
                    :placeholder="triggerChoiceLabel"
                  />
                </AppText>
                <div v-if="triggerEvents.length" class="field-label">
                  {{ $t('event') }}
                  <AppSelect
                    :label="$t('event')"
                    :placeholder="$t('chooseAnEvent')"
                    v-model="triggerEvent"
                    :options="
                      triggerEvents.map((choice) => ({
                        value: choice.name,
                        label:
                          choice.name === sampledReading
                            ? $t('readingReceived')
                            : choice.label,
                      }))
                    "
                  />
                </div>
                <AppText
                  variant="plain"
                  v-if="selectedEvent?.payload?.length"
                  class="text-xs text-slate-400"
                >
                  {{
                    $t('eventFields', [
                      selectedEvent.payload
                        .map((field) => field.label || field.name)
                        .join(', '),
                    ])
                  }}
                </AppText>
                <template v-if="triggerChoice === '__subworkflow'">
                  <AppText variant="plain" as="label" class="field-label">
                    {{ $t('subworkflowInputs') }}
                    <AppTextarea
                      variant="plain"
                      v-model="subworkflowDefaultsText"
                      rows="6"
                      class="field-control font-mono"
                    />
                  </AppText>
                  <AppText variant="plain" class="text-xs text-slate-400">
                    {{ $t('subworkflowInputsHint') }}
                  </AppText>
                </template>
                <template v-else-if="triggerChoice === '__schedule'">
                  <div class="field-label">
                    {{ $t('scheduleFrequency') }}
                    <AppSelect
                      :model-value="triggerSettings.mode"
                      :label="$t('scheduleFrequency')"
                      :options="[
                        { value: 'interval', label: $t('repeatAtInterval') },
                        { value: 'daily', label: $t('dailyAt') },
                        { value: 'weekly', label: $t('weeklyAt') },
                        { value: 'monthly', label: $t('monthlyAt') },
                      ]"
                      @update:model-value="setScheduleMode"
                    />
                  </div>
                  <div
                    v-if="triggerSettings.mode === 'interval'"
                    class="grid grid-cols-2 gap-3"
                  >
                    <AppText variant="plain" as="label" class="field-label">
                      {{ $t('every') }}
                      <AppInput
                        variant="plain"
                        :value="scheduleAmount"
                        type="number"
                        min="1"
                        :max="scheduleUnits[scheduleUnit]"
                        step="1"
                        class="field-control"
                        @input="
                          triggerSettings.amount = (
                            $event.target as HTMLInputElement
                          ).valueAsNumber
                        "
                      />
                    </AppText>
                    <div class="field-label">
                      {{ $t('intervalUnit') }}
                      <AppSelect
                        :model-value="scheduleUnit"
                        @update:model-value="triggerSettings.unit = $event"
                        :label="$t('intervalUnit')"
                        :options="
                          Object.keys(scheduleUnits).map((value) => ({
                            value,
                            label: $t('intervalUnit_' + value),
                          }))
                        "
                      />
                    </div>
                  </div>
                  <template v-else>
                    <div
                      v-if="triggerSettings.mode === 'weekly'"
                      class="field-label"
                    >
                      {{ $t('scheduleWeekday') }}
                      <AppSelect
                        :model-value="String(triggerSettings.weekday)"
                        :label="$t('scheduleWeekday')"
                        :options="weekdays"
                        @update:model-value="
                          triggerSettings.weekday = Number($event)
                        "
                      />
                    </div>
                    <div
                      v-if="triggerSettings.mode === 'monthly'"
                      class="space-y-2"
                    >
                      <AppText variant="plain" as="label" class="field-label">
                        {{ $t('scheduleMonthDay') }}
                        <AppInput
                          variant="plain"
                          v-model.number="triggerSettings.day"
                          type="number"
                          min="1"
                          max="31"
                          step="1"
                          class="field-control"
                        />
                      </AppText>
                      <AppText
                        variant="plain"
                        v-if="triggerSettings.day > 28"
                        class="text-xs text-slate-400"
                      >
                        {{ $t('scheduleSkipsShortMonths') }}
                      </AppText>
                    </div>
                    <AppText variant="plain" as="label" class="field-label">
                      {{ $t('localTime') }}
                      <AppInput
                        variant="plain"
                        v-model="triggerSettings.at"
                        type="time"
                        class="field-control"
                      />
                    </AppText>
                    <AppText variant="plain" as="label" class="field-label">
                      {{ $t('scheduleTimezone') }}
                      <AppInput
                        variant="plain"
                        v-model.trim="triggerSettings.timezone"
                        placeholder="Europe/Berlin"
                        class="field-control"
                      />
                    </AppText>
                  </template>
                </template>
                <template v-else-if="triggerChoice === '__threshold'">
                  <AppSelect
                    v-if="thresholdSourceTypes.length"
                    :model-value="''"
                    :label="$t('createSourceForWorkflow')"
                    :placeholder="$t('createSourceForWorkflow')"
                    :options="
                      thresholdSourceTypes.map((source) => ({
                        value: source.kind,
                        label: source.name,
                      }))
                    "
                    @update:model-value="
                      triggerSourceToCreate = thresholdSourceTypes.find(
                        (source) => source.kind === $event,
                      )
                    "
                  />
                  <div class="grid gap-3 sm:grid-cols-2">
                    <div
                      class="field-label"
                      :class="!thresholdPorts.length && 'sm:col-span-2'"
                    >
                      {{ $t('device') }}
                      <AppSelect
                        :label="$t('device')"
                        :model-value="thresholdDevice"
                        :options="
                          thresholdDevices.map((device) => ({
                            value: device.id,
                            label: [device.name, sourceScopeLabel(device)]
                              .filter(Boolean)
                              .join(' · '),
                          }))
                        "
                        @update:model-value="
                          thresholdDevice = $event;
                          triggerSettings.port = '';
                        "
                      />
                    </div>
                    <div v-if="thresholdPorts.length" class="field-label">
                      {{ $t('numericPort') }}
                      <AppSelect
                        v-model="triggerSettings.port"
                        :label="$t('numericPort')"
                        :options="
                          thresholdPorts.map((port) => ({
                            value: port.name,
                            label: port.label || port.name,
                          }))
                        "
                      />
                    </div>
                    <div
                      v-if="thresholdInterface"
                      class="space-y-2 sm:col-span-2"
                    >
                      <AppText
                        variant="plain"
                        v-if="!thresholdPorts.length"
                        class="text-xs text-slate-400"
                      >
                        {{ $t('thresholdInterfaceNeedsAnalogInputs') }}
                      </AppText>
                      <AppButton
                        variant="plain"
                        type="button"
                        class="device-action"
                        aria-haspopup="dialog"
                        @click="editThresholdInterface(thresholdInterface)"
                      >
                        {{ $t('configureAnalogInputs') }}
                      </AppButton>
                    </div>
                    <template v-if="selectedThresholdPort">
                      <AppText
                        v-if="
                          selectedThresholdPort.min !== undefined &&
                          selectedThresholdPort.max !== undefined
                        "
                        variant="plain"
                        class="text-xs text-slate-400 sm:col-span-2"
                      >
                        {{
                          $t('thresholdPortRange', {
                            min: selectedThresholdPort.min,
                            max: selectedThresholdPort.max,
                          })
                        }}
                      </AppText>
                      <div class="field-label">
                        {{ $t('thresholdTrigger') }}
                        <AppSelect
                          v-model="triggerSettings.direction"
                          :label="$t('thresholdTrigger')"
                          :options="[
                            { value: 'above', label: $t('crossesAbove') },
                            { value: 'below', label: $t('crossesBelow') },
                          ]"
                        />
                      </div>
                      <AppText variant="plain" as="label" class="field-label">
                        {{ $t('thresholdValue') }}
                        <AppInput
                          variant="plain"
                          v-model.number="triggerSettings.value"
                          type="number"
                          step="any"
                          class="field-control"
                        />
                      </AppText>
                      <AppText variant="plain" as="label" class="field-label">
                        {{ $t('thresholdReset') }}
                        <AppInput
                          variant="plain"
                          v-model.number="triggerSettings.reset"
                          type="number"
                          step="any"
                          class="field-control"
                        />
                      </AppText>
                      <AppText
                        v-if="continuousThresholdInterval !== undefined"
                        variant="plain"
                        class="text-xs text-slate-400 sm:col-span-2"
                      >
                        {{
                          $t('thresholdContinuousSampling', {
                            seconds: $n(continuousThresholdInterval),
                          })
                        }}
                      </AppText>
                      <AppText
                        v-else
                        variant="plain"
                        as="label"
                        class="field-label"
                      >
                        {{ $t('thresholdSampleInterval') }}
                        <AppInput
                          variant="plain"
                          :value="triggerSettings.sample_seconds ?? 1"
                          @input="
                            triggerSettings.sample_seconds = (
                              $event.target as HTMLInputElement
                            ).valueAsNumber
                          "
                          class="field-control"
                          type="number"
                          min="1"
                          max="3600"
                        />
                      </AppText>
                      <AppText variant="plain" as="label" class="field-label">
                        {{ $t('thresholdDuration') }}
                        <AppInput
                          variant="plain"
                          v-model.number="triggerSettings.seconds"
                          type="number"
                          min="0"
                          max="86400"
                          step="any"
                          class="field-control"
                        />
                      </AppText>
                    </template>
                  </div>
                </template>
                <template v-else-if="triggerChoice === '__mqtt_message'">
                  <AppText variant="plain" as="label" class="field-label">
                    {{ $t('mqttTopic') }}
                    <AppInput
                      variant="plain"
                      v-model.trim="triggerSettings.topic"
                      maxlength="512"
                      class="field-control"
                    />
                  </AppText>
                  <AppText
                    variant="plain"
                    as="label"
                    class="flex gap-2 text-sm"
                  >
                    <AppCheckbox
                      v-model="triggerSettings.retained"
                      type="checkbox"
                    />
                    {{ $t('mqttRetained') }}
                  </AppText>
                </template>
                <AppButton
                  variant="plain"
                  v-else-if="triggerChoice === webhookTrigger"
                  type="button"
                  class="device-action"
                  aria-haspopup="dialog"
                  @click="webhookDetailsOpen = true"
                >
                  {{ $t('webhookConnection') }}
                </AppButton>
                <AppText
                  variant="plain"
                  v-else-if="triggerChoice === 'manual'"
                  class="text-sm text-slate-400"
                >
                  {{ $t('useRunNowAfterPublishingTheWorkflow') }}
                </AppText>
                <AppButton
                  variant="plain"
                  v-if="
                    chosenTriggerSource && isSharedSource(chosenTriggerSource)
                  "
                  type="button"
                  class="device-action"
                  aria-haspopup="dialog"
                  @click="copyTriggerSource"
                >
                  {{ $t('copySourceToWorkflow') }}
                </AppButton>
                <AppText
                  variant="plain"
                  v-if="
                    triggerSourceChanged &&
                    triggerChoiceReady &&
                    triggerConsumers.length
                  "
                  class="text-sm text-amber-200"
                >
                  {{
                    triggerChoice === 'manual'
                      ? $t('manualRunsProvideAnEmptyTriggerPayload')
                      : $t('theNewEventMayProvideDifferentFields')
                  }}
                  {{ $t('reviewTheTriggerInputsUsedBy') }}
                  {{ triggerConsumers.map(label).join(', ') }}.
                </AppText>
              </fieldset>
            </div>
            <div
              v-if="choosingTrigger && triggerChoiceLabel"
              class="workflow-stage-footer workflow-picker-footer"
            >
              <AppButton
                variant="plain"
                type="button"
                class="workflow-button"
                :disabled="!!busy"
                @click="choosingTrigger = false"
              >
                {{ $t('back') }}
              </AppButton>
            </div>
            <div
              v-else-if="!choosingTrigger"
              class="workflow-stage-footer workflow-picker-footer"
            >
              <AppButton
                variant="plain"
                type="button"
                class="workflow-button"
                :disabled="!!busy"
                @click="
                  pickerSearch = '';
                  choosingTrigger = true;
                "
              >
                {{ $t('changeTrigger') }}
              </AppButton>
              <AppButton
                variant="plain"
                v-if="triggerReady && !manualTrigger && !triggerChanged"
                type="button"
                class="workflow-button"
                :disabled="!!busy"
                @click="
                  stage = 'sample';
                  showSampleEditor = specialTriggerSet;
                "
              >
                {{ $t('editTriggerSample') }}
              </AppButton>
              <AppButton
                variant="plain"
                type="button"
                class="workflow-primary"
                :disabled="!triggerChoiceReady || !!busy"
                @click="applyTrigger()"
              >
                {{
                  !trigger.capability
                    ? $t('addTrigger')
                    : triggerSourceChanged
                      ? $t('replaceTrigger')
                      : triggerChanged
                        ? $t('applyTriggerSettings')
                        : $t('done')
                }}
              </AppButton>
            </div>
          </template>

          <div
            v-else-if="addAt"
            :key="pickerCategoryId"
            class="workflow-picker-content space-y-4"
          >
            <AppButton
              variant="plain"
              v-if="pickerCategory"
              type="button"
              class="workflow-secondary"
              @click="backToPickerCategories"
            >
              <span aria-hidden="true">←</span>
              {{ $t('back') }}
            </AppButton>
            <AppInput
              variant="plain"
              ref="pickerInput"
              v-model="pickerSearch"
              type="search"
              class="field-control"
              :aria-label="$t('searchSteps')"
              :placeholder="$t('searchSteps')"
            />
            <div
              v-if="addBranches.length && !addAt.before && !addAt.gap"
              class="field-label"
            >
              {{ $t('branch') }}
              <AppSelect
                :label="$t('branch')"
                :model-value="newRoute"
                :options="addBranches"
                @update:model-value="newRoute = $event as Route"
              />
            </div>
            <template v-if="pickerCategory">
              <div v-if="pickerCategory.groups.length" class="space-y-2">
                <WorkflowStepPickerGroup
                  v-for="group in pickerCategory.groups"
                  :key="group.id"
                  :group="group"
                  :search="pickerSearch"
                  :busy="!!busy"
                  @select="insertStep"
                />
              </div>
              <AppText variant="plain" v-else class="text-sm text-slate-400">
                {{
                  $t(
                    pickerSearch.trim()
                      ? 'noMatchingSteps'
                      : 'noStepsInCategory',
                  )
                }}
              </AppText>
            </template>
            <div
              v-else-if="visiblePickerSections.length"
              class="workflow-picker-options"
            >
              <AppButton
                variant="plain"
                v-for="section in visiblePickerSections"
                :id="`step-picker-category-${section.id}`"
                :key="section.id"
                type="button"
                class="workflow-picker-row"
                :disabled="!!busy"
                @click="openPickerCategory(section.id)"
              >
                <span class="workflow-picker-chevron" aria-hidden="true"></span>
                <span class="min-w-0 flex-1 break-words">
                  {{ section.title }}
                </span>
              </AppButton>
            </div>
            <AppText variant="plain" v-else class="text-sm text-slate-400">
              {{ $t('noMatchingSteps') }}
            </AppText>
          </div>
        </aside>
      </Transition>
    </Teleport>
    <HardwareDeviceDialog />
  </template>
</template>
