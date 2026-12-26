<script setup lang="ts">
type LogEntry = {
  id: number;
  at: number;
  level: string;
  logger: string;
  message: string;
  traceback: string;
};
type LogPage = {
  stream: string;
  entries: LogEntry[];
  oldest_id: number | null;
  retained_since: number;
};
const { locale, t } = useI18n();
const runtimeNames = { quickjs: 'QuickJS', node: 'Node.js', python: 'Python' };
const logLevels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'];
const severityColors: Record<string, string> = {
  DEBUG: 'bg-slate-400/10 text-slate-300',
  INFO: 'bg-sky-300/10 text-sky-200',
  WARNING: 'bg-amber-300/10 text-amber-200',
  ERROR: 'bg-rose-300/10 text-rose-300',
  CRITICAL: 'bg-rose-300/15 text-rose-300',
};
const actionClass =
  'min-h-11 rounded-lg px-4 py-2 text-sm! font-semibold! transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-300';
const logs = ref<LogEntry[]>([]);
const runtimes = ref<Record<string, string>>({});
const mqtt = ref<{ status: string; error: string }>();
const paused = ref(false);
const query = ref('');
const level = ref('');
const logger = ref('');
const error = ref('');
const logStream = ref('');
const oldestId = ref<number | null>(null);
const loadingOlder = ref(false);
let loading = false;
let timer: ReturnType<typeof setInterval> | undefined;

const loggers = computed(() =>
  [...new Set(logs.value.map((entry) => entry.logger))].sort(),
);
const hasOlder = computed(
  () =>
    oldestId.value !== null &&
    logs.value.length > 0 &&
    logs.value[0]!.id > oldestId.value,
);
const visibleLogs = computed(() => {
  const search = query.value.trim().toLowerCase();
  return logs.value
    .filter(
      (entry) =>
        (!level.value || entry.level === level.value) &&
        (!logger.value || entry.logger === logger.value) &&
        (!search ||
          `${entry.message} ${entry.traceback}`.toLowerCase().includes(search)),
    )
    .reverse();
});

async function refresh(mode: 'manual' | 'live' | 'older' = 'manual') {
  if (loading) return;
  const older = mode === 'older';
  loading = true;
  loadingOlder.value = older;
  try {
    const [feed, status, broker] = await Promise.all([
      $fetch<LogPage>('/api/diagnostics/logs', {
        query: {
          stream: logStream.value,
          before: older ? logs.value[0]?.id : undefined,
          after: older ? undefined : logs.value.at(-1)?.id,
        },
      }),
      older
        ? undefined
        : $fetch<Record<string, string>>('/api/diagnostics/runtimes'),
      older
        ? undefined
        : $fetch<{ status: string; error: string }>('/api/diagnostics/mqtt'),
    ]);
    if (mode !== 'live' || !paused.value) {
      const lastId = logs.value.at(-1)?.id;
      const firstNewId = feed.entries[0]?.id;
      if (
        feed.stream !== logStream.value ||
        (!older && lastId && firstNewId && firstNewId > lastId + 1)
      ) {
        logs.value = feed.entries;
      } else {
        const merged = older
          ? [...feed.entries, ...logs.value]
          : [...logs.value, ...feed.entries];
        const oldest = feed.oldest_id;
        const retained =
          oldest === null
            ? []
            : merged.filter(
                (entry) =>
                  entry.id >= oldest && entry.at >= feed.retained_since,
              );
        if (feed.entries.length || retained.length !== logs.value.length)
          logs.value = retained;
      }
      oldestId.value = feed.oldest_id;
      logStream.value = feed.stream;
    }
    if (status) runtimes.value = status;
    if (broker) mqtt.value = broker;
    error.value = '';
  } catch {
    error.value = t('diagnosticsUnavailable');
  } finally {
    loading = false;
    loadingOlder.value = false;
  }
}

onMounted(() => {
  void refresh();
  timer = setInterval(() => {
    if (!paused.value) void refresh('live');
  }, 2000);
});
onBeforeUnmount(() => clearInterval(timer));
</script>

