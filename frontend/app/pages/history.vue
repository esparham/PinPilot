<script setup lang="ts">
import { useI18n } from '#imports'
import { definitionFor, excludeUnusedWorkflowDevices, exportedDevicePorts, outputStateLabel, usePinpilot } from '~/composables/usePinpilot'

type Sample = { id: number; at: number; value: unknown; unit: string | null; interval_seconds: number | null; published: 0 | 1 }
type RecordingSettings = { enabled: boolean; interval_seconds: number; polling_interval_ms: number | null; use_polling_interval: boolean; mode: 'sampled' | 'published' }
type History = RecordingSettings & { unit: string | null; samples: Sample[]; start: number; end: number }

const { t, locale } = useI18n()
const store = usePinpilot()
const { ask } = useAppConfirm()
const route = useRoute()
const selectedDeviceId = ref('')
const selectedPort = ref('')
const hours = ref(24)
const fitReadings = ref(true)
const history = ref<History>()
const chart = ref<HTMLCanvasElement>()
const error = ref('')
const loading = ref(false)
const changing = ref(false)
const intervalDraft = ref<number | string | null>(null)
const expandedSampleId = ref<number>()
let request = 0
let refreshing = false

const historyPath = (device: string, port: string) =>
  `/api/sensors/${encodeURIComponent(device)}/${encodeURIComponent(port)}/history`
const sensors = computed(() => excludeUnusedWorkflowDevices(store.devices, store.workflows).flatMap(device => {
  const ports = exportedDevicePorts(store.board, device).map(port => ({
    value: port.name,
    label: port.label || port.name,
    type: port.type,
  }))
  return ports.length ? [{ id: device.id, name: device.name, kind: device.kind, ports }] : []
}))
const selected = computed(() => sensors.value.find(sensor => sensor.id === selectedDeviceId.value))
const portType = computed(() => selected.value?.ports.find(port => port.value === selectedPort.value)?.type)
const showChart = computed(() => portType.value === 'number' || portType.value === 'integer')
const selectedKey = computed(() => selected.value?.ports.some(port => port.value === selectedPort.value)
  ? historyPath(selectedDeviceId.value, selectedPort.value) : '')
const running = computed(() => {
  const byId = new Map(sensors.value.map(sensor => [sensor.id, sensor]))
  return (store.recordings ?? []).flatMap(row => {
    const sensor = byId.get(row.device_id)
    const port = sensor?.ports.find(port => port.value === row.port)
    return sensor && port ? [{ sensor, port, key: historyPath(sensor.id, port.value) }] : []
  })
})
const latest = computed(() => history.value?.samples.at(-1))
const recent = computed(() => history.value?.samples.slice(-10).reverse().map(sample => ({
  ...sample,
  ...previewResult(sample.value),
})) ?? [])
const refreshInterval = computed(() => {
  const recording = history.value
  if (!recording?.enabled) return 0
  if (recording.mode === 'published') return 5
  if (recording.use_polling_interval && recording.polling_interval_ms) {
    return Math.max(1, Math.min(5, recording.polling_interval_ms / 1000))
  }
  return recording.samples.length ? recording.interval_seconds : Math.min(5, recording.interval_seconds)
})
const emptyHistoryMessage = computed(() => {
  const recording = history.value
  if (!recording?.enabled) return 'historyStartToCollect'
  if (recording.mode === 'published') return 'historyAwaitingPublication'
  return 'historyNoSamples'
})
const savedInterval = computed(() => history.value?.use_polling_interval ? '' : history.value?.interval_seconds ?? 60)
const intervalSeconds = computed({
  get: () => intervalDraft.value ?? savedInterval.value,
  set: (seconds: number | string) => { intervalDraft.value = seconds },
})
const usePolling = computed(() => intervalSeconds.value === '' && !!history.value?.polling_interval_ms)
const validInterval = computed(() => usePolling.value || (typeof intervalSeconds.value === 'number'
  && Number.isInteger(intervalSeconds.value) && intervalSeconds.value >= 1 && intervalSeconds.value <= 3600))
