<script setup lang="ts">
import { usePinpilot, type PluginSummary } from '~/composables/usePinpilot'
import type { PluginDraft } from '~/utils/pluginDevelopment'

const { t } = useI18n()

const store = usePinpilot()
const { ask } = useAppConfirm()
const busy = ref(false)
const flash = ref('')
const pluginFile = ref<File | null>(null)
const selectedPlugin = ref<PluginSummary | null>(null)
const copyError = ref('')
const pendingDraft = useState<PluginDraft | null>('pending-plugin-draft', () => null)
const pluginSearch = ref('')
const searchQuery = computed(() => pluginSearch.value.trim().toLowerCase())

const pluginCategories = computed(() => [
  { id: 'hardware', label: t('hardwarePlugins') },
  { id: 'data_sources', label: t('dataSources') },
])
const pluginOrigins = computed(() => [
  { id: 'builtin', builtin: true, label: t('builtIn') },
  { id: 'third-party', builtin: false, label: t('thirdParty') },
])
const activeCategory = ref('hardware')
const activeOrigin = ref('builtin')

watch(selectedPlugin, () => { copyError.value = '' })

const filteredPlugins = computed(() => {
  const query = searchQuery.value
  if (!query) return store.plugins
  return store.plugins.filter((plugin: PluginSummary) =>
    [plugin.name, plugin.plugin_id, plugin.file, plugin.version,
      ...(plugin.devices || []).flatMap(device => [
        device.name, device.kind, device.description, device.interface, device.direction, ...(device.pin_roles || []),
        ...[...(device.options_schema || []).filter(field => !field.hidden), ...(device.actions || []),
          ...(device.events || []), ...(device.outputs || [])].flatMap(field => [field.label, field.name]),
      ]),
    ].some(value => String(value || '').toLowerCase().includes(query)),
  )
})

const groupedPlugins = computed(() => pluginCategories.value.map(category => {
  const plugins = filteredPlugins.value.filter(plugin =>
    (plugin.group === 'data_sources' ? 'data_sources' : 'hardware') === category.id,
  )
  const sections = pluginOrigins.value.map(origin => ({
    ...origin,
    plugins: plugins.filter(plugin => plugin.builtin === origin.builtin),
  }))
  return {
    ...category,
    count: plugins.length,
    sections,
  }
}))

function choosePluginFile(event: Event) {
  pluginFile.value = (event.target as HTMLInputElement).files?.[0] || null
}

async function installPlugin(event: SubmitEvent) {
  const form = event.currentTarget as HTMLFormElement
  const selected = pluginFile.value
  if (!selected) return
  busy.value = true
  try {
    await store.installPackage(selected)
    form.reset()
    pluginFile.value = null
    flash.value = t('pluginInstalled')
  } catch (error: any) {
    flash.value = error?.data?.detail || error?.message || t('couldNotInstallThisPlugin')
  } finally {
    busy.value = false
    setTimeout(() => { flash.value = '' }, 3500)
  }
}

async function uninstallPlugin() {
  const plugin = selectedPlugin.value
  if (!plugin || !await ask({ title: t('uninstallValue', [plugin.name]), description: t('removeItsDevicesFirst'), action: t('uninstallPlugin') })) return
  selectedPlugin.value = null
  busy.value = true
  try { await store.removePlugin(plugin.plugin_id) }
  catch (error: any) { flash.value = error?.data?.detail || error?.message || t('couldNotUninstallThisPlugin') }
  finally { busy.value = false; setTimeout(() => { flash.value = '' }, 3500) }
}

async function copyPlugin(pluginId = selectedPlugin.value?.plugin_id) {
  if (!pluginId || busy.value) return
  busy.value = true
  copyError.value = ''
  try {
    pendingDraft.value = await $fetch<PluginDraft>(`/api/plugins/${encodeURIComponent(pluginId)}/copy`, { method: 'POST' })
    selectedPlugin.value = null
    await navigateTo('/plugin-development')
  } catch (error: any) {
    copyError.value = error?.data?.detail || t('pluginDevelopment.copyFailed')
  } finally { busy.value = false }
}
</script>

