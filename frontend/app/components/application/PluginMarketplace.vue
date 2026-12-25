<script setup lang="ts">
type Listing = {
  plugin_id: string
  name: Record<string, string>
  description: Record<string, string>
  category: string
  version: string
  sha256: string
  requires_pinpilot?: string | null
  status: 'available' | 'update' | 'installed' | 'incompatible'
}

const props = defineProps<{ updates: boolean }>()
const busy = defineModel<boolean>('busy', { required: true })
const { locale, t } = useI18n()
const { ask } = useAppConfirm()
const store = usePinpilot()
const items = ref<Listing[]>([])
const query = ref('')
const category = ref('all')
const loading = ref(false)
const error = ref('')
const notice = ref('')
const active = ref('')
const categories = computed(() => [
  { value: 'all', label: t('market.all') },
  { value: 'hardware', label: t('hardwarePlugins') },
  { value: 'hardware_interfaces', label: t('hardwareInterfaces') },
  { value: 'data_sources', label: t('dataSources') },
])
const local = (texts: Record<string, string>) => texts[locale.value] || texts.en
const visible = computed(() => items.value.filter(item =>
  (!props.updates || item.status === 'update') &&
  (category.value === 'all' || category.value === item.category) &&
  [item.plugin_id, local(item.name), local(item.description)].join(' ')
    .toLowerCase().includes(query.value.trim().toLowerCase())
))

async function load(refresh = false) {
  loading.value = true
  error.value = ''
  if (refresh) notice.value = ''
  try {
    items.value = await $fetch<Listing[]>('/api/marketplace', { query: { refresh } })
  } catch {
    error.value = t('market.failed')
  } finally {
    loading.value = false
  }
}

async function install(item: Listing) {
  if (!(await ask({
    title: t('market.confirm', [local(item.name), item.version]),
    description: t('market.warning'),
    action: t('market.' + item.status),
  }))) return
  busy.value = true
  active.value = item.plugin_id
  error.value = notice.value = ''
  try {
    await $fetch('/api/marketplace/' + encodeURIComponent(item.plugin_id) + '/install', {
      method: 'POST', query: { sha256: item.sha256 },
    })
    await store.load()
    notice.value = t('market.done', [local(item.name), item.version])
    await load()
  } catch (failure) {
    error.value = (failure as { data?: { detail?: string } }).data?.detail || t('couldNotInstallThisPlugin')
  } finally {
    busy.value = false
    active.value = ''
  }
}

onMounted(() => load())
</script>

<template>
  <AppCard class="panel mt-4 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <AppText as="h3" class="font-semibold">{{ $t('market.official') }}</AppText>
      <AppButton :disabled="loading || busy" @click="load(true)">{{ $t('market.refresh') }}</AppButton>
    </div>
    <div class="grid gap-3 sm:grid-cols-[1fr_15rem]">
      <AppInput v-model="query" type="search" class="field-control" :placeholder="$t('searchPlugins')" :aria-label="$t('searchPlugins')" />
      <AppSelect v-model="category" :label="$t('pluginCategory')" :options="categories" />
    </div>
    <AppText v-if="notice" role="status" class="text-emerald-300">{{ notice }}</AppText>
    <AppText v-if="error" role="alert" class="text-rose-300">{{ error }}</AppText>
    <AppText v-if="loading" role="status">{{ $t('working') }}</AppText>
    <AppText v-else-if="!visible.length && !error" class="empty-state py-8">
      {{ updates && !query && category === 'all' ? $t('market.current') : $t('market.empty') }}
    </AppText>
    <div v-for="item in visible" :key="item.plugin_id" class="flex flex-wrap items-center gap-4 border-t border-white/10 pt-4">
      <div class="min-w-0 flex-1 basis-64">
        <AppText class="font-semibold">{{ local(item.name) }}</AppText>
        <AppText variant="muted" class="mt-1 text-sm">{{ local(item.description) }}</AppText>
        <AppText class="mt-2 text-xs text-slate-400">
          {{ categories.find(c => c.value === item.category)?.label }} ·
          <template v-if="item.status === 'update'">v{{ store.plugins.find(p => p.plugin_id === item.plugin_id)?.version }} → </template>
          v{{ item.version }}
        </AppText>
        <AppText v-if="item.requires_pinpilot" variant="muted" class="mt-1 text-xs">
          {{ $t('pluginRequiresPinpilot', [item.requires_pinpilot]) }}
        </AppText>
      </div>
      <AppButton v-if="['available', 'update'].includes(item.status)" variant="primary" :disabled="busy || loading" @click="install(item)">
        {{ active === item.plugin_id ? $t('working') : $t('market.' + item.status) }}
      </AppButton>
      <AppText v-else variant="muted">{{ $t('market.' + item.status) }}</AppText>
    </div>
  </AppCard>
</template>