const pollingPlaceholder = computed(() => {
  const ms = history.value?.polling_interval_ms
  return ms ? t('historyPollingInterval', { seconds: (ms / 1000).toLocaleString(locale.value) }) : undefined
})
const timeRanges = computed(() => [
  { value: String(5 / 60), label: t('historyLastFiveMinutes') },
  { value: '24', label: t('last24Hours') },
  { value: '168', label: t('last7Days') },
])
const timestampOptions = {
  year: 'numeric', month: 'short', day: 'numeric',
  hour: '2-digit', minute: '2-digit', second: '2-digit',
} as const
const timestamp = computed(() => new Intl.DateTimeFormat(locale.value, timestampOptions))
const preciseTimestamp = computed(() => new Intl.DateTimeFormat(locale.value, {
  ...timestampOptions, fractionalSecondDigits: 3,
}))
const date = (at: number) => timestamp.value.format(at * 1000)
const sampleDate = (sample: Sample) => sample.interval_seconds !== null && sample.interval_seconds < 1
  ? preciseTimestamp.value.format(sample.at * 1000)
  : date(sample.at)
const value = (reading: unknown) => {
  const status = definitionFor(store.board, selected.value)?.status
  const label = outputStateLabel(t, status, selectedPort.value, reading)
  if (label) return label
  if (typeof reading === 'number') return reading.toLocaleString(locale.value, { maximumSignificantDigits: 10 })
  return typeof reading === 'string' ? reading : JSON.stringify(reading)
}

function previewResult(reading: unknown) {
  const limit = 100
  if (Array.isArray(reading)) {
    return { preview: t('historyArrayItems', reading.length), expandable: true }
  }
  if (reading !== null && typeof reading === 'object') {
    const keys = Object.keys(reading)
    const head = keys.slice(0, 3).map(key => key.slice(0, 24)).join(', ')
    return { preview: keys.length ? `{ ${head}${keys.length > 3 ? ', …' : ''} }` : '{}', expandable: true }
  }
  if (typeof reading === 'string' && (reading.length > limit || /[\r\n]/.test(reading))) {
    const head = reading.slice(0, limit).replace(/\s+/g, ' ').trim()
    return { preview: reading.length > limit ? `${head}…` : head, expandable: true }
  }
  return { preview: value(reading), expandable: false }
}

watch([sensors, () => route.query.device], ([list, device], previous) => {
  if (device === previous?.[1] && list.some(sensor => sensor.id === selectedDeviceId.value)) return
  selectSensor((list.find(sensor => sensor.id === device) || list[0])?.id || '')
}, { immediate: true })
watch(selected, sensor => {
  if (!sensor?.ports.some(port => port.value === selectedPort.value)) selectedPort.value = sensor?.ports[0]?.value || ''
}, { immediate: true })
watch(selectedKey, () => {
  intervalDraft.value = null
  expandedSampleId.value = undefined
})
watch([selectedKey, hours], () => {
  history.value = undefined
  void refreshHistory()
})
watch(refreshInterval, (seconds, _, onCleanup) => {
  if (!seconds) return
  const timer = setInterval(() => {
    if (!refreshing && !changing.value) void refreshHistory(true)
  }, seconds * 1000)
  onCleanup(() => clearInterval(timer))
})

async function refreshHistory(background = false) {
  const id = ++request
  const path = selectedKey.value
  error.value = ''
  if (!background) loading.value = !!path
  refreshing = !!path
  if (!path) return
  try {
    const result = await $fetch<History>(path, { query: { hours: hours.value }, cache: 'no-store' })
    if (id === request) history.value = result
  } catch {
    if (id === request) error.value = t('historyUnavailable')
  } finally {
    if (id === request) {
      refreshing = false
      loading.value = false
    }
  }
}

async function refresh() {
  await Promise.all([refreshHistory(), store.refreshRecordings()])
}

async function setRecording(enabled: boolean, saveInterval: boolean) {
  const path = selectedKey.value
  const current = history.value
  if (!path || !current || (saveInterval && !validInterval.value)) return
  changing.value = true
  error.value = ''
  try {
    const result = await $fetch<RecordingSettings>(path, {
      method: 'PUT',
      body: {
        enabled,
        use_polling_interval: saveInterval ? usePolling.value : undefined,
        interval_seconds: saveInterval && !usePolling.value ? intervalSeconds.value : undefined,
      },
    })
    Object.assign(current, result)
    if (saveInterval && path === selectedKey.value) intervalDraft.value = null
    await refresh()
  } catch {
    error.value = t('historyUnavailable')
  } finally {
    changing.value = false
  }
}

