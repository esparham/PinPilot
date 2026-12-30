<script setup lang="ts">
import {
  definitionFor,
  usesDataSourcesPage,
  standaloneSources,
  usePinpilot,
  type Device,
} from '~/composables/usePinpilot';
import type { Workflow } from '~/utils/workflow';

definePageMeta({ alias: '/overview' });

const { t, locale } = useI18n();
const { gpioModeLabel } = useGpioModeLabel();
const store = usePinpilot();

const hardware = computed(() =>
  store.devices.filter((device) => !usesDataSourcesPage(device, store.board)),
);
const sources = computed(() => standaloneSources(store.devices, store.board));
const devices = computed(() => [...hardware.value, ...sources.value]);
const enabled = computed(() => store.workflows.filter((item) => item.enabled));
const running = computed(
  () =>
    new Set(
      Object.values(store.workflowStepProgress)
        .filter((step) => step.running && step.workflow_id)
        .map((step) => step.workflow_id),
    ),
);
const upcoming = computed(() =>
  enabled.value
    .filter((item) => item.next_run != null)
    .sort((a, b) => a.next_run! - b.next_run!)
    .slice(0, 5),
);
const activeWorkflows = computed(() =>
  store.workflows.filter((item) => running.value.has(item.id)).slice(0, 5),
);
function hasProblem(device: Device) {
  return (
    device.available === false ||
    Boolean(
      device.error ||
      device.sensor_error ||
      Object.keys(device.field_errors || {}).length,
    ) ||
    device.ok === false
  );
}
const deviceProblems = computed(() => store.devices.filter(hasProblem));
const issueCount = computed(
  () => deviceProblems.value.length + store.pluginErrors.length,
);
const readyHardware = computed(
  () => hardware.value.filter((device) => !hasProblem(device)).length,
);
const readySources = computed(
  () => sources.value.filter((device) => !hasProblem(device)).length,
);
const isSource = (device: Device) => usesDataSourcesPage(device, store.board);
const deviceLink = (device: Device) =>
  isSource(device)
    ? device.workflow_only
      ? { path: '/automations' }
      : { path: '/sources/detail', query: { id: device.id } }
    : { path: '/hardware' };

const { favoriteIds, saveFavorites } = useHomeFavorites();
const favorites = computed(() =>
  favoriteIds.value.flatMap((id) => {
    const device = devices.value.find((item) => item.id === id);
    return device ? [device] : [];
  }),
);
const page = ref(0);
const pageSize = 4;
const pageCount = computed(() =>
  Math.max(1, Math.ceil(favorites.value.length / pageSize)),
);
const visibleFavorites = computed(() =>
  favorites.value.slice(page.value * pageSize, (page.value + 1) * pageSize),
);
watch(pageCount, (count) => {
  page.value = Math.min(page.value, count - 1);
});
function moveFavorite(id: string, offset: number) {
  const ids = favorites.value.map((device) => device.id);
  const index = ids.indexOf(id);
  const target = index + offset;
  if (target < 0 || target >= ids.length) return;
  const [moved] = ids.splice(index, 1);
  ids.splice(target, 0, moved!);
  saveFavorites(ids);
  page.value = Math.floor(target / pageSize);
}

