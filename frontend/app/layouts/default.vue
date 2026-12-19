<script setup lang="ts">
import { excludeUnusedWorkflowDevices, exportedDevicePorts, standaloneSources, usePinpilot } from '~/composables/usePinpilot'

const { t } = useI18n()
const { gpioModeLabel } = useGpioModeLabel()

const store = usePinpilot()
const route = useRoute()
const ready = ref(false)
const sidebarCollapsed = ref(false)
const sidebarToggleLabel = computed(() => t(sidebarCollapsed.value ? 'expandSidebar' : 'collapseSidebar'))

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
  try {
    localStorage.setItem('pinpilot.sidebarCollapsed', String(sidebarCollapsed.value))
  } catch {
    // Keep the toggle usable when browser storage is unavailable.
  }
}

const sourceCount = computed(() => standaloneSources(store.devices, store.board).length)
const workflowCount = computed(() => store.workflows.length)
const hardwareCount = computed(() => store.devices.filter((device: any) => (device.pins || []).length > 0).length)
const recordingCount = computed(() => {
  const devices = new Map(excludeUnusedWorkflowDevices(store.devices, store.workflows).map(device => [device.id, device]))
  return store.recordings?.filter(recording =>
    exportedDevicePorts(store.board, devices.get(recording.device_id)).some(port => port.name === recording.port),
  ).length ?? 0
})

