<script setup lang="ts">
const {
  store,
  sources,
  selectedDeviceId,
  selectedPort,
  hours,
  history,
  error,
  loading,
  changing,
  selected,
  showChart,
  selectedKey,
  running,
  latest,
  recent,
  changePage,
  backToLatest,
  canLoadNewer,
  latestPreview,
  recordingStatus,
  olderPage,
  visiblePage,
  emptyHistoryMessage,
  savedInterval,
  intervalSeconds,
  validInterval,
  pollingPlaceholder,
  timeRanges,
  date,
  sampleDate,
  pageSpan,
  value,
  refresh,
  setRecording,
  deleteReadings,
  selectSource,
  expandedSampleId,
} = useOutputHistory();
const fitReadings = ref(true);
const runningOpen = ref(false);
const listHeading = ref<HTMLElement>();
const sourceOptions = computed(() => sources.value.map(({ id, name }) => ({ value: id, label: name })));
const pagerProps = computed(() => ({
  older: !!visiblePage.value?.has_older,
  newer: canLoadNewer.value,
  browsing: !!olderPage.value,
  busy: changing.value || loading.value,
}));

async function navigateReadings(direction: 'older' | 'newer' | 'latest') {
  if (direction === 'latest') backToLatest();
  else if (!await changePage(direction)) return;
  await nextTick();
  listHeading.value?.focus();
  listHeading.value?.scrollIntoView({ block: 'nearest' });
}
</script>