<template>
  <div>
  <p v-if="flash" role="status" class="mb-4 rounded-xl border border-emerald-300/20 bg-emerald-300/[.05] px-4 py-3 text-sm text-emerald-200">{{ flash }}</p>
  <div class="mb-6 flex flex-wrap items-end justify-between gap-3">
    <div><p class="eyebrow">{{ $t('extendPinpilot') }}</p><h2 class="mt-1 text-2xl font-semibold">{{ $t('devicePlugins') }} <span class="ml-2 text-base font-normal text-slate-500">{{ filteredPlugins.length }}<span class="text-slate-600"> / {{ store.plugins.length }}</span></span></h2><p class="mt-2 max-w-2xl text-sm text-slate-400">{{ $t('browseDeviceIntegrationsConfigureTheirSetupFields') }}</p></div>
    <NuxtLink to="/plugin-development" class="rounded-lg bg-emerald-300 px-3 py-2 text-sm font-semibold text-slate-950 hover:bg-emerald-200">{{ $t('pluginDevelopment.title') }}</NuxtLink>
  </div>
  <div class="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
    <section class="panel border-white/[.12] bg-popover/90">
      <label class="relative mb-4 block">
        <span aria-hidden="true" class="pointer-events-none absolute start-3 top-1/2 -translate-y-1/2 text-slate-500">⌕</span>
        <input v-model="pluginSearch" type="search" class="field-control mt-0! ps-9!" :placeholder="$t('searchPluginsDevicesInterfaces')" :aria-label="$t('searchPlugins')">
      </label>
      <div role="tablist" :aria-label="$t('pluginCategory')" class="flex flex-wrap gap-x-4 border-b border-white/10" @keydown="navigateTabs">
        <button
          v-for="category in groupedPlugins"
          :id="`plugin-tab-${category.id}`"
          :key="category.id"
          type="button"
          role="tab"
          :aria-selected="activeCategory === category.id"
          :aria-controls="`plugin-panel-${category.id}`"
          :tabindex="activeCategory === category.id ? 0 : -1"
          class="border-b-2 border-transparent px-2 py-2 text-sm font-semibold text-slate-400 hover:text-slate-100 aria-selected:border-emerald-300 aria-selected:text-emerald-200"
          @click="activeCategory = category.id"
        >
          {{ category.label }}<span v-if="searchQuery" class="ml-1 text-xs">({{ category.count }})</span>
        </button>
      </div>
      <section
        v-for="category in groupedPlugins"
        v-show="activeCategory === category.id"
        :id="`plugin-panel-${category.id}`"
        :key="category.id"
        role="tabpanel"
        :aria-labelledby="`plugin-tab-${category.id}`"
        class="mt-4"
      >
        <template v-if="activeCategory === category.id">
          <div role="tablist" :aria-label="$t('pluginOrigin')" class="mb-4 flex flex-wrap gap-2" @keydown="navigateTabs">
            <button
              v-for="section in category.sections"
              :id="`plugin-tab-${category.id}-${section.id}`"
              :key="section.id"
              type="button"
              role="tab"
              :aria-selected="activeOrigin === section.id"
              :aria-controls="`plugin-panel-${category.id}-${section.id}`"
              :tabindex="activeOrigin === section.id ? 0 : -1"
              class="rounded-lg border border-transparent px-3 py-2 text-xs font-semibold text-slate-400 hover:bg-white/5 hover:text-slate-100 aria-selected:border-emerald-300/20 aria-selected:bg-emerald-300/10 aria-selected:text-emerald-200"
              @click="activeOrigin = section.id"
            >
              {{ section.label }}<span v-if="searchQuery" class="ml-1">({{ section.plugins.length }})</span>
            </button>
          </div>
          <section
            v-for="section in category.sections"
            v-show="activeOrigin === section.id"
            :id="`plugin-panel-${category.id}-${section.id}`"
            :key="section.id"
            role="tabpanel"
            :aria-labelledby="`plugin-tab-${category.id}-${section.id}`"
            tabindex="0"
            class="space-y-2"
          >
            <template v-if="activeOrigin === section.id">
              <p v-if="!section.plugins.length" class="empty-state py-8">
                {{ searchQuery ? $t('noPluginsInThisTabMatchValue', [pluginSearch.trim()]) : $t('noPluginsInstalledInThisTab') }}
              </p>
              <ul v-else class="grid gap-2 sm:grid-cols-2">
                <li v-for="plugin in section.plugins" :key="plugin.plugin_id" class="min-w-0">
                  <button type="button" aria-haspopup="dialog"
                    class="flex w-full items-center justify-between gap-3 rounded-lg border border-white/10 bg-tile px-3 py-2.5 text-left hover:border-emerald-300/35 hover:bg-emerald-300/[.04] focus-visible:outline-2 focus-visible:outline-emerald-300"
                    @click="selectedPlugin = plugin">
                    <span class="min-w-0">
                      <span class="block truncate text-sm font-medium" :title="plugin.name">{{ plugin.name }}</span>
                      <span class="block text-xs text-slate-400">v{{ plugin.version }}</span>
                    </span>
                    <span aria-hidden="true" class="shrink-0 text-lg leading-none text-slate-400">›</span>
                  </button>
                </li>
              </ul>
            </template>
          </section>
        </template>
      </section>
      <div v-if="store.pluginErrors.length" class="mt-4 rounded-xl border border-rose-300/20 bg-rose-300/[.05] p-4">
        <p class="text-xs font-semibold text-rose-200">{{ $t('somePluginFilesCouldNotBeLoaded') }}</p>
        <div v-for="item in store.pluginErrors" :key="item.file" class="mt-2 text-xs text-rose-100/70">
          <p>{{ item.file }} · {{ item.error }}</p>
          <button v-if="item.plugin_id" type="button" class="device-action mt-1" :disabled="busy" @click="copyPlugin(item.plugin_id)">{{ $t('pluginDevelopment.title') }}</button>
        </div>
        <p v-if="copyError && !selectedPlugin" role="alert" class="mt-2 text-sm text-rose-200">{{ copyError }}</p>
      </div>
    </section>
    <form class="panel space-y-4" @submit.prevent="installPlugin">
      <label class="field-label" :class="busy ? 'cursor-not-allowed' : 'cursor-pointer'">
        {{ $t('installAPluginFile') }}
        <input type="file" accept=".pinpilot.zip,.zip,application/zip" :disabled="busy" required
          class="field-control file:mr-3 file:rounded-md file:border-0 file:bg-white/10 file:px-3 file:py-2 file:text-xs file:text-slate-200 file:[cursor:inherit]"
          @change="choosePluginFile">
      </label>
      <p class="text-xs text-slate-400">{{ $t('pluginPackageUploadHint') }}</p>
      <button :disabled="busy || !pluginFile" class="w-full rounded-xl bg-emerald-300 px-4 py-3 text-sm font-bold text-slate-950 disabled:opacity-40">
        {{ busy ? $t('working') : $t('installPlugin') }}
      </button>
    </form>
  </div>
  <AppModalTransition>
    <PluginDetailsDialog v-if="selectedPlugin" :plugin="selectedPlugin" :busy="busy" :copy-error="copyError"
      @dismiss="selectedPlugin = null" @uninstall="uninstallPlugin" @copy="copyPlugin()" />
  </AppModalTransition>
  </div>
</template>
