<script setup lang="ts">
import {
  controlKey,
  dashboardActions,
  dashboardControls,
  dashboardPorts,
  outputWidgetKinds,
  type DashboardWidget,
} from '~/utils/dashboard';
import {
  definitionFor,
  outputStateLabel,
  usePinpilot,
} from '~/composables/usePinpilot';
import type { DeviceControl } from '~/types/pinpilot';
import type { History } from '~/utils/history';
import type { WorkflowRun } from '~/utils/workflow';
import { apiErrorMessage } from '~/utils/errorHelp';

const props = defineProps<{ widget: DashboardWidget }>();
const { t, locale } = useI18n();
const store = usePinpilot();
const device = computed(() =>
  store.devices.find((item) => item.id === props.widget.target_id),
);
const workflow = computed(() =>
  store.workflows.find((item) => item.id === props.widget.target_id),
);
const port = computed(
  () =>
    device.value &&
    dashboardPorts(store.board, device.value).find(
      (item) =>
        item.name === props.widget.binding &&
        outputWidgetKinds(item.type).includes(props.widget.kind),
    ),
);
const control = computed<DeviceControl | undefined>(() => {
  if (!device.value) return;
  if (props.widget.kind === 'control') {
    return dashboardControls(store.board, device.value).find(
      (item) => controlKey(item) === props.widget.binding,
    );
  }
  if (
    props.widget.kind === 'action' &&
    dashboardActions(store.board, device.value).some(
      (item) => item.name === props.widget.binding,
    )
  ) {
    return { type: 'action', action: props.widget.binding };
  }
});
const valid = computed(() =>
  props.widget.kind === 'workflow'
    ? !!workflow.value
    : !!(port.value || control.value),
);
const value = computed(
  () => port.value && device.value?.ports?.[port.value.name],
);
const deviceError = computed(
  () =>
    device.value?.error ||
    device.value?.sensor_error ||
    device.value?.field_errors?.[props.widget.binding],
);
const unavailable = computed(
  () => device.value?.available === false || !!deviceError.value,
);
const numeric = computed(() =>
  typeof value.value === 'number' && Number.isFinite(value.value)
    ? value.value
    : undefined,
);
const display = computed(() =>
  numeric.value == null
    ? '—'
    : new Intl.NumberFormat(locale.value, {
        maximumSignificantDigits: 8,
      }).format(numeric.value),
);
const statusLabel = computed(() =>
  device.value && typeof value.value === 'boolean'
    ? outputStateLabel(
        t,
        definitionFor(store.board, device.value)?.status,
        props.widget.binding,
        value.value,
        locale.value,
      ) || t(value.value ? 'dashboards.on' : 'dashboards.off')
    : '—',
);
const gauge = computed(() =>
  numeric.value == null
    ? undefined
    : Math.max(
        0,
        Math.min(
          1,
          (numeric.value - props.widget.minimum) /
            (props.widget.maximum - props.widget.minimum),
        ),
      ),
);

const history = ref<History>();
const historyError = ref('');
const fitReadings = ref(false);
watch(
  () =>
    props.widget.kind === 'chart' && port.value && device.value
      ? `/api/sensors/${encodeURIComponent(device.value.id)}/${encodeURIComponent(port.value.name)}/history?hours=${props.widget.hours}`
      : '',
  async (path, _, onCleanup) => {
    history.value = undefined;
    historyError.value = '';
    if (!path) return;
    let active = true;
    let loading = false;
    const refresh = async () => {
      if (loading || !active) return;
      loading = true;
      try {
        const result = await $fetch<History>(path);
        if (active) {
          history.value = result;
          historyError.value = '';
        }
      } catch (error: any) {
        if (active)
          historyError.value = apiErrorMessage(error, t('operationFailed'));
      } finally {
        loading = false;
      }
    };
    const timer = setInterval(refresh, 10000);
    onCleanup(() => {
      active = false;
      clearInterval(timer);
    });
    await refresh();
  },
  { immediate: true },
);

