<script setup lang="ts">
import { controlActive, definitionFor, usePinpilot, statusText, standaloneSources, usesDataSourcesPage, type Device } from '~/composables/usePinpilot'

const { t } = useI18n()

const store = usePinpilot()

const hardware = computed(() => store.devices.filter(device => !usesDataSourcesPage(device, store.board)))
const sources = computed(() => standaloneSources(store.devices, store.board))
const enabledWorkflows = computed(() => store.workflows.filter(item => item.enabled).length)
function hardwareDefinition(device: Device) { return definitionFor(store.board, device) }
const outputs = computed(() => hardware.value.flatMap(device => {
  const control = hardwareDefinition(device)?.controls?.find(control =>
    control.type === 'toggle' && !control.mock_only)
  return control ? [{ device, control }] : []
}))
const switchedOn = computed(() => outputs.value.filter(({ device, control }) => controlActive(device, control)).length)
const problems = computed(() => store.activity.filter((entry: any) => entry.level === 'error').length)
const publishedPorts = computed(() =>
  sources.value.reduce((total: number, device: Device) => total + Object.keys(device.ports || {}).length, 0),
)

const recentWorkflows = computed(() => store.workflows.slice(0, 4).map(item => ({
  id: item.id, name: item.draft.name, enabled: item.enabled,
  detail: t('stepCount', item.draft.steps.length),
})))

</script>