async function deleteReadings() {
  const path = selectedKey.value
  const sensor = selected.value
  const port = sensor?.ports.find(item => item.value === selectedPort.value)
  if (!path || !sensor || !port) return
  const confirmed = await ask({
    title: t('historyDeleteReadings'),
    description: t('historyDeleteDescription', { device: sensor.name, output: port.label }),
    action: t('delete'),
  })
  if (!confirmed) return
  changing.value = true
  try {
    await $fetch(path, { method: 'DELETE' })
    if (path === selectedKey.value) {
      expandedSampleId.value = undefined
      await refreshHistory()
    }
  } catch {
    error.value = t('historyDeleteFailed')
  } finally {
    changing.value = false
  }
}

watchEffect(onCleanup => {
  const canvas = chart.value
  const data = history.value
  const language = locale.value
  const fit = fitReadings.value
  if (!canvas || !data?.samples.length) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  const samples = data.samples.filter((sample): sample is Sample & { value: number } =>
    typeof sample.value === 'number' && Number.isFinite(sample.value))
  if (!samples.length) return

  let min = Infinity
  let max = -Infinity
  for (const sample of samples) {
    min = Math.min(min, sample.value)
    max = Math.max(max, sample.value)
  }
  const padding = max === min ? Math.max(Math.abs(min) * 0.001, 0.001) : (max - min) * 0.05
  const targetStep = (max - min + 2 * padding) / 4
  if (!Number.isFinite(targetStep) || targetStep <= 0) return
  const magnitude = 10 ** Math.floor(Math.log10(targetStep))
  const step = ([1, 2, 2.5, 5, 10].find(factor => factor * magnitude >= targetStep) ?? 10) * magnitude
  const firstTick = Math.floor((min - padding) / step)
  const lastTick = Math.ceil((max + padding) / step)
  const ticks = Array.from({ length: lastTick - firstTick + 1 }, (_, i) => (lastTick - i) * step)
  const high = lastTick * step
  const low = firstTick * step
  const number = new Intl.NumberFormat(language, { maximumSignificantDigits: 10 })
  const labels = ticks.map(tick => number.format(tick))

  const first = samples[0]!.at
  const last = samples.at(-1)!.at
  const timePadding = Math.max(5, (last - first) * 0.04)
  const start = fit ? Math.max(data.start, first - timePadding) : data.start
  const end = fit ? Math.min(data.end, last + timePadding) : data.end
  const range = end - start
  if (range <= 0) return
  const day = new Intl.DateTimeFormat(language, { month: 'short', day: 'numeric' })
  const showDay = day.format(start * 1000) !== day.format(end * 1000)
  const shortRange = range <= 300
  const time = new Intl.DateTimeFormat(language, {
    hour: 'numeric', minute: '2-digit', second: shortRange ? '2-digit' : undefined,
  })

  let drawnWidth = 0
  let drawnHeight = 0
  const draw = (width: number, height: number) => {
    const scale = window.devicePixelRatio || 1
    const pixelWidth = Math.round(width * scale)
    const pixelHeight = Math.round(height * scale)
    if (!pixelWidth || !pixelHeight || (pixelWidth === drawnWidth && pixelHeight === drawnHeight)) return
    drawnWidth = canvas.width = pixelWidth
    drawnHeight = canvas.height = pixelHeight
    ctx.scale(scale, scale)
    const style = getComputedStyle(canvas)
    const labelSize = Number.parseFloat(style.fontSize)
    ctx.font = `${labelSize}px system-ui, sans-serif`
    const left = Math.max(...labels.map(label => ctx.measureText(label).width)) + 18
    const right = width - 14
    const top = 16
    const bottom = height - labelSize * (showDay ? 3.1 : 1.8)
    if (right <= left || bottom <= top) return
    const x = (at: number) => left + (right - left) * (at - start) / range
    const y = (reading: number) => top + (bottom - top) * ((high - reading) / (high - low))

    ctx.strokeStyle = `rgb(${style.getPropertyValue('--overlay-rgb')} / 0.19)`
    ctx.fillStyle = style.color
    ctx.textAlign = 'right'
    ctx.textBaseline = 'middle'
    ticks.forEach((tick, index) => {
      const row = y(tick)
      ctx.fillText(labels[index]!, left - 10, row)
      ctx.beginPath()
      ctx.moveTo(left, row)
      ctx.lineTo(right, row)
      ctx.stroke()
    })

    const divisions = right - left < 420 ? 2 : 4
    for (let i = 0; i <= divisions; i++) {
      const at = start + range * i / divisions
      const column = x(at)
      const stamp = new Date(at * 1000)
      ctx.beginPath()
      ctx.moveTo(column, top)
      ctx.lineTo(column, bottom)
      ctx.stroke()
      ctx.textAlign = i === 0 ? 'left' : i === divisions ? 'right' : 'center'
      if (showDay) ctx.fillText(day.format(stamp), column, bottom + labelSize * 1.15)
      ctx.fillText(time.format(stamp), column, bottom + labelSize * (showDay ? 2.35 : 1.15))
    }

    ctx.strokeStyle = ctx.fillStyle = style.getPropertyValue('--brand')
    ctx.lineJoin = 'round'
    ctx.lineWidth = 2
    // Allow for polling jitter while leaving a missed interval visible.
    const connected = (prior?: Sample, next?: Sample) =>
      prior && next && !prior.published && !next.published && next.at - prior.at <= (next.interval_seconds ?? 60) * 1.5
    ctx.beginPath()
    samples.forEach((sample, index) => {
      const prior = samples[index - 1]
      if (connected(prior, sample)) {
        ctx.lineTo(x(sample.at), y(sample.value))
      } else {
        ctx.moveTo(x(sample.at), y(sample.value))
      }
    })
    ctx.stroke()
    for (const [index, sample] of samples.entries()) {
      const prior = samples[index - 1]
      const next = samples[index + 1]
      if (samples.length > 40 && index !== samples.length - 1 && (connected(prior, sample) || connected(sample, next))) continue
      ctx.beginPath()
      ctx.arc(x(sample.at), y(sample.value), index === samples.length - 1 ? 3 : 2, 0, Math.PI * 2)
      ctx.fill()
    }
  }
  draw(canvas.clientWidth, canvas.clientHeight)
  const observer = new ResizeObserver(([entry]) => {
    if (entry) draw(entry.contentRect.width, entry.contentRect.height)
  })
  observer.observe(canvas)
  onCleanup(() => observer.disconnect())
}, { flush: 'post' })

