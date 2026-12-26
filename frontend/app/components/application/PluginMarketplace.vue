<script setup lang="ts">
type Listing = {
  plugin_id: string
  name: Record<string, string>
  description: Record<string, string>
  category: string
  version: string
  sha256?: string
  repairable?: boolean
  bundled_update?: boolean
  requires_pinpilot?: string | null
  status: 'available' | 'update' | 'installed' | 'incompatible' | 'bundled'
}

const props = defineProps<{ updates: boolean }>()
const busy = defineModel<boolean>('busy', { required: true })
const { locale, t } = useI18n()
const { ask } = useAppConfirm()
const store = usePinpilot()
const bundledItems = ref<Listing[]>([])
const remoteItems = ref<Listing[]>([])
const items = computed(() => {
  const bundledIds = new Set(bundledItems.value.map(item => item.plugin_id))
  const updates = new Map(remoteItems.value.filter(item => item.bundled_update && item.status === 'update')
    .map(item => [item.plugin_id, item]))
  return [
    ...bundledItems.value.map(item => ({ ...item, ...updates.get(item.plugin_id) })),
    ...remoteItems.value.filter(item => !bundledIds.has(item.plugin_id) && !item.bundled_update),
  ]
})
const query = ref('')
const category = ref('all')
const status = ref('all')
const loading = ref(false)
const error = ref('')
const notice = ref('')
const active = ref('')
let catalogRequest: AbortController | undefined
const categories = computed(() => [
  { value: 'all', label: t('market.all') },
  { value: 'hardware', label: t('hardwarePlugins') },
  { value: 'hardware_interfaces', label: t('hardwareInterfaces') },
  { value: 'data_sources', label: t('dataSources') },
])
const statuses = computed(() => [
  { value: 'all', label: t(props.updates ? 'market.allOrigins' : 'market.allStatuses') },
  { value: 'bundled', label: t('market.bundled') },
  ...(props.updates
    ? [{ value: 'external', label: t('market.external') }]
    : [
        { value: 'available', label: t('market.availableToInstall') },
        { value: 'installed', label: t('market.installed') },
        { value: 'update', label: t('market.updateAvailable') },
        { value: 'incompatible', label: t('market.incompatible') },
      ]),
])
const isBundled = (item: Listing) => item.status === 'bundled' || item.bundled_update
const local = (texts: Record<string, string>) => texts[locale.value] || texts.en
const search = computed(() => query.value.trim().toLowerCase())
const matches = computed(() => items.value.filter(item =>
  (!props.updates || item.status === 'update') &&
  (category.value === 'all' || category.value === item.category) &&
  (status.value === 'all' || status.value === item.status ||
    (status.value === 'bundled' && isBundled(item)) ||
    (status.value === 'external' && !isBundled(item))) &&
  [item.plugin_id, local(item.name), local(item.description)].join(' ')
    .toLowerCase().includes(search.value)
))

const { page, pages, pageItems } = usePluginPagination(matches, [search, category, status])

async function load(refresh = false) {
  catalogRequest?.abort()
  const request = new AbortController()
  catalogRequest = request
  loading.value = true
  error.value = ''
  if (refresh) notice.value = ''
  const [remote, bundled] = await Promise.allSettled([
    $fetch<Listing[]>('/api/marketplace', { query: { refresh }, signal: request.signal })
      .then(value => { if (!request.signal.aborted) remoteItems.value = value }),
    $fetch<Listing[]>('/api/marketplace/bundled', { signal: request.signal })
      .then(value => { if (!request.signal.aborted) bundledItems.value = value }),
  ])
  if (request.signal.aborted) return
  error.value = [
    remote.status === 'rejected' ? t('market.failed') : '',
    bundled.status === 'rejected' ? t('market.bundledFailed') : '',
  ].filter(Boolean).join(' ')
  loading.value = false
}