interface Overview {
  version: string;
  mqtt_status: string;
  uptime_seconds: number | null;
  cpu_percent: number | null;
  memory_percent: number | null;
  disk_percent: number | null;
  temperature_c: number | null;
}
const overview = ref<Overview | null>(null);
const overviewError = ref(false);
let timer: ReturnType<typeof setInterval> | undefined;
async function refreshOverview() {
  try {
    overview.value = await $fetch<Overview>('/api/system/overview', {
      cache: 'no-store',
      timeout: 5000,
    });
    overviewError.value = false;
  } catch {
    overview.value = null;
    overviewError.value = true;
  }
}
const resources = computed(() => [
  { label: t('home.cpu'), value: overview.value?.cpu_percent },
  { label: t('home.memory'), value: overview.value?.memory_percent },
  { label: t('home.disk'), value: overview.value?.disk_percent },
]);
const uptime = computed(() => {
  const seconds = overview.value?.uptime_seconds;
  if (seconds == null) return '—';
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor(seconds / 3600) % 24;
  const minutes = Math.floor(seconds / 60) % 60;
  return t(days ? 'home.uptimeValue' : 'home.uptimeHours', {
    days,
    hours,
    minutes,
  });
});
function runTime(seconds: number) {
  return new Date(seconds * 1000).toLocaleString(locale.value, {
    dateStyle: 'short',
    timeStyle: 'short',
  });
}
const workflowLink = (id: string) => ({
  path: '/automations',
  query: { workflow: id },
});
onMounted(() => {
  void refreshOverview();
  timer = setInterval(() => {
    void refreshOverview();
    // Schedule timestamps are calculated by the server, so refresh after each run.
    void $fetch<Workflow[]>('/api/workflows', {
      cache: 'no-store',
      timeout: 5000,
    })
      .then((workflows) => {
        if (timer) store.workflows = workflows;
      })
      .catch(() => {
        /* preserve the last successful workflow list */
      });
  }, 15000);
});
onBeforeUnmount(() => {
  if (timer) clearInterval(timer);
  timer = undefined;
});
</script>