const busy = ref(false);
const workflowError = ref('');
const result = ref<WorkflowRun>();
const running = computed(
  () =>
    busy.value ||
    Object.values(store.workflowStepProgress).some(
      (step) => step.workflow_id === props.widget.target_id && step.running,
    ),
);
async function runWorkflow() {
  if (
    !workflow.value?.enabled ||
    !workflow.value.manual_trigger ||
    running.value ||
    !store.connected
  )
    return;
  busy.value = true;
  workflowError.value = '';
  result.value = undefined;
  try {
    result.value = await $fetch<WorkflowRun>(
      `/api/workflows/${encodeURIComponent(workflow.value.id)}/run`,
      { method: 'POST' },
    );
  } catch (error: any) {
    workflowError.value = apiErrorMessage(error, t('operationFailed'));
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="min-w-0 space-y-3">
    <AppText v-if="!valid" class="text-sm text-amber-300">
      {{ $t('dashboards.missingBinding') }}
    </AppText>
    <template v-else>
      <AppBadge v-if="!store.connected" tone="warning">
        {{ $t('offline') }}
      </AppBadge>
      <AppText
        v-if="deviceError || device?.available === false"
        class="wrap-anywhere text-sm text-rose-300"
      >
        {{ deviceError || $t('unavailableOnThisHost') }}
      </AppText>
      <div v-if="control && device">
        <PluginQuickControl
          :key="widget.binding"
          :device="device"
          :control="control"
          dashboard
          :disabled="
            !store.connected && (control.type ?? 'action') !== 'action'
          "
        />
      </div>
      <template v-else-if="widget.kind === 'workflow' && workflow">
        <AppBadge
          :tone="running ? 'accent' : workflow.enabled ? 'primary' : 'neutral'"
        >
          {{
            running
              ? $t('running2')
              : workflow.enabled
                ? $t('enabled')
                : $t('disabled')
          }}
        </AppBadge>
        <AppButton
          v-if="workflow.manual_trigger"
          class="w-full"
          variant="accent"
          :disabled="!store.connected || !workflow.enabled || running"
          @click="runWorkflow"
        >
          {{ $t('run') }}
        </AppButton>
        <AppText v-if="workflowError" class="text-sm text-rose-300">
          {{ workflowError }}
        </AppText>
        <AppText v-else-if="result" class="text-sm text-slate-400">
          {{ $t('dashboards.lastRun') }} ·
          {{ $t(`runStatus.${result.status}`, result.status) }}
        </AppText>
      </template>
      <template v-else-if="widget.kind === 'number' || widget.kind === 'gauge'">
        <div class="flex flex-wrap items-baseline gap-2">
          <span class="text-3xl font-semibold tabular-nums wrap-anywhere">
            {{ unavailable ? '—' : display }}
          </span>
          <span class="text-sm text-slate-400">{{ port?.unit }}</span>
        </div>
        <template v-if="widget.kind === 'gauge'">
          <AppProgress
            class="w-full"
            :value="unavailable ? 0 : (gauge ?? 0)"
            :max="1"
            :label="widget.title"
          />
          <div class="flex justify-between text-xs text-slate-400">
            <span>{{ widget.minimum }}</span>
            <span>{{ widget.maximum }}</span>
          </div>
        </template>
      </template>
      <template v-else-if="widget.kind === 'status'">
        <div class="flex items-center gap-3 text-lg font-medium">
          <span
            class="size-3 rounded-full"
            :class="
              !unavailable && value === true ? 'bg-emerald-300' : 'bg-slate-500'
            "
          />
          {{ unavailable ? '—' : statusLabel }}
        </div>
      </template>
      <template v-else-if="widget.kind === 'chart'">
        <AppText v-if="historyError" class="text-sm text-rose-300">
          {{ historyError }}
        </AppText>
        <HistoryChart
          v-if="history?.samples.length"
          :history="history"
          v-model:fit-readings="fitReadings"
        />
        <AppText v-else-if="history" class="text-sm text-slate-400">
          {{
            $t(history.enabled ? 'historyNoSamples' : 'historyStartToCollect')
          }}
        </AppText>
        <AppLoader v-else-if="!historyError" />
        <NuxtLink
          v-if="history && !history.enabled"
          :to="{
            path: '/history',
            query: { device: device?.id, port: widget.binding },
          }"
          class="text-sm text-emerald-300 underline"
        >
          {{ $t('outputHistory') }}
        </NuxtLink>
      </template>
      <ResultValue v-else-if="!unavailable && value != null" :value="value" />
      <span v-else>—</span>
    </template>
  </div>
</template>