const nav = computed(() => [
  { id: 'overview', label: t('overview'), icon: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z', to: '/' },
  { id: 'hardware', label: t('hardware'), icon: 'M6 6h12v12H6z M9 9h6v6H9z M9 3v3m6-3v3m-6 12v3m6-3v3M3 9h3m-3 6h3m12-6h3m-3 6h3', to: '/hardware', count: hardwareCount.value },
  { id: 'sources', label: t('dataSources'), icon: 'M4 8h16m-4-4 4 4-4 4m4 4H4m4-4-4 4 4 4', to: '/sources', count: sourceCount.value },
  { id: 'history', label: t('outputHistory'), icon: 'M3 3v18h18M7 15l4-5 4 3 5-6', to: '/history',
    count: recordingCount.value, countLabel: t('historyRunningCount', recordingCount.value) },
  { id: 'automations', label: t('automations'), icon: 'm13 2-9 12h7l-1 8 10-12h-7z', to: '/automations', count: workflowCount.value },
  { id: 'starter-projects', label: t('starterProjects'), icon: 'M4 7h6l2 2h8v11H4z M12 12v5m-2.5-2.5h5', to: '/starter-projects' },
  { id: 'plugins', label: t('plugins'), icon: 'M9 4a3 3 0 0 1 6 0h5v5a3 3 0 0 0 0 6v5h-5a3 3 0 0 0-6 0H4v-5a3 3 0 0 0 0-6V4z', to: '/plugins' },
  { id: 'settings', label: t('settings'), icon: 'M4 6h5m4 0h7M4 12h9m4 0h3M4 18h3m4 0h9M9 4v4m4 2v4m-6 2v4', to: '/settings' },
  { id: 'diagnostics', label: t('diagnostics'), icon: 'M6 3h9l4 4v14H5V3z M14 3v5h5M8 12h8m-8 4h8', to: '/diagnostics' },
  { id: 'help', label: t('helpGuide.title'), icon: 'M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20zM9 9a3 3 0 1 1 4.3 2.7c-.8.4-1.3 1-1.3 2.3m0 3h.01', to: '/help' },
])

const activeId = computed(() => {
  const path = route.path.split('/').filter(Boolean)[0] || 'overview'
  return nav.value.some(item => item.id === path) ? path : 'overview'
})
const title = computed(() => nav.value.find(item => item.id === activeId.value)?.label || t('overview'))
const pageHelp = computed(() => `/help/${activeId.value}`)

const paletteOpen = ref(false)
const paletteQuery = ref('')
const paletteIndex = ref(0)
const paletteListId = useId()

type PaletteItem = { id: string; label: string; hint: string; group: string; run: () => void }
const paletteItems = computed<PaletteItem[]>(() => {
  const items: PaletteItem[] = nav.value.map(item => ({
    id: `nav-${item.id}`, label: item.label, hint: t('section'), group: t('goTo'),
    run: () => navigateTo(item.to),
  }))
  for (const device of store.devices) {
    items.push({
      id: `device-${device.id}`,
      label: device.name,
      hint: (device.pins || []).length ? `BCM ${(device.pins || [device.pin]).join(', ')}` : t('dataSource'),
      group: t('devices'),
      run: () => navigateTo((device.pins || []).length ? '/hardware' : '/sources'),
    })
  }
  for (const workflow of store.workflows) {
    items.push({ id: `workflow-${workflow.id}`, label: workflow.draft.name,
      hint: workflow.enabled ? t('published') : t('draftOrPaused'), group: t('automations'),
      run: () => navigateTo({ path: '/automations', query: { workflow: workflow.id } }) })
  }
  return items
})
const filteredPalette = computed(() => {
  const query = paletteQuery.value.trim().toLowerCase()
  if (!query) return paletteItems.value.slice(0, 12)
  return paletteItems.value
    .filter(item => `${item.label} ${item.hint} ${item.group}`.toLowerCase().includes(query))
    .slice(0, 12)
})
const activePaletteItem = computed(() => filteredPalette.value[paletteIndex.value])
const activePaletteId = computed(() => activePaletteItem.value ? paletteOptionId(paletteIndex.value) : undefined)

function paletteOptionId(index: number) {
  return `${paletteListId}-option-${index}`
}

function openPalette() {
  paletteOpen.value = true
  paletteQuery.value = ''
  paletteIndex.value = 0
}
function closePalette() {
  paletteOpen.value = false
}
function runPaletteItem(item: PaletteItem) {
  closePalette()
  void item.run()
}
function onPaletteKey(event: KeyboardEvent) {
  if (event.isComposing || !activePaletteItem.value) return
  if (event.key === 'ArrowDown') {
    event.preventDefault()
    paletteIndex.value = Math.min(paletteIndex.value + 1, filteredPalette.value.length - 1)
  } else if (event.key === 'ArrowUp') {
    event.preventDefault()
    paletteIndex.value = Math.max(paletteIndex.value - 1, 0)
  } else if (event.key === 'Enter') {
    event.preventDefault()
    runPaletteItem(activePaletteItem.value)
    return
  } else {
    return
  }
  void nextTick(() => document.getElementById(paletteOptionId(paletteIndex.value))?.scrollIntoView({ block: 'nearest' }))
}
watch(paletteQuery, async () => {
  paletteIndex.value = 0
  await nextTick()
  const list = document.getElementById(paletteListId)
  if (list) list.scrollTop = 0
})
watch(filteredPalette, items => {
  paletteIndex.value = Math.min(paletteIndex.value, Math.max(0, items.length - 1))
})

function onGlobalKey(event: KeyboardEvent) {
  if (event.defaultPrevented || event.repeat || event.isComposing) return
  if (!(event.metaKey || event.ctrlKey) || event.key.toLowerCase() !== 'k') return
  if (!paletteOpen.value && document.querySelector('[data-app-modal]')) return
  event.preventDefault()
  paletteOpen.value ? closePalette() : openPalette()
}

onMounted(async () => {
  try {
    sidebarCollapsed.value = localStorage.getItem('pinpilot.sidebarCollapsed') === 'true'
  } catch {
    // Use the default layout when browser storage is unavailable.
  }
  window.addEventListener('keydown', onGlobalKey)
  try {
    const session = await store.checkSession()
    if (session.setup_required) { await navigateTo('/setup'); return }
    if (!session.authenticated) { await navigateTo('/login'); return }
    await store.load()
    store.connectLive()
    ready.value = true
  } catch {
    store.error = t('couldNotVerifyYourSessionWithThe')
    ready.value = true
  }
})
onBeforeUnmount(() => window.removeEventListener('keydown', onGlobalKey))
const appMark = useAppMark()
</script>

<template>
  <div class="flex min-h-dvh flex-col lg:grid lg:grid-cols-[var(--sidebar-width)_minmax(0,1fr)] lg:transition-[grid-template-columns] lg:duration-200 lg:ease-out"
    :style="{ '--sidebar-width': sidebarCollapsed ? '72px' : '252px' }">
    <aside class="border-b border-white/[.08] bg-sidebar lg:fixed lg:inset-y-0 lg:left-0 lg:z-20 lg:flex lg:w-[var(--sidebar-width)] lg:flex-col lg:overflow-x-clip lg:border-b-0 lg:border-r lg:transition-[width] lg:duration-200 lg:ease-out">
      <div class="flex items-center justify-between gap-2 px-5 py-5 lg:px-3 lg:py-7" :class="{ 'lg:justify-center': sidebarCollapsed }">
        <div class="flex items-center gap-3" :class="{ 'lg:hidden': sidebarCollapsed }">
          <img :src="appMark" alt="" class="size-10 shrink-0">
          <div>
            <AppText variant="plain" class="text-sm font-bold tracking-wide">PinPilot</AppText>
            <AppText variant="plain" class="mt-0.5 text-[10px] uppercase tracking-[.2em] text-slate-500">{{ $t('hardwareWorkspace') }}</AppText>
          </div>
        </div>
        <AppButton variant="plain" type="button" class="hidden size-8 shrink-0 place-items-center rounded-lg text-slate-400 transition-colors hover:bg-white/[.06] hover:text-white lg:grid"
          :aria-label="sidebarToggleLabel" :title="sidebarToggleLabel" :aria-expanded="!sidebarCollapsed"
          @click="toggleSidebar">
          <svg aria-hidden="true" class="size-4" viewBox="0 0 24 24" fill="none" stroke="currentColor"
            stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" :class="{ 'rotate-180': sidebarCollapsed }">
            <path d="m15 6-6 6 6 6" />
          </svg>
        </AppButton>
      </div>

      <nav class="flex gap-1 overflow-x-auto px-3 pb-3 lg:block lg:flex-1 lg:space-y-1 lg:px-3">
        <NuxtLink
          v-for="item in nav" :key="item.id" :to="item.to"
          class="workspace-nav-link group flex shrink-0 items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm transition lg:w-full"
          :class="[activeId === item.id ? 'bg-emerald-300/10 font-semibold text-emerald-200 ring-1 ring-inset ring-emerald-300/10' : 'text-slate-400 hover:bg-white/[.04] hover:text-white', { 'lg:justify-center lg:px-0': sidebarCollapsed }]"
          :title="sidebarCollapsed ? item.label : undefined"
        >
          <svg
            aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
            stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"
            class="mx-0.5 size-5 shrink-0" :class="activeId === item.id ? 'text-emerald-300' : 'text-slate-500 group-hover:text-current'"
          >
            <path :d="item.icon" />
          </svg>
          <span :class="{ 'lg:sr-only': sidebarCollapsed }">{{ item.label }}</span>
          <AppBadge variant="plain" v-if="item.count" :title="item.countLabel" class="ml-auto min-w-5 rounded-md bg-white/[.06] px-1.5 py-0.5 text-center text-[10px] tabular-nums text-slate-400"
            :class="{ 'lg:hidden': sidebarCollapsed }">
            <template v-if="item.countLabel"><span aria-hidden="true">{{ item.count }}</span><span class="sr-only">{{ item.countLabel }}</span></template>
            <template v-else>{{ item.count }}</template>
          </AppBadge>
        </NuxtLink>
      </nav>

      <div class="hidden p-4 lg:block">
        <div v-if="!sidebarCollapsed" class="rounded-2xl border border-white/[.08] bg-white/[.025] p-4">
          <div class="flex items-center justify-between">
            <span class="text-xs text-slate-400">{{ $t('gpioRuntime') }}</span>
            <span class="flex items-center gap-1.5 text-[10px]" :class="store.connected ? 'text-emerald-300' : 'text-slate-500'">
              <i class="size-1.5 rounded-full" :class="store.connected ? 'bg-emerald-300' : 'bg-slate-600'" />{{ store.connected ? $t('live2') : $t('offline2') }}
            </span>
          </div>
          <AppText variant="plain" class="mt-3 text-sm font-semibold capitalize">{{ $t('gpioModeValue', [gpioModeLabel(store.gpioMode)]) }}</AppText>
          <AppText variant="plain" class="mt-1 text-[11px] leading-relaxed text-slate-500">{{ store.board?.name || $t('boardLoading') }}</AppText>
        </div>
        <div class="flex items-center border-t border-white/[.07] pt-4"
          :class="sidebarCollapsed ? 'justify-center' : 'mt-4 justify-between'">
          <div v-if="!sidebarCollapsed">
            <AppText variant="plain" class="text-xs font-medium">{{ store.user?.username }}</AppText>
            <AppText variant="plain" class="mt-0.5 text-[10px] text-slate-600">{{ $t('administrator') }}</AppText>
          </div>
          <AppButton variant="plain" type="submit" class="text-slate-500 hover:text-rose-300" :aria-label="$t('signOut')" :title="$t('signOut')" @click="store.logout().then(() => navigateTo('/login'))">
            <svg aria-hidden="true" class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <path d="M10 4H4v16h6m-2-8h12m-4-4 4 4-4 4" />
            </svg>
          </AppButton>
        </div>
      </div>
    </aside>

    <div class="flex min-w-0 flex-1 flex-col lg:col-start-2">
      <header class="sticky top-0 z-10 flex min-h-14 items-center justify-between gap-4 border-b border-white/[.08] bg-canvas/90 px-3 py-2 backdrop-blur-xl md:px-4 xl:px-5">
        <AppText variant="plain" as="h1" class="text-lg font-semibold tracking-tight">{{ title }}</AppText>
        <div class="flex items-center gap-2 md:gap-3">
          <NuxtLink :to="pageHelp" :aria-label="$t('helpGuide.page')" :title="$t('helpGuide.page')"
            class="grid size-9 shrink-0 place-items-center rounded-full text-slate-400 hover:bg-white/[.06] hover:text-slate-100">
            <svg aria-hidden="true" class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor"
              stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="9" />
              <path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 2.5-3 4m.1 3h.01" />
            </svg>
          </NuxtLink>
          <AppButton variant="plain" type="submit" :aria-label="$t('search')" class="flex items-center gap-2 rounded-full border border-white/[.08] bg-white/[.025] px-3 py-2 text-xs text-slate-400 hover:border-white/15 hover:text-slate-200" @click="openPalette">
            <span class="hidden sm:inline">{{ $t('search') }}</span>
            <AppBadge variant="plain" class="rounded border border-white/10 bg-white/[.04] px-1.5 py-0.5 font-mono text-[10px]">⌘K</AppBadge>
          </AppButton>
          <AppBadge variant="plain" class="flex items-center gap-2 rounded-full border border-white/[.08] bg-white/[.025] px-3 py-2 text-xs text-slate-400 lg:hidden">
            <i class="size-1.5 rounded-full" :class="store.connected ? 'bg-emerald-300 shadow-[0_0_9px_var(--brand)]' : 'bg-slate-600'" />
            <span class="sr-only sm:not-sr-only">{{ store.connected ? $t('liveUpdates') : $t('connecting') }}</span>
          </AppBadge>
        </div>
      </header>

      <main class="w-full flex-1 px-3 py-3 md:px-4 xl:px-5">
        <div v-if="store.error" class="mb-5 flex items-center justify-between rounded-xl border border-rose-400/25 bg-rose-400/[.07] px-4 py-3 text-sm text-rose-200">
          <ErrorNotice :message="store.error" /><AppButton variant="plain" type="submit" class="ml-3 underline" @click="store.load()">{{ $t('retry') }}</AppButton>
        </div>
        <div v-if="store.actionError" class="mb-5 flex items-start justify-between gap-3 rounded-xl border border-rose-400/25 bg-rose-400/[.07] px-4 py-3">
          <ErrorNotice :message="store.actionError" />
          <AppButton variant="plain" type="button" class="shrink-0 text-sm underline" @click="store.actionError = ''">{{ $t('errorHelp.dismiss') }}</AppButton>
        </div>
        <slot :ready="ready" />
        <div v-if="!ready" class="grid place-items-center py-24 text-sm text-slate-500">{{ $t('connectingToPinpilot') }}</div>
      </main>
    </div>

    <AppConfirmation />
    <AppModalTransition>
      <AppModal v-if="paletteOpen" dismiss-on-backdrop :aria-label="$t('commandPalette')"
        class="mt-[8vh] w-full max-w-xl self-start overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl"
        @dismiss="closePalette">
        <AppInput variant="plain"
          v-model="paletteQuery" data-modal-focus role="combobox" aria-expanded="true" aria-autocomplete="list"
          :aria-label="$t('jumpToASectionDeviceOrAutomation')" :aria-controls="paletteListId" :aria-activedescendant="activePaletteId"
          class="w-full border-0 border-b border-white/[.08] bg-transparent px-4 py-4 text-sm text-white outline-none placeholder:text-slate-500 focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-emerald-300/50"
          :placeholder="$t('jumpToASectionDeviceOrAutomation')"
          @keydown="onPaletteKey"
         />
        <div :id="paletteListId" role="listbox" :aria-label="$t('commandPalette')" class="max-h-80 overflow-y-auto p-2">
          <AppButton variant="plain"
            v-for="(item, index) in filteredPalette" :id="paletteOptionId(index)" :key="item.id"
            type="button" role="option" tabindex="-1" :aria-selected="index === paletteIndex"
            class="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm"
            :class="index === paletteIndex ? 'bg-emerald-300/10 text-emerald-100' : 'text-slate-300 hover:bg-white/[.05]'"
            @mousedown.prevent @click="runPaletteItem(item)" @mousemove="paletteIndex = index"
          >
            <span class="truncate">{{ item.label }}</span>
            <span class="shrink-0 text-[10px] uppercase tracking-wider text-slate-500">{{ item.group }} · {{ item.hint }}</span>
          </AppButton>
        </div>
        <AppText variant="plain" v-if="!filteredPalette.length" role="status" class="px-3 pb-6 pt-2 text-center text-xs text-slate-500">{{ $t('nothingMatches', [paletteQuery]) }}</AppText>
      </AppModal>
    </AppModalTransition>
  </div>
</template>