<template>
  <div class="space-y-5">
    <section class="panel space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="min-w-0">
          <h2 class="text-lg font-semibold wrap-anywhere">
            {{ store.board?.name || $t('home.host') }}
          </h2>
          <div
            class="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-400"
          >
            <span
              class="inline-flex items-center gap-1.5"
              :class="store.connected ? 'text-emerald-300' : 'text-amber-300'"
            >
              <i class="size-2 rounded-full bg-current" />
              {{ store.connected ? $t('home.live') : $t('offline') }}
            </span>
            <span>
              {{ $t('gpioMode') }} · {{ gpioModeLabel(store.gpioMode) }}
            </span>
            <NuxtLink
              to="/settings#workflow-mqtt"
              class="rounded-sm hover:underline focus-visible:outline-2 focus-visible:outline-offset-2"
              :class="
                overview?.mqtt_status === 'connected'
                  ? 'text-emerald-300'
                  : 'text-slate-400'
              "
            >
              {{ $t('workflowMqtt.title') }} ·
              {{ overview ? $t(`mqttStatus.${overview.mqtt_status}`) : '—' }}
            </NuxtLink>
            <span v-if="overview">PinPilot {{ overview.version }}</span>
          </div>
        </div>
        <div class="flex gap-2">
          <NuxtLink to="/settings" class="device-action">
            {{ $t('settings') }}
          </NuxtLink>
          <NuxtLink
            to="/diagnostics"
            class="device-action"
            :class="issueCount ? 'text-rose-300' : 'text-emerald-300'"
          >
            {{ $t('diagnostics') }} · {{ $t('problemCount', issueCount) }}
          </NuxtLink>
        </div>
      </div>
      <div
        class="grid grid-cols-2 gap-3 border-t border-white/[.07] pt-4 sm:grid-cols-3 xl:grid-cols-5"
      >
        <div
          v-for="resource in resources"
          :key="resource.label"
          class="min-w-0"
        >
          <p class="text-xs leading-5 text-slate-400">{{ resource.label }}</p>
          <p
            class="mt-1 text-lg leading-6 font-semibold text-slate-200 tabular-nums"
          >
            {{ resource.value == null ? '—' : `${resource.value}%` }}
          </p>
          <div class="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10">
            <div
              class="h-full rounded-full transition-all"
              :class="
                (resource.value ?? 0) >= 90 ? 'bg-amber-300' : 'bg-emerald-300'
              "
              :style="{ width: `${resource.value ?? 0}%` }"
            />
          </div>
        </div>
        <div class="min-w-0">
          <p class="text-xs leading-5 text-slate-400">
            {{ $t('home.temperature') }}
          </p>
          <p
            class="mt-1 text-lg leading-6 font-semibold text-slate-200 tabular-nums"
          >
            {{
              overview?.temperature_c == null
                ? '—'
                : `${overview.temperature_c} °C`
            }}
          </p>
        </div>
        <div class="min-w-0">
          <p class="text-xs leading-5 text-slate-400">
            {{ $t('home.uptime') }}
          </p>
          <p
            class="mt-1 text-lg leading-6 font-semibold text-slate-200 tabular-nums"
          >
            {{ uptime }}
          </p>
        </div>
      </div>
      <p v-if="overviewError" class="text-xs text-amber-300" role="status">
        {{ $t('home.metricsUnavailable') }}
      </p>
    </section>

    <div class="grid grid-cols-2 gap-3 xl:grid-cols-4">
      <NuxtLink to="/hardware" class="panel hover:border-emerald-300/30">
        <p class="text-xs text-slate-400">{{ $t('hardware') }}</p>
        <p class="mt-2 text-2xl font-semibold tabular-nums">
          {{ readyHardware }}
          <span class="text-sm font-normal text-slate-400">
            / {{ hardware.length }}
          </span>
        </p>
        <p class="mt-1 text-xs text-slate-400">{{ $t('home.readyDevices') }}</p>
      </NuxtLink>
      <NuxtLink to="/sources" class="panel hover:border-emerald-300/30">
        <p class="text-xs text-slate-400">{{ $t('dataSources') }}</p>
        <p class="mt-2 text-2xl font-semibold tabular-nums">
          {{ readySources }}
          <span class="text-sm font-normal text-slate-400">
            / {{ sources.length }}
          </span>
        </p>
        <p class="mt-1 text-xs text-slate-400">{{ $t('home.readyDevices') }}</p>
      </NuxtLink>
      <NuxtLink to="/automations" class="panel hover:border-emerald-300/30">
        <p class="text-xs text-slate-400">{{ $t('automations') }}</p>
        <p class="mt-2 text-2xl font-semibold tabular-nums">
          {{ enabled.length }}
          <span class="text-sm font-normal text-slate-400">
            / {{ store.workflows.length }}
          </span>
        </p>
        <p class="mt-1 text-xs text-slate-400">
          {{ $t('home.enabledWorkflows') }} ·
          {{ $t('home.runningCount', { count: running.size }) }}
        </p>
      </NuxtLink>
      <NuxtLink to="/history" class="panel hover:border-emerald-300/30">
        <p class="text-xs text-slate-400">{{ $t('home.recordings') }}</p>
        <p class="mt-2 text-2xl font-semibold tabular-nums">
          {{ store.recordings?.length ?? '—' }}
        </p>
        <p class="mt-1 text-xs text-slate-400">
          {{ $t('home.recordedOutputs') }}
        </p>
      </NuxtLink>
    </div>

    <section v-if="issueCount" class="panel !border-rose-400/25">
      <div class="flex items-center justify-between gap-3">
        <h2 class="section-title !mt-0 text-rose-300">
          {{ $t('problemCount', issueCount) }}
        </h2>
        <NuxtLink v-if="deviceProblems.length" to="/diagnostics" class="device-action">
          {{ $t('diagnostics') }}
        </NuxtLink>
      </div>
      <div class="mt-3 space-y-2">
        <NuxtLink
          v-for="device in deviceProblems.slice(0, 5)"
          :key="device.id"
          :to="deviceLink(device)"
          class="flex flex-wrap items-baseline gap-x-3 gap-y-1 text-sm hover:text-rose-200"
        >
          <span class="font-medium">{{ device.name }}</span>
          <span class="text-xs text-rose-300 wrap-anywhere">
            {{
              device.error ||
              device.sensor_error ||
              Object.values(device.field_errors || {})[0] ||
              $t('home.deviceProblem')
            }}
          </span>
        </NuxtLink>
        <NuxtLink
          v-if="store.pluginErrors.length"
          to="/plugins#plugin-loading-errors"
          class="inline-block text-xs text-rose-300 underline hover:text-rose-200"
        >
          {{ $t('home.pluginErrors', store.pluginErrors.length) }}
        </NuxtLink>
        <p v-if="deviceProblems.length > 5" class="text-xs text-slate-400">
          {{ $t('home.moreProblems', { count: deviceProblems.length - 5 }) }}
        </p>
      </div>
    </section>

    <div
      class="grid items-start gap-5 2xl:grid-cols-[minmax(0,1.7fr)_minmax(300px,1fr)]"
    >
      <section class="panel min-w-0">
        <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 class="section-title !mt-0">
            {{ $t('home.favorites') }}
            <span class="ml-1 text-xs font-normal text-slate-400">
              {{ favorites.length }}
            </span>
          </h2>
        </div>
        <div v-if="visibleFavorites.length" class="grid gap-3 lg:grid-cols-2">
          <FavoriteDeviceCard
            v-for="device in visibleFavorites"
            :key="device.id"
            :device="device"
            :board="store.board"
            :definition="definitionFor(store.board, device)"
            :to="deviceLink(device)"
            :problem="hasProblem(device)"
            :first="favorites[0]?.id === device.id"
            :last="favorites.at(-1)?.id === device.id"
            @move="moveFavorite(device.id, $event)"
          />
        </div>
        <div v-else class="py-8 text-center text-sm text-slate-400">
          <p>
            {{ $t(devices.length ? 'home.emptyFavorites' : 'home.noDevices') }}
          </p>
          <div class="mt-3 flex justify-center gap-2">
            <NuxtLink to="/hardware" class="device-action">
              {{ $t('hardware') }}
            </NuxtLink>
            <NuxtLink to="/sources" class="device-action">
              {{ $t('dataSources') }}
            </NuxtLink>
          </div>
        </div>
        <div
          v-if="pageCount > 1"
          class="mt-4 flex items-center justify-center gap-3 text-xs text-slate-400"
        >
          <AppButton
            variant="plain"
            class="device-action"
            :disabled="page === 0"
            @click="page--"
          >
            {{ $t('home.previous') }}
          </AppButton>
          {{ page + 1 }} / {{ pageCount }}
          <AppButton
            variant="plain"
            class="device-action"
            :disabled="page + 1 === pageCount"
            @click="page++"
          >
            {{ $t('home.next') }}
          </AppButton>
        </div>
      </section>
      <aside class="min-w-0 space-y-5">
        <section class="panel">
          <div class="mb-3 flex items-center justify-between gap-2">
            <h2 class="section-title !mt-0">{{ $t('home.upcomingRuns') }}</h2>
            <NuxtLink
              to="/automations"
              class="text-xs font-medium text-emerald-300"
            >
              {{ $t('viewAll') }}
            </NuxtLink>
          </div>
          <div v-if="activeWorkflows.length" class="mb-3 space-y-2">
            <NuxtLink
              v-for="workflow in activeWorkflows"
              :key="workflow.id"
              :to="workflowLink(workflow.id)"
              class="flex items-center justify-between gap-2 text-sm"
            >
              <span class="truncate">{{ workflow.draft.name }}</span>
              <span class="shrink-0 text-xs text-emerald-300">
                {{ $t('running') }}
              </span>
            </NuxtLink>
          </div>
          <div v-if="upcoming.length" class="space-y-2">
            <NuxtLink
              v-for="workflow in upcoming"
              :key="workflow.id"
              :to="workflowLink(workflow.id)"
              class="flex items-center justify-between gap-2 rounded-lg bg-white/[.025] px-3 py-2 text-sm hover:bg-white/[.05]"
            >
              <span class="truncate">{{ workflow.draft.name }}</span>
              <span class="shrink-0 text-xs text-slate-400">
                {{ runTime(workflow.next_run!) }}
              </span>
            </NuxtLink>
          </div>
          <p v-else class="py-2 text-xs text-slate-400">
            {{ $t('home.noUpcomingRuns') }}
          </p>
        </section>
        <section class="panel">
          <div class="mb-3 flex items-center justify-between">
            <h2 class="section-title !mt-0">{{ $t('activity') }}</h2>
            <NuxtLink
              to="/diagnostics"
              class="text-xs font-medium text-emerald-300"
            >
              {{ $t('diagnostics') }}
            </NuxtLink>
          </div>
          <ActivityFeed :entries="store.activity" :limit="5" compact />
        </section>
      </aside>
    </div>
  </div>
</template>