<template>
  <div class="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_16rem]">
    <AppCard variant="plain" as="section" class="panel min-w-0 space-y-5">
      <header class="flex flex-wrap items-center justify-between gap-4">
        <div class="flex flex-wrap items-center gap-x-3 gap-y-2">
          <AppText variant="plain" as="h2" class="text-lg font-semibold">
            {{ $t('backendLogs') }}
          </AppText>
          <AppBadge
            variant="plain"
            v-if="logStream && !error"
            role="status"
            class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium"
            :class="
              paused
                ? 'bg-amber-300/10 text-amber-200'
                : 'bg-emerald-300/10 text-emerald-200'
            "
          >
            <span class="size-1.5 rounded-full bg-current" aria-hidden="true" />
            {{ $t(paused ? 'logTailPaused' : 'live2') }}
          </AppBadge>
        </div>
        <div class="flex flex-wrap gap-2">
          <AppButton
            variant="plain"
            type="button"
            class="border"
            :class="[
              actionClass,
              paused
                ? 'border-amber-300/40 bg-amber-300/10 text-amber-200 hover:bg-amber-300/20'
                : 'border-slate-400/35 bg-control text-slate-100 hover:border-slate-400/60 hover:bg-slate-400/10',
            ]"
            @click="paused = !paused"
          >
            {{ $t(paused ? 'resumeLogTail' : 'pauseLogTail') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="button"
            :class="actionClass"
            class="bg-emerald-300 text-slate-950 hover:bg-emerald-200"
            @click="refresh()"
          >
            {{ $t('refresh') }}
          </AppButton>
        </div>
      </header>
      <div
        class="grid gap-3 sm:grid-cols-[minmax(0,1fr)_minmax(7rem,.65fr)_minmax(0,1fr)]"
      >
        <AppText variant="plain" as="label" class="min-w-0 space-y-1.5">
          <span class="block text-xs font-medium text-slate-300">
            {{ $t('search') }}
          </span>
          <AppInput
            variant="plain"
            v-model="query"
            class="field-control mt-0! min-h-11 py-2!"
            type="search"
          />
        </AppText>
        <div class="min-w-0 space-y-1.5">
          <span class="block text-xs font-medium text-slate-300">
            {{ $t('logSeverity') }}
          </span>
          <AppSelect
            v-model="level"
            :label="$t('logSeverity')"
            :options="[
              { value: '', label: $t('allLogEntries') },
              ...logLevels.map((item) => ({ value: item, label: item })),
            ]"
          />
        </div>
        <div class="min-w-0 space-y-1.5">
          <span class="block text-xs font-medium text-slate-300">
            {{ $t('logLogger') }}
          </span>
          <AppSelect
            v-model="logger"
            class="logger-filter"
            :label="$t('logLogger')"
            :options="[
              { value: '', label: $t('allLogEntries') },
              ...loggers.map((item) => ({ value: item, label: item })),
            ]"
          />
        </div>
      </div>
      <div class="rounded-xl border border-slate-400/15 bg-well">
        <AppText
          variant="plain"
          v-if="error"
          role="alert"
          class="px-4 py-6 text-sm text-rose-300"
        >
          {{ error }}
        </AppText>
        <AppText
          variant="plain"
          v-else-if="!visibleLogs.length"
          role="status"
          class="px-4 py-10 text-center text-sm text-slate-400"
        >
          {{ $t(logStream ? 'noLogEntries' : 'loading') }}
        </AppText>
        <ol
          v-if="visibleLogs.length"
          class="max-h-[60vh] divide-y divide-slate-400/15 overflow-auto"
        >
          <DiagnosticLogEntry
            v-for="entry in visibleLogs"
            :key="entry.id"
            :entry="entry"
            :severity-class="severityColors[entry.level]"
            :locale="locale"
          />
        </ol>
      </div>
      <AppButton
        variant="plain"
        v-if="hasOlder"
        type="button"
        class="border border-slate-400/35 bg-control text-slate-100 hover:bg-slate-400/10 disabled:opacity-50"
        :class="actionClass"
        :disabled="loadingOlder"
        @click="refresh('older')"
      >
        {{ $t(loadingOlder ? 'loading' : 'loadOlderLogs') }}
      </AppButton>
      <AppText
        variant="plain"
        class="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-xs text-slate-400"
      >
        {{ $t('journalFallback') }}
        <code
          class="wrap-anywhere rounded-md bg-control px-2 py-1 text-slate-200"
        >
          sudo journalctl -u pinpilot -n 50 --no-pager
        </code>
      </AppText>
    </AppCard>
    <div class="grid min-w-0 gap-4 sm:grid-cols-2 xl:grid-cols-1">
      <AppCard variant="plain" as="section" class="panel min-w-0">
        <AppText variant="plain" as="h2" class="section-title">
          {{ $t('scriptRuntimes') }}
        </AppText>
        <dl class="mt-3 divide-y divide-slate-400/15">
          <div
            v-for="(name, runtime) in runtimeNames"
            :key="runtime"
            class="flex flex-wrap justify-between gap-x-3 gap-y-1 py-2.5 text-sm"
          >
            <dt class="font-medium text-slate-200">{{ name }}</dt>
            <dd
              :class="
                runtimes[runtime] === 'available'
                  ? 'text-emerald-200'
                  : 'text-slate-400'
              "
            >
              {{
                runtimes[runtime]
                  ? $t(`runtimeStatus.${runtimes[runtime]}`)
                  : '—'
              }}
            </dd>
          </div>
        </dl>
      </AppCard>
      <AppCard variant="plain" as="section" class="panel min-w-0 space-y-3">
        <AppText variant="plain" as="h2" class="section-title">
          {{ $t('workflowMqtt.title') }}
        </AppText>
        <AppText
          variant="plain"
          class="text-sm"
          :class="
            mqtt?.status === 'connected' ? 'text-emerald-200' : 'text-slate-400'
          "
        >
          {{ mqtt ? $t(`mqttStatus.${mqtt.status}`) : '—' }}
        </AppText>
        <AppText
          variant="plain"
          v-if="mqtt?.error"
          class="wrap-anywhere text-sm text-amber-200"
        >
          {{ mqtt.error }}
        </AppText>
      </AppCard>
    </div>
  </div>
</template>

<style scoped>
.logger-filter :deep(.app-select-trigger > span) {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.logger-filter :deep(.app-select-option > span) {
  overflow-wrap: anywhere;
}
</style>
