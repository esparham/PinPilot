<script setup lang="ts">
const {
  store, sensors, selectedDeviceId, selectedPort, hours, history,
  error, loading, changing, selected, showChart, selectedKey,
  running, latest, recent, emptyHistoryMessage, savedInterval, intervalSeconds,
  validInterval, pollingPlaceholder, timeRanges, date, sampleDate, value,
  refresh, setRecording, deleteReadings, selectSensor, expandedSampleId
} = useSensorHistory()
const fitReadings = ref(true)
</script>

<template>
  <div class="space-y-5">
    <AppText v-if="!sensors.length" class="panel">{{ $t('historyNoOutputs') }}</AppText>
    <div v-else class="grid items-start gap-5 lg:grid-cols-[minmax(14rem,1fr)_minmax(0,2.4fr)]">
      <aside class="space-y-4">
        <AppCard class="panel">
          <AppText as="h2" variant="heading" class="text-lg font-semibold">{{ $t('historySources') }}</AppText>
          <ul class="max-h-72 space-y-1 overflow-y-auto p-1">
            <li v-for="sensor in sensors" :key="sensor.id">
              <AppButton type="button" class="sensor-choice break-words font-medium"
                :aria-pressed="selectedDeviceId === sensor.id" :disabled="changing" @click="selectSensor(sensor.id)">
                {{ sensor.name }}
              </AppButton>
            </li>
          </ul>
        </AppCard>
        <AppCard class="panel">
          <AppText as="h2" variant="heading" class="text-lg font-semibold">{{ $t('historyRunning') }}</AppText>
          <ul v-if="running.length" class="max-h-72 space-y-1 overflow-y-auto p-1">
            <li v-for="item in running" :key="item.key">
              <AppButton type="button" class="sensor-choice" :aria-pressed="selectedKey === item.key"
                :disabled="changing" @click="selectSensor(item.sensor.id, item.port.value)">
                <span class="block break-words font-medium">{{ item.sensor.name }}</span>
                <span class="history-muted block break-words text-sm">{{ item.port.label }}</span>
              </AppButton>
            </li>
          </ul>
          <AppText v-if="store.recordingsError" role="alert">{{ $t('historyUnavailable') }}</AppText>
          <AppText v-else-if="!running.length" class="history-muted">{{ $t(store.recordings ? 'historyNoneRunning' : 'historyLoading') }}</AppText>
        </AppCard>
      </aside>

      <AppCard v-if="selected" class="panel min-w-0 [--app-gap:1.25rem]" :aria-busy="loading || changing">
        <header class="flex flex-wrap items-start justify-between gap-x-6 gap-y-3">
          <AppText as="h2" variant="heading" class="min-w-0 break-words text-xl font-semibold">{{ selected.name }}</AppText>
          <div v-if="latest && showChart && typeof latest.value === 'number'" class="min-w-0 sm:text-end">
            <div class="history-muted text-xs">{{ $t('historyLatest') }}</div>
            <strong class="break-words text-xl font-semibold tabular-nums">{{ value(latest.value) }} {{ latest.unit || history?.unit }}</strong>
            <time class="history-muted block text-xs" :datetime="new Date(latest.at * 1000).toISOString()">{{ sampleDate(latest) }}</time>
          </div>
        </header>

        <div class="flex flex-wrap items-end gap-x-3 gap-y-3 border-y border-current/10 py-4">
          <div class="grid min-w-0 flex-1 basis-36 gap-1">
            <span class="history-muted text-xs font-medium">{{ $t('historyOutput') }}</span>
            <AppSelect v-model="selectedPort" class="history-select" :label="$t('historyOutput')"
              :options="selected.ports" :disabled="changing" />
          </div>
          <div class="grid min-w-0 flex-1 basis-36 gap-1">
            <span class="history-muted text-xs font-medium">{{ $t('historyRange') }}</span>
            <AppSelect class="history-select" :model-value="String(hours)" :label="$t('historyRange')"
              :options="timeRanges" :disabled="changing" @update:model-value="hours = Number($event)" />
          </div>
          <AppForm v-if="history?.mode === 'sampled'" class="min-w-0 flex-1 basis-64 [--app-gap:.25rem]"
            @submit.prevent="setRecording(history.enabled, true)">
            <AppText as="label" variant="label" for="recording-interval" class="history-muted text-xs font-medium">{{ $t('historyInterval') }}</AppText>
            <div class="flex gap-2">
              <AppInput id="recording-interval" v-model.number="intervalSeconds" type="number" min="1" max="3600" step="1"
                :placeholder="pollingPlaceholder" :required="!history.polling_interval_ms"
                :title="pollingPlaceholder ? $t('historyPollingHint') : undefined"
                class="history-control min-w-0 flex-1" :disabled="changing || loading" :aria-invalid="!validInterval" />
              <AppButton type="submit" class="history-control"
                :disabled="changing || loading || !validInterval || intervalSeconds === savedInterval">{{ $t('save') }}</AppButton>
            </div>
          </AppForm>
        </div>
        <AppText v-if="history?.mode === 'sampled' && !validInterval" class="history-muted" role="status">{{ $t('historyIntervalInvalid') }}</AppText>
        <div class="flex flex-wrap items-center gap-2">
          <AppButton v-if="history" type="button" class="history-control history-record"
            :disabled="changing || loading || (!history.enabled && history.mode === 'sampled' && !validInterval)"
            @click="setRecording(!history.enabled, !history.enabled && history.mode === 'sampled')">
            {{ $t(history.enabled ? 'stopRecording' : 'startRecording') }}
          </AppButton>
          <span v-if="history?.mode === 'published'" class="history-muted text-sm">{{ $t('historyPublished') }}</span>
          <AppButton type="button" class="history-control" :disabled="changing || loading" @click="refresh()">
            {{ $t(loading ? 'historyLoading' : 'refresh') }}
          </AppButton>
          <span v-if="history" class="history-muted text-sm tabular-nums">
            {{ $t('historyLastChecked', { time: date(history.end) }) }}
          </span>
          <AppButton v-if="history" type="button" class="history-control sm:ms-auto"
            :disabled="changing || loading" @click="deleteReadings">{{ $t('historyDeleteReadings') }}</AppButton>
        </div>
        <AppText v-if="error" role="alert">{{ error }}</AppText>
        <AppText v-if="loading && !history" role="status" class="history-muted">{{ $t('historyLoading') }}</AppText>
        <HistoryChart v-if="history && latest && showChart" v-model:fit-readings="fitReadings" :history="history" />
        <AppText v-else-if="history && !latest" class="history-muted">{{ $t(emptyHistoryMessage) }}</AppText>
        <details v-if="history && latest" :key="selectedKey" :open="!showChart" class="min-w-0 rounded-lg border border-current/10 px-3">
          <summary class="cursor-pointer py-3 font-medium">
            {{ $t('historyRecentSamples') }}
            <span class="history-muted ms-2 text-sm">{{ $t('historyLatestCount', { count: recent.length }) }}</span>
          </summary>
          <ul class="divide-y divide-current/10 border-t border-current/10">
            <li v-for="(sample, index) in recent" :key="sample.id" class="min-w-0 py-3">
              <div class="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
                <div class="min-w-0 flex-1 basis-40">
                  <div class="history-muted flex flex-wrap items-baseline gap-x-2 text-xs tabular-nums">
                    <span v-if="index === 0" class="font-semibold">{{ $t('historyLatest') }}</span>
                    <time :datetime="new Date(sample.at * 1000).toISOString()">{{ sampleDate(sample) }}</time>
                  </div>
                  <AppText class="mt-1 text-sm tabular-nums" :class="sample.expandable ? 'truncate font-mono' : 'wrap-anywhere'">
                    {{ sample.preview }} {{ sample.unit || history.unit }}
                  </AppText>
                </div>
                <AppButton v-if="sample.expandable" type="button" class="history-control history-inspect"
                  :aria-expanded="expandedSampleId === sample.id" :aria-controls="`history-result-${sample.id}`"
                  @click="expandedSampleId = expandedSampleId === sample.id ? undefined : sample.id">
                  {{ $t(expandedSampleId === sample.id ? 'historyHideValue' : 'historyShowValue') }}
                </AppButton>
              </div>
              <div v-if="sample.expandable" v-show="expandedSampleId === sample.id" :id="`history-result-${sample.id}`" class="mt-2 min-w-0">
                <ResultValue v-if="expandedSampleId === sample.id" :value="sample.value"
                  class="history-result-body max-w-full wrap-anywhere" />
              </div>
            </li>
          </ul>
        </details>
      </AppCard>
    </div>
  </div>
