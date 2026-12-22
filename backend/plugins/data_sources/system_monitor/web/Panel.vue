<script setup>
import { computed } from 'vue'
const { AppAlert, AppBadge, AppButton, AppCard, AppEmptyState, AppStat, AppText, AppToast, useSourcePanel, AppProgress } = window.PinPilotUI
const panel = useSourcePanel()
const { t } = panel

const metrics = computed(() => [
  { key: 'cpu_percent', label: t('cpu') },
  { key: 'memory_percent', label: t('memory'), detail: bytes(panel.ports.memory_available_bytes) + ' · ' + t('memoryFree') },
  { key: 'disk_percent', label: t('disk'), detail: bytes(panel.ports.disk_free_bytes) + ' · ' + t('diskFree') },
])
function number(value, digits = 1) {
  return typeof value === 'number' ? new Intl.NumberFormat(panel.locale, { maximumFractionDigits: digits }).format(value) : '—'
}
function bytes(value) {
  if (typeof value !== 'number') return '—'
  const units = ['B', 'KiB', 'MiB', 'GiB', 'TiB', 'PiB']
  let unit = 0
  while (value >= 1024 && unit < units.length - 1) { value /= 1024; unit++ }
  return number(value) + ' ' + units[unit]
}
const uptime = computed(() => {
  const seconds = panel.ports.uptime_seconds
  if (typeof seconds !== 'number') return '—'
  return [Math.floor(seconds / 86400) + ' ' + t('days'), Math.floor(seconds % 86400 / 3600) + ' ' + t('hours'),
    Math.floor(seconds % 3600 / 60) + ' ' + t('minutes')].join(' ')
})
async function refresh() {
  const result = await panel.run('read')
  if (result) panel.ports = result
}
</script>

<template>
  <main class="source-workspace" :aria-busy="panel.busy">
    <header class="source-header">
      <div>
        <AppText as="h1" variant="heading">{{ t('title') }}</AppText>
        <AppText variant="muted">{{ t('subtitle') }}</AppText>
      </div>
      <AppBadge :tone="!panel.available ? 'danger' : 'neutral'" :label="t(!panel.ready || panel.busy ? 'working' : panel.available ? 'ready' : 'unavailable')" />
    </header>
    <AppAlert v-if="panel.error || panel.sourceError" :key="panel.error || panel.sourceError" urgent :message="panel.error || panel.sourceError" :dismiss-label="t('dismiss')" @dismiss="panel.dismissError()" />
    <AppAlert v-else-if="!panel.available" urgent :message="t('offlineNotice')" />
    <AppToast v-if="panel.completed && !panel.error && !panel.sourceError" :message="t('success')" :duration="3500" @dismiss="panel.completed = false" />
    <div class="source-actions">
      <AppStat :label="t('diskPath')" :value="panel.options.disk_path || '/'" />
      <AppButton variant="primary" :disabled="panel.disabled" @click="refresh">{{ t('read') }}</AppButton>
    </div>
    <div class="source-grid" aria-live="polite">
      <AppCard v-for="metric in metrics" :key="metric.key">
        <AppText variant="muted">{{ metric.label }}</AppText>
        <div class="monitor-value source-number">{{ number(panel.ports[metric.key]) }}<span v-if="panel.ports[metric.key] != null">%</span></div>
        <AppProgress :label="metric.label" :value="panel.ports[metric.key]" :tone="panel.ports[metric.key] >= 90 ? 'danger' : panel.ports[metric.key] >= 75 ? 'warning' : 'accent'" />
        <AppText v-if="metric.detail" variant="muted">{{ metric.detail }}</AppText>
      </AppCard>
    </div>
    <div class="source-split">
      <AppCard :title="t('uptime')">
        <div class="monitor-value source-number">{{ uptime }}</div>
      </AppCard>
      <AppCard :title="t('network')" :description="t('cumulative')">
        <div class="source-grid">
          <AppStat :label="t('rx')" :value="bytes(panel.ports.rx_bytes)" />
          <AppStat :label="t('tx')" :value="bytes(panel.ports.tx_bytes)" />
        </div>
      </AppCard>
    </div>
  </main>
</template>
<style>
.monitor-value { font-size: clamp(1.7rem, 4vw, 2.8rem); line-height: 1.15; font-weight: 650; color: var(--pp-text); overflow-wrap: anywhere; }
.monitor-value span { color: var(--pp-mutedText); font-size: .55em; margin-inline-start: .2em; }
</style>

