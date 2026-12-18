<script setup lang="ts">
import type { ActivityEntry } from '~/composables/usePinpilot'

const { locale, t } = useI18n()

/**
 * What actually happened, newest first.
 *
 * This is the panel you want at 2am when an automation silently did not run.
 * Entries arrive over the socket as they happen, so it updates live.
 */
const props = withDefaults(defineProps<{
  entries: ActivityEntry[]
  limit?: number
  compact?: boolean
}>(), { limit: 40, compact: false })

const filter = ref<'all' | 'error' | 'workflow'>('all')

const filtered = computed(() => {
  const list = props.entries.filter(entry => {
    if (filter.value === 'error') return entry.level === 'error' || entry.level === 'warn'
    if (filter.value === 'workflow') return entry.kind === 'workflow'
    return true
  })
  return list.slice(0, props.limit)
})

const counts = computed(() => ({
  all: props.entries.length,
  errors: props.entries.filter(entry => entry.level === 'error' || entry.level === 'warn').length,
  workflows: props.entries.filter(entry => entry.kind === 'workflow').length,
}))

function timeLabel(at: number): string {
  const seconds = Math.max(0, Math.round(Date.now() / 1000 - at))
  if (seconds < 5) return t('justNow')
  if (seconds < 60) return t('valueSAgo', [seconds])
  if (seconds < 3600) return t('valueMAgo', [Math.round(seconds / 60)])
  if (seconds < 86400) return t('valueHAgo', [Math.round(seconds / 3600)])
  return new Date(at * 1000).toLocaleDateString(locale.value)
}

function levelClass(level: string): string {
  if (level === 'error') return 'bg-rose-400'
  if (level === 'warn') return 'bg-amber-300'
  return 'bg-emerald-300'
}

function kindGlyph(kind: string): string {
  if (kind === 'workflow') return '⤳'
  if (kind === 'webhook') return '↗'
  if (kind === 'event') return '◉'
  return '·'
}

// Re-render the relative timestamps periodically so "12s ago" does not go stale.
const tick = ref(0)
let timer: ReturnType<typeof setInterval> | null = null
onMounted(() => { timer = setInterval(() => { tick.value++ }, 15000) })
onBeforeUnmount(() => { if (timer) clearInterval(timer) })
const now = computed(() => tick.value)
</script>

<template>
  <div>
    <div class="mb-3 flex flex-wrap items-center gap-2">
      <AppButton variant="plain" type="submit"
        v-for="option in [{ id: 'all', label: $t('allActivity', [counts.all]) }, { id: 'workflow', label: $t('automationActivity', [counts.workflows]) }, { id: 'error', label: $t('problemActivity', [counts.errors]) }]"
        :key="option.id"
        class="rounded-lg px-2.5 py-1 text-[11px] transition"
        :class="filter === option.id ? 'bg-emerald-300/10 font-semibold text-emerald-200' : 'text-slate-400 hover:bg-white/[.04]'"
        @click="filter = option.id as any"
      >{{ option.label }}</AppButton>
      <span class="ml-auto text-[10px] text-slate-600">{{ now >= 0 ? $t('live') : '' }}</span>
    </div>

    <div v-if="filtered.length" class="space-y-1.5" :class="compact && 'max-h-72 overflow-y-auto pr-1'">
      <div
        v-for="entry in filtered" :key="entry.id"
        class="flex items-start gap-2.5 rounded-lg border border-white/[.05] bg-white/[.02] px-3 py-2"
      >
        <AppBadge variant="plain" class="mt-1.5 size-1.5 shrink-0 rounded-full" :class="levelClass(entry.level)" />
        <div class="min-w-0 flex-1">
          <AppText variant="plain" class="text-xs leading-5 text-slate-200">
            <span class="mr-1.5 text-slate-500">{{ kindGlyph(entry.kind) }}</span>{{ entry.message }}
          </AppText>
          <AppText variant="plain" class="mt-0.5 flex flex-wrap items-center gap-2 text-[10px] text-slate-600">
            <span>{{ timeLabel(entry.at) }}</span>
            <AppBadge variant="plain" v-if="entry.detail?.test" class="rounded bg-amber-300/10 px-1.5 text-amber-200">{{ $t('test2') }}</AppBadge>
          </AppText>
        </div>
      </div>
    </div>
    <div v-else class="empty-state py-8">
      <div class="empty-glyph">◷</div>
      <AppText variant="plain" class="text-sm text-slate-400">{{ filter === 'all' ? $t('nothingHasHappenedYet') : $t('nothingMatchesThisFilter') }}</AppText>
      <AppText variant="plain" class="mt-1 max-w-xs text-xs text-slate-500">{{ $t('eventsAutomationRunsAndWebhookDeliveriesAppear') }}</AppText>
    </div>
  </div>
</template>