</template>

<style scoped>
.history-muted { color: var(--label-ink); }
.sensor-choice, .history-control {
  border: 1px solid rgb(var(--overlay-rgb) / .16);
  border-radius: .65rem;
  background: var(--color-control);
  padding: .55rem .75rem;
  color: var(--page-ink);
}
.sensor-choice { display: block; width: 100%; text-align: start; }
.sensor-choice[aria-pressed="true"], .sensor-choice:hover, .history-control:hover {
  border-color: var(--brand);
  background: rgb(var(--brand-rgb) / .12);
}
.sensor-choice[aria-pressed="true"] { box-shadow: inset 3px 0 var(--brand); }
button:not(:disabled) { cursor: pointer; }
button:disabled, input:disabled { cursor: not-allowed; opacity: .65; }
.history-select, input.history-control { margin-top: 0; }
.history-select :deep(.app-select-trigger), .history-control { min-height: 2.7rem; font-size: .875rem; }
.history-select :deep(button:not(:disabled)) { cursor: pointer; }
.history-record { border-color: rgb(var(--brand-rgb) / .4); background: rgb(var(--brand-rgb) / .12); font-weight: 600; }
.history-inspect { padding: .35rem .65rem; font-size: .75rem; }
.history-result-body { color: var(--page-ink); }
</style>