<template>
  <div>
    <!-- Metrics -->
    <div class="mb-7 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div class="metric-card">
        <AppText variant="plain" class="metric-label">{{ $t('hardware') }}</AppText>
        <AppText variant="plain" class="metric-value">{{ hardware.length }}<span class="metric-sub">{{ hardware.filter((d: Device) => d.available !== false).length }} {{ $t('ready2') }}</span></AppText>
        <span class="metric-glyph text-emerald-300">⌘</span>
      </div>
      <div class="metric-card">
        <AppText variant="plain" class="metric-label">{{ $t('dataSources') }}</AppText>
        <AppText variant="plain" class="metric-value">{{ sources.length }}<span class="metric-sub">{{ $t('publishingPortCount', publishedPorts) }}</span></AppText>
        <span class="metric-glyph text-violet-300">⇄</span>
      </div>
      <div class="metric-card">
        <AppText variant="plain" class="metric-label">{{ $t('automations') }}</AppText>
        <AppText variant="plain" class="metric-value">{{ enabledWorkflows }}<span class="metric-sub">{{ $t('ofEnabled', [store.workflows.length]) }}</span></AppText>
        <span class="metric-glyph text-sky-300">⤳</span>
      </div>
      <div class="metric-card">
        <AppText variant="plain" class="metric-label">{{ $t('outputsOn') }}</AppText>
        <AppText variant="plain" class="metric-value">{{ switchedOn }}<span class="metric-sub">{{ $t('ofSwitchable', [outputs.length]) }}</span></AppText>
        <span class="metric-glyph text-amber-200">◉</span>
      </div>
    </div>

    <!-- Hero -->
    <section class="mb-7 overflow-hidden rounded-3xl border border-emerald-300/15 overview-hero p-6 md:p-9 xl:p-11">
      <div class="grid items-center gap-8 xl:grid-cols-[1.1fr_.9fr]">
        <div class="max-w-2xl">
          <div class="mb-4 inline-flex items-center gap-2 rounded-full border border-emerald-300/20 bg-emerald-300/[.07] px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[.18em] text-emerald-200">
            <i class="size-1.5 rounded-full bg-emerald-300" />
            {{ store.board?.detected ? $t('boardDetected') : $t('localDeviceControl') }}
          </div>
          <AppText variant="plain" as="h2" class="text-3xl font-semibold leading-tight tracking-tight md:text-4xl">
            {{ $t('buildSomething') }} <span class="text-emerald-300">{{ $t('real') }}</span>
          </AppText>
          <AppText variant="plain" class="mt-3 max-w-xl text-sm leading-6 text-slate-400">
            {{ $t('wirePinsPullInLiveDataFrom') }}
          </AppText>
          <div class="mt-6 flex flex-wrap gap-3">
            <NuxtLink to="/hardware" class="rounded-xl bg-emerald-300 px-4 py-3 text-sm font-bold text-slate-950 hover:bg-emerald-200">
              {{ $t('openPinStudio') }} <span class="ml-2">→</span>
            </NuxtLink>
            <NuxtLink to="/sources" class="rounded-xl border border-white/10 bg-white/[.04] px-4 py-3 text-sm font-medium text-slate-200 hover:bg-white/[.08]">
              {{ $t('addADataSource') }}
            </NuxtLink>
          </div>
        </div>
        <div class="board-preview hidden xl:block">
          <div class="board-chip">
            <span class="text-[10px] uppercase tracking-[.25em] text-[#a7f3d0]/70">{{ store.board?.name || 'Raspberry Pi' }}</span>
            <span class="mt-3 text-4xl font-black tracking-tight text-[#fff]/90">π</span>
            <span class="mt-1 text-[9px] uppercase tracking-[.2em] text-[#fff]/30">PinPilot</span>
          </div>
          <div class="board-header"><i v-for="pin in 40" :key="pin" :class="pin % 2 ? 'bg-[#fde68a]/80' : 'bg-[#fef3c7]/60'" /></div>
          <div class="board-led"><i />{{ $t('status') }}</div>
        </div>
      </div>
    </section>

    <div class="grid gap-7 2xl:grid-cols-[minmax(0,1.5fr)_minmax(330px,.7fr)]">
      <div class="space-y-7">
        <!-- Hardware -->
        <AppCard variant="plain" as="section" class="panel">
          <div class="section-head">
            <div>
              <AppText variant="plain" class="eyebrow">{{ $t('liveHardware') }}</AppText>
              <AppText variant="plain" as="h2" class="section-title">{{ $t('yourDevices') }}</AppText>
            </div>
            <NuxtLink to="/hardware" class="text-xs font-semibold text-emerald-300 hover:text-emerald-200">{{ $t('manageHardware') }}</NuxtLink>
          </div>
          <div v-if="hardware.length" class="grid gap-3 md:grid-cols-2 2xl:grid-cols-3">
            <AppCard variant="plain" as="article" v-for="device in hardware" :key="device.id" class="device-card">
              <div class="flex items-start justify-between gap-3">
                <div class="flex min-w-0 items-center gap-3">
                  <div class="device-icon" :class="device.value ? 'device-icon-on' : ''">
                    {{ hardwareDefinition(device)?.icon || '⌁' }}
                  </div>
                  <div class="min-w-0">
                    <AppText variant="plain" class="truncate text-sm font-semibold">{{ device.name }}</AppText>
                    <AppText variant="plain" class="mt-1 truncate text-[10px] uppercase tracking-wider text-slate-500">
                      {{ hardwareDefinition(device)?.name || device.kind }}<template v-if="device.pins?.length || device.pin != null"> {{ $t('bcm') }} {{ (device.pins?.length ? device.pins : [device.pin]).join(', ') }}</template>
                    </AppText>
                  </div>
                </div>
                <i class="mt-1 size-2 shrink-0 rounded-full" :class="device.available === false ? 'bg-rose-400' : 'bg-emerald-300'" />
              </div>
              <AppText variant="plain" class="mt-5 text-lg font-semibold" :class="[
                'outputs' in (hardwareDefinition(device)?.status ?? {}) ? 'whitespace-pre-wrap wrap-anywhere' : 'truncate',
                device.error || device.sensor_error ? 'text-rose-300' : device.value ? 'text-emerald-200' : 'text-slate-200',
              ]" :title="device.error || device.sensor_error || undefined">{{ statusText($t, device, store.board, $i18n.locale) }}</AppText>
              <PluginControls v-if="device.definition" :device="device" />
            </AppCard>
          </div>
          <div v-else class="empty-state">
            <div class="empty-glyph">⌘</div>
            <AppText variant="plain" class="font-medium">{{ $t('nothingConnectedYet') }}</AppText>
            <AppText variant="plain" class="mt-1 text-xs text-slate-500">{{ $t('startBySelectingAPinAndAdding') }}</AppText>
            <NuxtLink to="/hardware" class="mt-4 text-xs font-semibold text-emerald-300">{{ $t('goToPinStudio') }}</NuxtLink>
          </div>
        </AppCard>

        <!-- Sources -->
        <AppCard variant="plain" as="section" class="panel">
          <div class="section-head">
            <div>
              <AppText variant="plain" class="eyebrow">{{ $t('liveData') }}</AppText>
              <AppText variant="plain" as="h2" class="section-title">{{ $t('dataSources') }}</AppText>
            </div>
            <NuxtLink to="/sources" class="text-xs font-semibold text-emerald-300 hover:text-emerald-200">{{ $t('manageSources') }}</NuxtLink>
          </div>
          <div v-if="sources.length" class="grid gap-3 md:grid-cols-2">
            <article v-for="device in sources" :key="device.id" class="rounded-xl border border-white/[.07] bg-white/[.025] p-4">
              <div class="flex items-start justify-between gap-2">
                <AppText variant="plain" class="truncate text-sm font-semibold">{{ device.name }}</AppText>
                <AppBadge variant="plain" class="shrink-0 rounded bg-violet-200/[.08] px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-violet-100">
                  {{ $t('portCount', Object.keys(device.ports || {}).length) }}
                </AppBadge>
              </div>
              <AppText variant="plain" class="mt-2 text-xs text-slate-400">{{ statusText($t, device, store.board, $i18n.locale) }}</AppText>
            </article>
          </div>
          <div v-else class="empty-state py-9">
            <div class="empty-glyph">⇄</div>
            <AppText variant="plain" class="text-sm text-slate-400">{{ $t('noDataSourcesYet') }}</AppText>
            <NuxtLink to="/sources" class="mt-3 text-xs font-semibold text-emerald-300">{{ $t('turnAnApiIntoAutomatableValues') }}</NuxtLink>
          </div>
        </AppCard>
      </div>

      <aside class="space-y-7">
        <!-- Automations -->
        <AppCard variant="plain" as="section" class="panel">
          <div class="section-head">
            <div>
              <AppText variant="plain" class="eyebrow">{{ $t('logicFlow') }}</AppText>
              <AppText variant="plain" as="h2" class="section-title">{{ $t('automations') }}</AppText>
            </div>
            <NuxtLink to="/automations" class="text-xs font-semibold text-emerald-300">{{ $t('viewAll') }}</NuxtLink>
          </div>
          <div v-if="recentWorkflows.length" class="space-y-2">
            <NuxtLink
              v-for="item in recentWorkflows" :key="item.id" :to="{ path: '/automations', query: { workflow: item.id } }"
              class="flex items-center gap-2 rounded-lg border border-white/[.06] bg-white/[.02] px-3 py-2 text-[11px] hover:border-emerald-300/20"
            >
              <span class="min-w-0 flex-1 truncate text-slate-100">{{ item.name }}</span>
              <span class="max-w-1/2 truncate text-slate-400">{{ item.detail }}</span>
              <span v-if="!item.enabled" class="shrink-0 text-slate-400">{{ $t('off') }}</span>
            </NuxtLink>
          </div>
          <div v-else class="empty-state py-9">
            <div class="empty-glyph">⤳</div>
            <AppText variant="plain" class="text-sm text-slate-400">{{ $t('noAutomationsYet') }}</AppText>
            <NuxtLink to="/automations" class="mt-3 text-xs font-semibold text-emerald-300">{{ $t('connectAnInputToAnOutput') }}</NuxtLink>
          </div>
        </AppCard>

        <!-- Activity -->
        <AppCard variant="plain" as="section" class="panel">
          <div class="section-head">
            <div>
              <AppText variant="plain" class="eyebrow">{{ $t('whatHappened') }}</AppText>
              <AppText variant="plain" as="h2" class="section-title">{{ $t('activity') }}</AppText>
            </div>
            <AppBadge variant="plain" v-if="problems" class="rounded-full bg-rose-400/10 px-2 py-0.5 text-[10px] text-rose-300">{{ $t('problemCount', problems) }}</AppBadge>
          </div>
          <ActivityFeed :entries="store.activity" :limit="12" compact />
        </AppCard>
      </aside>
    </div>
  </div>
</template>