<template>
  <div class="space-y-5">
    <AppText v-if="!sources.length" class="panel">
      {{ $t('historyNoOutputs') }}
    </AppText>
    <div
      v-else
      class="grid grid-cols-1 items-start gap-5 lg:grid-cols-[minmax(14rem,1fr)_minmax(0,2.4fr)]"
    >
      <aside class="space-y-4">
        <div class="hidden lg:block">
          <AppCard class="panel">
            <AppText as="h2" variant="heading" class="text-lg font-semibold">
              {{ $t('historySources') }}
            </AppText>
            <ul class="max-h-72 space-y-1 overflow-y-auto p-1">
              <li v-for="source in sources" :key="source.id">
                <AppButton
                  type="button"
                  class="source-choice break-words font-medium"
                  :aria-pressed="selectedDeviceId === source.id"
                  :disabled="changing"
                  @click="selectSource(source.id)"
                >
                  {{ source.name }}
                </AppButton>
              </li>
            </ul>
          </AppCard>
        </div>
        <div class="panel running-panel">
          <h2 class="hidden text-lg font-semibold lg:block">{{ $t('historyRunning') }}</h2>
          <div class="lg:hidden">
            <AppButton
              class="history-control"
              :aria-expanded="runningOpen"
              aria-controls="running-outputs"
              @click="runningOpen = !runningOpen"
            >
              {{ store.recordingsError || !store.recordings ? $t('historyRunning') : $t('historyRunningCount', running.length) }}
              <span aria-hidden="true">{{ runningOpen ? '▴' : '▾' }}</span>
            </AppButton>
          </div>
          <div id="running-outputs" :class="runningOpen ? 'block' : 'hidden lg:block'">
            <ul
              v-if="running.length"
              class="max-h-72 space-y-1 overflow-y-auto p-1"
            >
              <li v-for="item in running" :key="item.key">
                <AppButton
                  type="button"
                  class="source-choice"
                  :aria-pressed="selectedKey === item.key"
                  :disabled="changing"
                  @click="selectSource(item.source.id, item.port.value); runningOpen = false"
                >
                  <span class="block break-words font-medium">
                    {{ item.source.name }}
                  </span>
                  <span class="history-muted block break-words text-sm">
                    {{ item.port.label }}
                  </span>
                </AppButton>
              </li>
            </ul>
            <AppText v-if="store.recordingsError" role="alert">
              {{ $t('historyUnavailable') }}
            </AppText>
            <AppText v-else-if="!running.length" class="history-muted">
              {{ $t(store.recordings ? 'historyNoneRunning' : 'historyLoading') }}
            </AppText>
          </div>
        </div>
      </aside>

      <AppCard
        v-if="selected"
        class="panel min-w-0 grid-cols-1 [--app-gap:.75rem] lg:[--app-gap:1.25rem]"
        :aria-busy="loading || changing"
      >
        <div class="grid min-w-0 grid-cols-2 items-end gap-3">
          <div class="min-w-0">
            <h2 class="hidden break-words text-xl font-semibold lg:block">{{ selected.name }}</h2>
            <div class="lg:hidden">
              <span class="history-muted text-xs">{{ $t('historySource') }}</span>
              <AppSelect
                :model-value="selectedDeviceId"
                :label="$t('historySource')"
                :options="sourceOptions"
                :disabled="changing"
                @update:model-value="selectSource($event)"
              />
            </div>
          </div>
          <div class="min-w-0">
            <span class="history-muted text-xs">{{ $t('historyOutput') }}</span>
            <AppSelect v-model="selectedPort" :label="$t('historyOutput')" :options="selected.ports" :disabled="changing" />
          </div>
        </div>
        <div class="flex flex-wrap items-end justify-between gap-3 border-y border-current/10 py-3">
          <div v-if="latest" class="min-w-0 flex-1 basis-36">
            <span class="history-muted text-xs">{{ $t('historyLatest') }}</span>
            <strong class="block wrap-anywhere text-xl tabular-nums">
              {{ latestPreview }} {{ latest.unit || history?.unit }}
            </strong>
            <time class="history-muted block text-xs" :datetime="new Date(latest.at * 1000).toISOString()">
              {{ sampleDate(latest) }}
            </time>
          </div>
          <div class="min-w-0">
            <span class="history-muted text-xs">{{ $t('historyRange') }}</span>
            <AppSelect
              :model-value="String(hours)" :label="$t('historyRange')" :options="timeRanges"
              :disabled="changing" @update:model-value="hours = Number($event)"
            />
          </div>
        </div>

        <AppText v-if="error" role="alert">{{ error }}</AppText>
        <AppText v-if="loading && !history" role="status" class="history-muted">
          {{ $t('historyLoading') }}
        </AppText>
        <HistoryChart
          v-if="history && latest && showChart"
          v-model:fit-readings="fitReadings"
          :history="history"
          :sample-date="sampleDate"
          :format-value="value"
        />
        <AppText v-else-if="history && !latest" class="history-muted">
          {{ $t(emptyHistoryMessage) }}
        </AppText>
        <div
          v-if="history"
          class="flex flex-wrap items-center gap-x-6 gap-y-3 rounded-lg border border-current/10 p-3"
        >
          <p class="history-muted text-xs font-medium" role="status">
            <span
              class="me-1 inline-block size-2 rounded-full"
              :class="history.enabled ? 'bg-emerald-500' : 'bg-current opacity-40'"
              aria-hidden="true"
            />
            {{ recordingStatus }}
          </p>
          <div class="ms-auto flex min-w-0 max-w-full flex-wrap items-end justify-end gap-3">
            <AppForm
              v-if="history.mode === 'sampled'"
              class="history-interval-form w-96 max-w-full"
              @submit.prevent="setRecording(history.enabled, true)"
            >
              <div class="flex flex-wrap items-center justify-end gap-2">
                <div class="flex min-w-0 flex-1 basis-64 items-center gap-2">
                  <label for="recording-interval" class="history-muted shrink-0 text-xs font-medium whitespace-nowrap">
                    {{ $t('historyInterval') }}
                  </label>
                  <AppInput
                    id="recording-interval"
                    v-model.number="intervalSeconds"
                    type="number"
                    min="1"
                    max="3600"
                    step="1"
                    :placeholder="pollingPlaceholder"
                    :required="!history.polling_interval_ms"
                    :title="pollingPlaceholder ? $t('historyPollingHint') : undefined"
                    class="history-control min-w-0 flex-1"
                    :disabled="changing || loading"
                    :aria-invalid="!validInterval"
                    :aria-describedby="validInterval ? undefined : 'recording-interval-error'"
                  />
                </div>
                <AppButton
                  type="submit"
                  class="history-control"
                  :disabled="changing || loading || !validInterval || intervalSeconds === savedInterval"
                >
                  {{ $t('save') }}
                </AppButton>
              </div>
              <p v-if="!validInterval" id="recording-interval-error" class="history-muted text-xs" role="status">
                {{ $t('historyIntervalInvalid') }}
              </p>
            </AppForm>
            <div class="flex shrink-0 gap-2 *:size-11">
              <AppIconButton
                :icon="history.enabled ? 'stop' : 'record'"
                :label="$t(history.enabled ? 'stopRecording' : 'startRecording')"
                :variant="history.enabled ? 'neutral' : 'primary'"
                :disabled="changing || loading"
                @click="setRecording(!history.enabled, false)"
              />
              <AppIconButton
                icon="refresh"
                :label="$t('refresh')"
                :disabled="changing || loading"
                @click="refresh()"
              />
              <AppIconButton
                icon="trash"
                variant="danger"
                :label="$t('historyDeleteReadings')"
                :disabled="changing || loading"
                @click="deleteReadings"
              />
            </div>
          </div>
        </div>
        <details
          v-if="history && latest"
          :key="selectedKey"
          :open="!showChart"
          class="min-w-0 rounded-lg border border-current/10 px-3"
        >
          <summary ref="listHeading" class="cursor-pointer py-3 font-medium">
            {{ $t('historyRecentSamples') }}
            <span class="history-muted ms-2 text-sm">
              {{ $t('historyPageCount', recent.length) }}
            </span>
          </summary>
          <p v-if="pageSpan" class="history-muted text-sm tabular-nums">
            {{ pageSpan }}
          </p>
          <HistoryReadingPager
            v-if="visiblePage?.has_older || olderPage"
            v-bind="pagerProps" @navigate="navigateReadings"
          />
          <ul class="divide-y divide-current/10 border-t border-current/10">
            <HistorySampleRow
              v-for="(sample, index) in recent"
              :key="sample.id"
              :sample="sample"
              :latest="!olderPage && index === 0"
              :date="sampleDate(sample)"
              :unit="history.unit"
              :expanded="expandedSampleId === sample.id"
              @toggle="
                expandedSampleId =
                  expandedSampleId === sample.id ? undefined : sample.id
              "
            />
          </ul>
          <HistoryReadingPager
            v-if="visiblePage?.has_older || olderPage"
            v-bind="pagerProps" @navigate="navigateReadings"
          />
        </details>
        <span v-if="history" class="history-muted text-xs">
          {{ $t('historyLastChecked', { time: date(history.end) }) }}
        </span>
      </AppCard>
    </div>
  </div>
