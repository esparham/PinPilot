<script setup lang="ts">
type LogEntry = { id: number; at: number; level: string; logger: string; message: string; traceback: string }
const { t } = useI18n()
const logs = ref<LogEntry[]>([])
const runtimes = ref<Record<string, string>>({})
const mqtt = ref<{ status: string; error: string }>()
const paused = ref(false)
const query = ref('')
const level = ref('')
const logger = ref('')
const error = ref('')
let loading = false
let logStream = ''
let timer: ReturnType<typeof setInterval> | undefined

const loggers = computed(() => [...new Set(logs.value.map(entry => entry.logger))].sort())
const visible = computed(() => logs.value.filter(entry =>
  (!level.value || entry.level === level.value) && (!logger.value || entry.logger === logger.value)
  && `${entry.message} ${entry.traceback}`.toLowerCase().includes(query.value.trim().toLowerCase()),
).slice().reverse())

async function refresh(live = false) {
  if (loading) return
  loading = true
  try {
    const [feed, status, broker] = await Promise.all([
      $fetch<{ stream: string; entries: LogEntry[] }>('/api/diagnostics/logs', {
        query: { stream: logStream, after: logs.value.at(-1)?.id || 0 },
      }),
      $fetch<Record<string, string>>('/api/diagnostics/runtimes'),
      $fetch<{ status: string; error: string }>('/api/diagnostics/mqtt'),
    ])
    if (!live || !paused.value) {
      logs.value = (feed.stream === logStream ? [...logs.value, ...feed.entries] : feed.entries).slice(-500)
      logStream = feed.stream
    }
    runtimes.value = status
    mqtt.value = broker
    error.value = ''
  } catch {
    error.value = t('diagnosticsUnavailable')
  } finally {
    loading = false
  }
}

onMounted(() => {
  void refresh()
  timer = setInterval(() => { if (!paused.value) void refresh(true) }, 2000)
})
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <div class="space-y-6">
    <section class="panel space-y-3">
      <h2 class="section-title">{{ $t('scriptRuntimes') }}</h2>
      <dl v-for="[runtime, name] in [['quickjs', 'QuickJS'], ['node', 'Node.js'], ['python', 'Python']]" :key="runtime" class="flex justify-between text-sm">
        <dt>{{ name }}</dt>
        <dd>{{ runtimes[runtime] ? $t(`runtimeStatus.${runtimes[runtime]}`) : '—' }}</dd>
      </dl>
    </section>
    <section class="panel space-y-2">
      <h2 class="section-title">{{ $t('mqttBroker') }}</h2>
      <p v-if="mqtt" class="text-sm">{{ $t('mqttStatus.' + mqtt.status) }}</p>
      <p v-if="mqtt?.error" class="text-sm text-amber-200">{{ mqtt.error }}</p>
    </section>
    <section class="panel space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h2 class="section-title">{{ $t('backendLogs') }}</h2>
        <div class="flex gap-2">
          <button class="secondary" @click="refresh()">{{ $t('refresh') }}</button>
          <button class="secondary" :aria-pressed="paused" @click="paused = !paused">{{ $t(paused ? 'resumeLogTail' : 'pauseLogTail') }}</button>
        </div>
      </div>
      <div class="grid gap-3 sm:grid-cols-3">
        <label class="field-label">{{ $t('search') }}<input v-model="query" class="field-control" type="search"></label>
        <div class="field-label">{{ $t('logSeverity') }}
          <AppSelect v-model="level" :label="$t('logSeverity')"
            :options="[{ value: '', label: $t('allLogEntries') }, ...['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'].map(item => ({ value: item, label: item }))]" />
        </div>
        <div class="field-label">{{ $t('logLogger') }}
          <AppSelect v-model="logger" :label="$t('logLogger')"
            :options="[{ value: '', label: $t('allLogEntries') }, ...loggers.map(item => ({ value: item, label: item }))]" />
        </div>
      </div>
      <p v-if="error" role="alert" class="text-sm text-rose-300">{{ error }}</p>
      <p v-else-if="!visible.length" class="text-sm text-slate-400">{{ $t('noLogEntries') }}</p>
      <ol class="max-h-[60vh] divide-y divide-white/10 overflow-auto">
        <li v-for="entry in visible" :key="entry.id" class="space-y-1 py-3 text-sm">
          <div class="flex flex-wrap gap-x-3 text-xs text-slate-400">
            <time :datetime="new Date(entry.at * 1000).toISOString()">{{ new Date(entry.at * 1000).toLocaleString() }}</time>
            <span :class="entry.level === 'ERROR' || entry.level === 'CRITICAL' ? 'text-rose-300' : ''">{{ entry.level }}</span>
            <span>{{ entry.logger }}</span>
          </div>
          <p class="wrap-anywhere whitespace-pre-wrap">{{ entry.message }}</p>
          <details v-if="entry.traceback">
            <summary class="cursor-pointer text-xs">{{ $t('logTraceback') }}</summary>
            <pre class="mt-1 overflow-auto text-xs">{{ entry.traceback }}</pre>
          </details>
        </li>
      </ol>
      <p class="text-xs text-slate-400">{{ $t('journalFallback') }} <code>sudo journalctl -u pinpilot -n 50 --no-pager</code></p>
    </section>
  </div>
</template>
