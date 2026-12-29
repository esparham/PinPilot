import { useI18n } from '#imports';
import {
  excludeUnusedWorkflowDevices,
  exportedDevicePorts,
  outputStateLabel,
  usePinpilot,
} from '~/composables/usePinpilot';
import type { History, RecordingSettings, Sample } from '~/utils/history';

export function useOutputHistory() {
  const { t, locale } = useI18n();
  const store = usePinpilot();
  const { ask } = useAppConfirm();
  const route = useRoute();
  const router = useRouter();
  const history = ref<History>();
  const error = ref('');
  const loading = ref(false);
  const changing = ref(false);
  const intervalDraft = ref<number | string | null>(null);
  const expandedSampleId = ref<number>();
  let request = 0;
  let refreshing = false;

  const historyPath = (device: string, port: string) =>
    `/api/sensors/${encodeURIComponent(device)}/${encodeURIComponent(port)}/history`;
  const sources = computed(() =>
    excludeUnusedWorkflowDevices(store.devices, store.workflows).flatMap(
      (device) => {
        const ports = exportedDevicePorts(store.board, device).map((port) => ({
          value: port.name,
          label: port.label || port.name,
          type: port.type,
        }));
        return ports.length
          ? [{ id: device.id, name: device.name, kind: device.kind, ports }]
          : [];
      },
    ),
  );
  const selected = computed(() =>
    sources.value.find((source) => source.id === route.query.device) || sources.value[0],
  );
  const selectedDeviceId = computed(() => selected.value?.id || '');
  const selectedPort = computed({
    get: () => selected.value?.ports.find((port) => port.value === route.query.port)?.value
      || selected.value?.ports[0]?.value || '',
    set: (port: string) => selectSource(selectedDeviceId.value, port),
  });
  const hours = computed({
    get: () => {
      const range = Number(route.query.hours);
      return [5 / 60, 24, 168].includes(range) ? range : 24;
    },
    set: (range: number) => selectSource(selectedDeviceId.value, selectedPort.value, range),
  });
  const portType = computed(
    () =>
      selected.value?.ports.find((port) => port.value === selectedPort.value)
        ?.type,
  );
  const showChart = computed(
    () => portType.value === 'number' || portType.value === 'integer',
  );
  const selectedKey = computed(() =>
    selected.value?.ports.some((port) => port.value === selectedPort.value)
      ? historyPath(selectedDeviceId.value, selectedPort.value)
      : '',
  );
  const running = computed(() => {
    const byId = new Map(sources.value.map((source) => [source.id, source]));
    return (store.recordings ?? []).flatMap((row) => {
      const source = byId.get(row.device_id);
      const port = source?.ports.find((port) => port.value === row.port);
      return source && port
        ? [{ source, port, key: historyPath(source.id, port.value) }]
        : [];
    });
  });
  type PageCursor = { before_at: number; before_id: number };
  const pageCursors = ref<PageCursor[]>([]);
  const olderPage = ref<History>();
  const visiblePage = computed(() => olderPage.value ?? history.value);
  const latest = computed(() => history.value?.samples.at(-1));
  const latestPreview = computed(() => latest.value && previewResult(latest.value.value).preview);
  const recordingStatus = computed(() => {
    const settings = history.value;
    if (!settings?.enabled) return t('historyOff');
    if (settings.mode === 'published') return t('historyEachPublication');
    const seconds = settings.use_polling_interval && settings.polling_interval_ms
      ? settings.polling_interval_ms / 1000 : settings.interval_seconds;
    return t('historyEvery', { seconds: seconds.toLocaleString(locale.value) });
  });
  const recent = computed(
    () =>
      visiblePage.value?.samples
        .slice()
        .reverse()
        .map((sample) => ({
          ...sample,
          ...previewResult(sample.value),
        })) ?? [],
  );
  const refreshInterval = computed(() => {
    const recording = history.value;
    if (!recording?.enabled) return 0;
    if (recording.mode === 'published') return 5;
    if (recording.use_polling_interval && recording.polling_interval_ms) {
      return Math.max(1, Math.min(5, recording.polling_interval_ms / 1000));
    }
    return recording.samples.length
      ? recording.interval_seconds
      : Math.min(5, recording.interval_seconds);
  });
  const emptyHistoryMessage = computed(() => {
    const recording = history.value;
    if (!recording?.enabled) return 'historyStartToCollect';
    if (recording.mode === 'published') return 'historyAwaitingPublication';
    return 'historyNoSamples';
  });
  const savedInterval = computed(() =>
    history.value?.use_polling_interval
      ? ''
      : (history.value?.interval_seconds ?? 60),
  );
  const intervalSeconds = computed({
    get: () => intervalDraft.value ?? savedInterval.value,
    set: (seconds: number | string) => {
      intervalDraft.value = seconds;
    },
  });
  const usePolling = computed(
    () => intervalSeconds.value === '' && !!history.value?.polling_interval_ms,
  );
  const validInterval = computed(
    () =>
      usePolling.value ||
      (typeof intervalSeconds.value === 'number' &&
        Number.isInteger(intervalSeconds.value) &&
        intervalSeconds.value >= 1 &&
        intervalSeconds.value <= 3600),
  );
  const pollingPlaceholder = computed(() => {
    const ms = history.value?.polling_interval_ms;
    return ms
      ? t('historyPollingInterval', {
          seconds: (ms / 1000).toLocaleString(locale.value),
        })
      : undefined;
  });
  const timeRanges = computed(() => [
    { value: String(5 / 60), label: t('historyLastFiveMinutes') },
    { value: '24', label: t('last24Hours') },
    { value: '168', label: t('last7Days') },
  ]);
  const timestampOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  } as const;
  const timestamp = computed(
    () => new Intl.DateTimeFormat(locale.value, timestampOptions),
  );
  const preciseTimestamp = computed(
    () =>
      new Intl.DateTimeFormat(locale.value, {
        ...timestampOptions,
        fractionalSecondDigits: 3,
      }),
  );
  const date = (at: number) => timestamp.value.format(at * 1000);
  const needsMilliseconds = (sample: Sample) =>
    sample.published || (sample.interval_seconds !== null && sample.interval_seconds < 1);
  const sampleDate = (sample: Sample) =>
    (needsMilliseconds(sample) ? preciseTimestamp : timestamp).value.format(sample.at * 1000);
  const pageSpan = computed(() => {
    const samples = visiblePage.value?.samples;
    const first = samples?.[0];
    const last = samples?.at(-1);
    if (!first || !last) return '';
    const format = needsMilliseconds(first) || needsMilliseconds(last) ? preciseTimestamp : timestamp;
    return format.value.formatRange(first.at * 1000, last.at * 1000);
  });
  const value = (reading: unknown) => {
    const status = store.board?.devices.find(
      (definition) => definition.kind === selected.value?.kind,
    )?.status;
    const label = outputStateLabel(
      t,
      status,
      selectedPort.value,
      reading,
      locale.value,
    );
    if (label) return label;
    if (typeof reading === 'number')
      return reading.toLocaleString(locale.value, {
        maximumSignificantDigits: 10,
      });
    return typeof reading === 'string' ? reading : JSON.stringify(reading);
  };

  function previewResult(reading: unknown) {
    const limit = 100;
    if (Array.isArray(reading)) {
      return {
        preview: t('historyArrayItems', reading.length),
        expandable: true,
      };
    }
    if (reading !== null && typeof reading === 'object') {
      const keys = Object.keys(reading);
      const head = keys
        .slice(0, 3)
        .map((key) => key.slice(0, 24))
        .join(', ');
      return {
        preview: keys.length
          ? `{ ${head}${keys.length > 3 ? ', …' : ''} }`
          : '{}',
        expandable: true,
      };
    }
    if (
      typeof reading === 'string' &&
      (reading.length > limit || /[\r\n]/.test(reading))
    ) {
      const head = reading.slice(0, limit).replace(/\s+/g, ' ').trim();
      return {
        preview: reading.length > limit ? `${head}…` : head,
        expandable: true,
      };
    }
    return { preview: value(reading), expandable: false };
  }

  watch(selectedKey, () => {
    intervalDraft.value = null;
  });
  watch([selectedKey, hours], () => {
    history.value = undefined;
    backToLatest();
    void refreshHistory();
  });
  watch(refreshInterval, (seconds, _, onCleanup) => {
    if (!seconds) return;
    const timer = setInterval(() => {
      if (!refreshing && !changing.value) void refreshHistory(true);
    }, seconds * 1000);
    onCleanup(() => clearInterval(timer));
  });

  async function refreshHistory(background = false, reset = false) {
    const id = ++request;
    const path = selectedKey.value;
    error.value = '';
    if (!background) loading.value = !!path;
    refreshing = !!path;
    if (!path) return;
    try {
      const previous = reset ? undefined : history.value;
      const result = await $fetch<History>(path, {
        query: {
          hours: hours.value,
          since: previous?.end,
          chart_bucket_seconds: previous?.chart_bucket_seconds,
          known: previous?.samples.map((sample) => `${sample.id}@${sample.at}`).join(','),
        },
        cache: 'no-store',
      });
      if (id !== request) return;
      const byId = new Map(previous?.samples.map((sample) => [sample.id, sample]));
      for (const sample of result.samples) byId.set(sample.id, sample);
      result.samples = result.sample_ids.map((id) => byId.get(id)!);
      const retained = previous?.chart.filter(
        (point) => point.at >= result.start && point.at < result.chart_start,
      ) ?? [];
      result.chart = [...retained, ...result.chart];
      history.value = result;
      if (!result.samples.length || result.cleared_at !== previous?.cleared_at)
        backToLatest();
    } catch {
      if (id === request) error.value = t('historyUnavailable');
    } finally {
      if (id === request) {
        refreshing = false;
        loading.value = false;
      }
    }
  }

  async function refresh() {
    await Promise.all([refreshHistory(), store.refreshRecordings()]);
  }

  async function setRecording(enabled: boolean, saveInterval: boolean) {
    const path = selectedKey.value;
    const current = history.value;
    if (!path || !current || (saveInterval && !validInterval.value)) return;
    changing.value = true;
    error.value = '';
    try {
      const result = await $fetch<RecordingSettings>(path, {
        method: 'PUT',
        body: {
          enabled,
          use_polling_interval: saveInterval ? usePolling.value : undefined,
          interval_seconds:
            saveInterval && !usePolling.value
              ? intervalSeconds.value
              : undefined,
        },
      });
      Object.assign(current, result);
      if (saveInterval && path === selectedKey.value)
        intervalDraft.value = null;
      await refresh();
    } catch {
      error.value = t('historyUnavailable');
    } finally {
      changing.value = false;
    }
  }

  async function deleteReadings() {
    const path = selectedKey.value;
    const source = selected.value;
    const port = source?.ports.find(
      (item) => item.value === selectedPort.value,
    );
    if (!path || !source || !port) return;
    const confirmed = await ask({
      title: t('historyDeleteReadings'),
      description: t('historyDeleteDescription', {
        device: source.name,
        output: port.label,
      }),
      action: t('delete'),
    });
    if (!confirmed) return;
    changing.value = true;
    try {
      await $fetch(path, { method: 'DELETE' });
      if (path === selectedKey.value) {
        backToLatest();
        await refreshHistory(false, true);
      }
    } catch {
      error.value = t('historyDeleteFailed');
    } finally {
      changing.value = false;
    }
  }

  watch(
    [selectedKey, () => route.query],
    () => {
      if (import.meta.client && selectedKey.value && (
        route.query.device !== selectedDeviceId.value ||
        route.query.port !== selectedPort.value ||
        route.query.hours !== String(hours.value)
      )) selectSource(selectedDeviceId.value, selectedPort.value);
    },
    { immediate: true },
  );
  onMounted(refresh);

  function selectSource(id: string, port?: string, range = hours.value) {
    const source = sources.value.find((item) => item.id === id);
    if (!source) return;
    void router.replace({
      query: { ...route.query, device: id, port: port || source.ports[0]?.value, hours: String(range) },
      hash: route.hash,
    });
  }

  function backToLatest() {
    pageCursors.value = [];
    olderPage.value = undefined;
    expandedSampleId.value = undefined;
  }

  async function changePage(direction: 'older' | 'newer') {
    const page = visiblePage.value;
    const oldest = page?.samples[0];
    if (!page || changing.value) return false;
    const cursors = pageCursors.value.slice();
    if (direction === 'older') {
      if (!page.has_older || !oldest) return false;
      // Anchor the first page too, so new arrivals cannot shift the return journey.
      if (!cursors.length) cursors.push({ before_at: page.end + 1, before_id: 1 });
      cursors.push({ before_at: oldest.at, before_id: oldest.id });
    } else {
      if (cursors.length < 2) return false;
      cursors.pop();
    }
    const path = selectedKey.value;
    const range = hours.value;
    changing.value = true;
    try {
      const result = await $fetch<History>(path, {
        query: { hours: range, end_at: page.end, ...cursors.at(-1) },
        cache: 'no-store',
      });
      if (selectedKey.value !== path || hours.value !== range ||
          history.value?.cleared_at !== result.cleared_at) return false;
      olderPage.value = result;
      pageCursors.value = cursors;
      expandedSampleId.value = undefined;
      error.value = '';
      return true;
    } catch {
      if (selectedKey.value === path && hours.value === range) error.value = t('historyUnavailable');
      return false;
    } finally {
      changing.value = false;
    }
  }

  return {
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
    canLoadNewer: computed(() => pageCursors.value.length > 1),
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
  };
}