</template>

<style scoped>
@media (width < 64rem) {
  .running-panel {
    padding: 0;
    border: 0;
    background: transparent;
    box-shadow: none;
  }
}

:deep(.history-muted) {
  color: var(--label-ink);
}
.source-choice,
:deep(.history-control) {
  border: 1px solid rgb(var(--overlay-rgb) / 0.16);
  border-radius: 0.65rem;
  background: var(--color-control);
  padding: 0.55rem 0.75rem;
  color: var(--page-ink);
}
.source-choice {
  display: block;
  width: 100%;
  text-align: start;
}
.source-choice[aria-pressed='true'],
.source-choice:hover,
:deep(.history-control:hover) {
  border-color: var(--brand);
  background: rgb(var(--brand-rgb) / 0.12);
}
.source-choice[aria-pressed='true'] {
  box-shadow: inset 3px 0 var(--brand);
}
button:not(:disabled) {
  cursor: pointer;
}
button:disabled,
input:disabled {
  cursor: not-allowed;
  opacity: 0.65;
}
.history-interval-form {
  gap: 0.25rem;
}
:deep(input.history-control) {
  margin-top: 0;
}
:deep(.history-control) {
  min-height: 2.7rem;
  font-size: 0.875rem;
}
:deep(.history-inspect) {
  padding: 0.35rem 0.65rem;
  font-size: 0.75rem;
}
:deep(.history-result-body) {
  color: var(--page-ink);
}
</style>