onMounted(refresh)

function selectSensor(id: string, port = '') {
  if (id !== selectedDeviceId.value || port) {
    selectedDeviceId.value = id
    selectedPort.value = port
  }
}
</script>

<template>
  <div class="space-y-5">
    <p v-if="!sensors.length" class="panel">{{ $t('historyNoOutputs') }}</p>
    <div v-else class="grid items-start gap-5 lg:grid-cols-[minmax(14rem,1fr)_minmax(0,2.4fr)]">
      <aside class="space-y-4">
        <section class="panel space-y-3">
          <h2 class="text-lg font-semibold">{{ $t('historySources') }}</h2>
          <ul class="max-h-72 space-y-1 overflow-y-auto p-1">
            <li v-for="sensor in sensors" :key="sensor.id">
              <button type="button" class="sensor-choice break-words font-medium"
                :aria-pressed="selectedDeviceId === sensor.id" :disabled="changing" @click="selectSensor(sensor.id)">
                {{ sensor.name }}
              </button>
            </li>
          </ul>
        </section>
        <section class="panel space-y-3">
          <h2 class="text-lg font-semibold">{{ $t('historyRunning') }}</h2>
          <ul v-if="running.length" class="max-h-72 space-y-1 overflow-y-auto p-1">
            <li v-for="item in running" :key="item.key">
              <button type="button" class="sensor-choice" :aria-pressed="selectedKey === item.key"
                :disabled="changing" @click="selectSensor(item.sensor.id, item.port.value)">
                <span class="block break-words font-medium">{{ item.sensor.name }}</span>
                <span class="history-muted block break-words text-sm">{{ item.port.label }}</span>
              </button>
            </li>
          </ul>
          <p v-if="store.recordingsError" role="alert">{{ $t('historyUnavailable') }}</p>
          <p v-else-if="!running.length" class="history-muted">{{ $t(store.recordings ? 'historyNoneRunning' : 'historyLoading') }}</p>
        </section>
      </aside>

      <section v-if="selected" class="panel min-w-0 space-y-5" :aria-busy="loading || changing">
        <header class="flex flex-wrap items-start justify-between gap-x-6 gap-y-3">
          <h2 class="min-w-0 break-words text-xl font-semibold">{{ selected.name }}</h2>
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
          <form v-if="history?.mode === 'sampled'" class="grid min-w-0 flex-1 basis-64 gap-1"
            @submit.prevent="setRecording(history.enabled, true)">
            <label for="recording-interval" class="history-muted text-xs font-medium">{{ $t('historyInterval') }}</label>
            <div class="flex gap-2">
              <input id="recording-interval" v-model.number="intervalSeconds" type="number" min="1" max="3600" step="1"
                :placeholder="pollingPlaceholder" :required="!history.polling_interval_ms"
                :title="pollingPlaceholder ? $t('historyPollingHint') : undefined"
                class="history-control min-w-0 flex-1" :disabled="changing || loading" :aria-invalid="!validInterval" />
              <button type="submit" class="history-control"
                :disabled="changing || loading || !validInterval || intervalSeconds === savedInterval">{{ $t('save') }}</button>
            </div>
          </form>
        </div>
        <p v-if="history?.mode === 'sampled' && !validInterval" class="history-muted" role="status">{{ $t('historyIntervalInvalid') }}</p>
        <div class="flex flex-wrap items-center gap-2">
          <button v-if="history" type="button" class="history-control history-record"
            :disabled="changing || loading || (!history.enabled && history.mode === 'sampled' && !validInterval)"
            @click="setRecording(!history.enabled, !history.enabled && history.mode === 'sampled')">
            {{ $t(history.enabled ? 'stopRecording' : 'startRecording') }}
          </button>
          <span v-if="history?.mode === 'published'" class="history-muted text-sm">{{ $t('historyPublished') }}</span>
          <button type="button" class="history-control" :disabled="changing || loading" @click="refresh()">
            {{ $t(loading ? 'historyLoading' : 'refresh') }}
          </button>
          <span v-if="history" class="history-muted text-sm tabular-nums">
            {{ $t('historyLastChecked', { time: date(history.end) }) }}
          </span>
          <button v-if="history" type="button" class="history-control sm:ms-auto"
            :disabled="changing || loading" @click="deleteReadings">{{ $t('historyDeleteReadings') }}</button>
        </div>
        <p v-if="error" role="alert">{{ error }}</p>
        <p v-if="loading && !history" role="status" class="history-muted">{{ $t('historyLoading') }}</p>
        <figure v-if="history && latest && showChart" class="space-y-3">
          <figcaption class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
            <span class="font-medium">{{ $t('historyChart') }}<template v-if="history.unit"> ({{ history.unit }})</template></span>
            <label class="inline-flex cursor-pointer items-center gap-2 text-sm text-slate-400">
              <input v-model="fitReadings" type="checkbox" class="size-4 accent-emerald-300">
              {{ $t('historyFitReadings') }}
            </label>
          </figcaption>
          <canvas ref="chart" class="block h-64 w-full rounded-lg bg-well text-xs text-slate-400 sm:h-72"
            role="img" :aria-label="$t('historyChart')" />
        </figure>
        <p v-else-if="history && !latest" class="history-muted">{{ $t(emptyHistoryMessage) }}</p>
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
                  <p class="mt-1 text-sm tabular-nums" :class="sample.expandable ? 'truncate font-mono' : 'wrap-anywhere'">
                    {{ sample.preview }} {{ sample.unit || history.unit }}
                  </p>
                </div>
                <button v-if="sample.expandable" type="button" class="history-control history-inspect"
                  :aria-expanded="expandedSampleId === sample.id" :aria-controls="`history-result-${sample.id}`"
                  @click="expandedSampleId = expandedSampleId === sample.id ? undefined : sample.id">
                  {{ $t(expandedSampleId === sample.id ? 'historyHideValue' : 'historyShowValue') }}
                </button>
              </div>
              <div v-if="sample.expandable" v-show="expandedSampleId === sample.id" :id="`history-result-${sample.id}`" class="mt-2 min-w-0">
                <ResultValue v-if="expandedSampleId === sample.id" :value="sample.value"
                  class="history-result-body max-w-full wrap-anywhere" />
              </div>
            </li>
          </ul>
        </details>
      </section>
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
.sensor-choice { width: 100%; text-align: start; }
.sensor-choice[aria-pressed="true"], .sensor-choice:hover, .history-control:hover {
  border-color: var(--brand);
  background: rgb(var(--brand-rgb) / .12);
}
.sensor-choice[aria-pressed="true"] { box-shadow: inset 3px 0 var(--brand); }
button:not(:disabled) { cursor: pointer; }
button:disabled, input:disabled { cursor: not-allowed; opacity: .65; }
.history-select { margin-top: 0; }
.history-select :deep(.app-select-trigger), .history-control { min-height: 2.7rem; font-size: .875rem; }
.history-select :deep(button:not(:disabled)) { cursor: pointer; }
.history-record { border-color: rgb(var(--brand-rgb) / .4); background: rgb(var(--brand-rgb) / .12); font-weight: 600; }
.history-inspect { padding: .35rem .65rem; font-size: .75rem; }
.history-result-body { color: var(--page-ink); }
</style>