async function install(item: Listing, repair = false) {
  if (!(await ask({
    title: repair ? local(item.name) : t('market.confirm', [local(item.name), item.version]),
    description: t(repair ? 'market.repairWarning' : 'market.warning'),
    action: t(repair ? 'market.repair' : 'market.' + item.status),
  }))) return
  busy.value = true
  active.value = item.plugin_id
  error.value = notice.value = ''
  try {
    const path = '/api/marketplace/' + encodeURIComponent(item.plugin_id)
    if (repair) {
      await $fetch(path + '/repair', { method: 'POST' })
    } else {
      await $fetch(path + '/install', { method: 'POST', query: { sha256: item.sha256 } })
    }
    await store.load()
    notice.value = repair ? t('market.repaired', [local(item.name)]) : t('market.done', [local(item.name), item.version])
    void load()
  } catch (failure) {
    error.value = (failure as { data?: { detail?: string } }).data?.detail || t(repair ? 'market.repairFailed' : 'couldNotInstallThisPlugin')
  } finally {
    busy.value = false
    active.value = ''
  }
}

onMounted(() => load())
onBeforeUnmount(() => catalogRequest?.abort())
</script>

<template>
  <AppCard class="panel mt-4 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <AppText as="h3" class="font-semibold">{{ $t('market.official') }}</AppText>
      <AppButton :disabled="loading || busy" @click="load(true)">{{ $t('market.refresh') }}</AppButton>
    </div>
    <div class="flex flex-wrap items-start gap-3" data-select-overlay>
      <AppInput v-model="query" type="search" class="mt-0! w-full min-h-[2.7rem] sm:w-56!" :placeholder="$t('searchPlugins')" :aria-label="$t('searchPlugins')" />
      <AppSelect v-model="category" class="mt-0! w-full sm:w-48!" :label="$t('pluginCategory')" :options="categories" />
      <AppSelect v-model="status" class="mt-0! w-full sm:w-48!" :label="$t(updates ? 'market.origin' : 'market.status')" :options="statuses" />
    </div>
    <AppText v-if="notice" role="status" class="text-emerald-300">{{ notice }}</AppText>
    <AppText v-if="error" role="alert" class="text-rose-300">{{ error }}</AppText>
    <AppText v-if="loading" role="status">{{ $t('working') }}</AppText>
    <AppText v-else-if="!matches.length && !error" class="empty-state py-8">
      {{ updates && !search && category === 'all' && status === 'all' ? $t('market.current') : $t('market.empty') }}
    </AppText>
    <div v-for="item in pageItems" :key="item.plugin_id" class="flex flex-wrap items-center gap-4 border-t border-white/10 pt-4">
      <div class="min-w-0 flex-1 basis-64">
        <AppText class="font-semibold">{{ local(item.name) }}</AppText>
        <AppText variant="muted" class="mt-1 text-sm">{{ local(item.description) }}</AppText>
        <AppText class="mt-2 text-xs text-slate-400">
          {{ categories.find(c => c.value === item.category)?.label }} ·
          <template v-if="item.status === 'update'">v{{ store.plugins.find(p => p.plugin_id === item.plugin_id)?.version }} → </template>
          v{{ item.version }}
          <template v-if="isBundled(item)"> · {{ $t('market.bundled') }}</template>
        </AppText>
        <AppText v-if="item.requires_pinpilot" variant="muted" class="mt-1 text-xs">
          {{ $t('pluginRequiresPinpilot', [item.requires_pinpilot]) }}
        </AppText>
      </div>
      <AppButton v-if="['available', 'update'].includes(item.status)" variant="primary" :disabled="busy || loading" @click="install(item)">
        {{ active === item.plugin_id ? $t('working') : $t('market.' + item.status) }}
      </AppButton>
      <AppButton v-if="item.repairable && !updates" :disabled="busy" @click="install(item, true)">
        {{ active === item.plugin_id ? $t('working') : $t('market.repair') }}
      </AppButton>
      <AppText v-if="['installed', 'incompatible'].includes(item.status)" variant="muted">{{ $t('market.' + item.status) }}</AppText>
    </div>
    <AppPagination
      v-if="pages > 1"
      v-model="page"
      class="justify-center"
      :pages="pages"
      :label="$t('market.pagination')"
      :previous-label="$t('market.previousPage')"
      :next-label="$t('market.nextPage')"
    />
  </AppCard>
</template>
