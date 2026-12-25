import { useI18n } from '#imports';
import {
  excludeUnusedWorkflowDevices,
  exportedDevicePorts,
  outputStateLabel,
  usePinpilot,
} from '~/composables/usePinpilot';
import type { History, RecordingSettings, Sample } from '~/utils/history';

export function useSensorHistory() {
  const { t, locale } = useI18n();
  const store = usePinpilot();
  const { ask } = useAppConfirm();
  const route = useRoute();
  const selectedDeviceId = ref('');
  const selectedPort = ref('');
  const hours = ref(24);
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
  const sensors = computed(() =>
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
    sensors.value.find((sensor) => sensor.id === selectedDeviceId.value),
  );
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
    const byId = new Map(sensors.value.map((sensor) => [sensor.id, sensor]));
    return (store.recordings ?? []).flatMap((row) => {
      const sensor = byId.get(row.device_id);
      const port = sensor?.ports.find((port) => port.value === row.port);
      return sensor && port
        ? [{ sensor, port, key: historyPath(sensor.id, port.value) }]
        : [];
    });
  });
  const latest = computed(() => history.value?.samples.at(-1));
  const recent = computed(
    () =>
      history.value?.samples
        .slice(-10)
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
  const sampleDate = (sample: Sample) =>
    sample.interval_seconds !== null && sample.interval_seconds < 1
      ? preciseTimestamp.value.format(sample.at * 1000)
      : date(sample.at);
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

  watch(
    [sensors, () => route.query.device],
    ([list, device], previous) => {
      if (
        device === previous?.[1] &&
        list.some((sensor) => sensor.id === selectedDeviceId.value)
      )
        return;
      selectSensor(
        (list.find((sensor) => sensor.id === device) || list[0])?.id || '',
      );
    },
    { immediate: true },
  );
  watch(
    selected,
    (sensor) => {
      if (!sensor?.ports.some((port) => port.value === selectedPort.value))
        selectedPort.value = sensor?.ports[0]?.value || '';
    },
    { immediate: true },
  );
  watch(selectedKey, () => {
    intervalDraft.value = null;
    expandedSampleId.value = undefined;
  });
  watch([selectedKey, hours], () => {
    history.value = undefined;
    void refreshHistory();
  });
  watch(refreshInterval, (seconds, _, onCleanup) => {
    if (!seconds) return;
    const timer = setInterval(() => {
      if (!refreshing && !changing.value) void refreshHistory(true);
    }, seconds * 1000);
    onCleanup(() => clearInterval(timer));
  });

  async function refreshHistory(background = false) {
    const id = ++request;
    const path = selectedKey.value;
    error.value = '';
    if (!background) loading.value = !!path;
    refreshing = !!path;
    if (!path) return;
    try {
      const result = await $fetch<History>(path, {
        query: { hours: hours.value },
        cache: 'no-store',
      });
      if (id === request) history.value = result;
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
    const sensor = selected.value;
    const port = sensor?.ports.find(
      (item) => item.value === selectedPort.value,
    );
    if (!path || !sensor || !port) return;
    const confirmed = await ask({
      title: t('historyDeleteReadings'),
      description: t('historyDeleteDescription', {
        device: sensor.name,
        output: port.label,
      }),
      action: t('delete'),
    });
    if (!confirmed) return;
    changing.value = true;
    try {
      await $fetch(path, { method: 'DELETE' });
      if (path === selectedKey.value) {
        expandedSampleId.value = undefined;
        await refreshHistory();
      }
    } catch {
      error.value = t('historyDeleteFailed');
    } finally {
      changing.value = false;
    }
  }

  onMounted(refresh);

  function selectSensor(id: string, port = '') {
    if (id !== selectedDeviceId.value || port) {
      selectedDeviceId.value = id;
      selectedPort.value = port;
    }
  }

  return {
    store,
    sensors,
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
    emptyHistoryMessage,
    savedInterval,
    intervalSeconds,
    validInterval,
    pollingPlaceholder,
    timeRanges,
    date,
    sampleDate,
    value,
    refresh,
    setRecording,
    deleteReadings,
    selectSensor,
    expandedSampleId,
  };
}
