<script setup lang="ts">
import { usePinpilot } from '~/composables/usePinpilot'

const { t } = useI18n()

const store = usePinpilot()
const { ask } = useAppConfirm()
const busy = ref(false)
const flash = ref('')
const pluginFile = ref<File | null>(null)
const pluginSearch = ref('')
const pluginDrafts = ref<Record<string, { schema: string; constraints: string; events: string; actions: string; outputs: string; pollInterval: string }>>({})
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

const filteredPlugins = computed(() => {
  const query = searchQuery.value
  if (!query) return store.plugins
  return store.plugins.filter((plugin: any) =>
    [plugin.name, plugin.plugin_id, plugin.file, plugin.version,
      ...(plugin.devices || []).flatMap((device: any) => [
        device.name, device.kind, device.description, device.interface, device.direction, ...(device.pin_roles || []),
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

watch(() => store.plugins, (plugins: any[]) => {
  const next: typeof pluginDrafts.value = {}
  for (const plugin of plugins || []) {
    for (const device of plugin.devices || []) {
      const key = `${plugin.plugin_id}:${device.kind}`
      next[key] = pluginDrafts.value[key] || {
        schema: JSON.stringify(device.options_schema || [], null, 2),
        constraints: JSON.stringify(device.pin_constraints || {}, null, 2),
        events: JSON.stringify(device.events || [], null, 2),
        actions: JSON.stringify(device.actions || [], null, 2),
        outputs: JSON.stringify(device.outputs || [], null, 2),
        pollInterval: String(device.poll_interval_ms || 2000),
      }
    }
  }
  pluginDrafts.value = next
}, { immediate: true, deep: true })

function pluginDraft(plugin: any, device: any) {
  return pluginDrafts.value[`${plugin.plugin_id}:${device.kind}`]
}

async function savePluginMetadata(plugin: any, device: any) {
  const draft = pluginDraft(plugin, device)
  if (!draft) return
  busy.value = true
  try {
    let payload: any
    try {
      payload = {
        options_schema: JSON.parse(draft.schema),
        pin_constraints: JSON.parse(draft.constraints),
        events: JSON.parse(draft.events),
        actions: JSON.parse(draft.actions),
        outputs: JSON.parse(draft.outputs),
        poll_interval_ms: Number(draft.pollInterval),
      }
    } catch {
      throw new Error(t('metadataFieldsMustContainValidJson'))
    }
    await store.updatePluginMetadata(plugin.plugin_id, device.kind, payload)
    flash.value = t('deviceMetadataSaved')
  } catch (error: any) {
    flash.value = error?.data?.detail || error?.message || t('couldNotSaveMetadata')
  } finally {
    busy.value = false
    setTimeout(() => { flash.value = '' }, 3500)
  }
}

async function resetPluginMetadata(plugin: any, device: any) {
  busy.value = true
  try {
    await store.resetPluginMetadata(plugin.plugin_id, device.kind)
    flash.value = t('metadataRestoredToThePluginDefaults')
  } catch (error: any) {
    flash.value = error?.data?.detail || error?.message || t('couldNotResetMetadata')
  } finally {
    busy.value = false
    setTimeout(() => { flash.value = '' }, 3500)
  }
}

function choosePluginFile(event: Event) {
  pluginFile.value = (event.target as HTMLInputElement).files?.[0] || null
}

async function installPlugin() {
  const selected = pluginFile.value
  if (!selected) return
  busy.value = true
  try {
    if (selected.name.endsWith('.pinpilot.zip')) await store.installPackage(selected)
    else await store.installPlugin(selected.name, await selected.text())
    pluginFile.value = null
    flash.value = t('pluginInstalled')
  } catch (error: any) {
    flash.value = error?.data?.detail || error?.message || t('couldNotInstallThisPlugin')
  } finally {
    busy.value = false
    setTimeout(() => { flash.value = '' }, 3500)
  }
}

async function uninstallPlugin(plugin: any) {
  if (!await ask({ title: t('uninstallValue', [plugin.name]), description: t('removeItsDevicesFirst'), action: t('uninstallPlugin') })) return
  busy.value = true
  try { await store.removePlugin(plugin.plugin_id) }
  catch (error: any) { flash.value = error?.data?.detail || error?.message || t('couldNotUninstallThisPlugin') }
  finally { busy.value = false; setTimeout(() => { flash.value = '' }, 3500) }
}
</script>

<template>
  <div>
  <p v-if="flash" class="mb-4 rounded-xl border border-emerald-300/20 bg-emerald-300/[.05] px-4 py-3 text-sm text-emerald-200">{{ flash }}</p>
  <div class="mb-6"><p class="eyebrow">{{ $t('extendPinpilot') }}</p><h2 class="mt-1 text-2xl font-semibold">{{ $t('devicePlugins') }} <span class="ml-2 text-base font-normal text-slate-500">{{ filteredPlugins.length }}<span class="text-slate-600"> / {{ store.plugins.length }}</span></span></h2><p class="mt-2 max-w-2xl text-sm text-slate-400">{{ $t('browseDeviceIntegrationsConfigureTheirSetupFields') }}</p></div>
  <div class="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
    <section class="panel border-white/[.12] bg-popover/90">
      <label class="relative mb-4 block">
        <span class="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-500">⌕</span>
        <input v-model="pluginSearch" type="search" class="field-control pl-9" :placeholder="$t('searchPluginsDevicesInterfaces')" :aria-label="$t('searchPlugins')">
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
              <details
                v-for="plugin in section.plugins"
                :key="plugin.plugin_id"
                class="group rounded-xl border border-slate-500/30 bg-tile shadow-[0_8px_24px_rgba(0,0,0,.16)] transition hover:border-emerald-300/35"
                open
              >
                <summary class="flex cursor-pointer list-none flex-wrap items-center justify-between gap-3 p-4">
                  <div>
                    <div class="flex flex-wrap items-center gap-2">
                      <span class="font-medium">{{ plugin.name }}</span>
                      <span class="rounded bg-white/[.06] px-2 py-0.5 text-[9px] text-slate-400">v{{ plugin.version }}</span>
                      <span v-if="plugin.format === 'manifest'" class="rounded bg-emerald-300/10 px-2 py-0.5 text-[9px] text-emerald-200">{{ $t('manifest') }}</span>
                    </div>
                    <p class="mt-1 text-[10px] text-slate-500">{{ plugin.file }}</p>
                  </div>
                  <span class="text-xs text-slate-500 group-open:rotate-180">⌄</span>
                </summary>
                  <div v-for="device in plugin.devices" :key="device.kind" class="border-t border-slate-500/20 bg-popover/55 p-4"><div class="flex flex-wrap items-start justify-between gap-3"><div><h3 v-if="device.name !== plugin.name" class="text-sm font-semibold">{{ device.name }}</h3><p class="mt-1 max-w-3xl text-xs leading-relaxed text-slate-400">{{ device.description || $t('noDescriptionProvided') }}</p><p class="mt-2 text-[10px] uppercase tracking-wider text-slate-500">{{ device.direction }} · {{ $t('pinCount', device.pins) }}<span v-if="device.pin_roles?.length"> · {{ device.pin_roles.join(', ') }}</span></p></div><button v-if="!plugin.builtin" class="rounded-lg border border-white/[.08] px-3 py-2 text-xs text-slate-400 hover:border-rose-300/20 hover:text-rose-300" @click="uninstallPlugin(plugin)">{{ $t('uninstallPlugin') }}</button><span v-else class="text-[10px] text-slate-600">{{ $t('builtInsCannotBeRemoved') }}</span></div>
                    <details v-if="plugin.format !== 'package' && plugin.format !== 'manifest'" class="mt-4 rounded-lg border border-white/[.07] bg-inset/10 p-3"><summary class="cursor-pointer text-xs font-medium text-slate-300">{{ $t('editDeviceSetupMetadata') }}</summary><p class="mt-2 text-[10px] leading-relaxed text-slate-500">{{ $t('optionsSchemaDefinesSetupFieldsOutputsDeclare') }} <code>pinpilot_action(name, parameters)</code> {{ $t('andDataReadingsWith') }} <code>pinpilot_state()</code>{{ $t('virtualDevicesSetPinCountToZero') }}</p><div class="mt-3 grid gap-3 lg:grid-cols-2"><label class="field-label">options_schema<textarea v-if="pluginDraft(plugin, device)" v-model="pluginDraft(plugin, device).schema" rows="8" spellcheck="false" class="field-control font-mono text-[11px]" /></label><label class="field-label">pin_constraints<textarea v-if="pluginDraft(plugin, device)" v-model="pluginDraft(plugin, device).constraints" rows="8" spellcheck="false" class="field-control font-mono text-[11px]" /></label><label class="field-label">events<textarea v-if="pluginDraft(plugin, device)" v-model="pluginDraft(plugin, device).events" rows="8" spellcheck="false" class="field-control font-mono text-[11px]" /></label><label class="field-label">actions<textarea v-if="pluginDraft(plugin, device)" v-model="pluginDraft(plugin, device).actions" rows="8" spellcheck="false" class="field-control font-mono text-[11px]" /></label><label class="field-label">{{ $t('outputsTypedPorts') }}<textarea v-if="pluginDraft(plugin, device)" v-model="pluginDraft(plugin, device).outputs" rows="8" spellcheck="false" class="field-control font-mono text-[11px]" /></label><label class="field-label">poll_interval_ms<input v-if="pluginDraft(plugin, device)" v-model.number="pluginDraft(plugin, device).pollInterval" type="number" min="100" max="3600000" step="100" class="field-control"></label></div><div class="mt-3 flex flex-wrap justify-end gap-2"><button class="rounded-lg border border-white/10 px-3 py-2 text-xs text-slate-300" @click="resetPluginMetadata(plugin, device)">{{ $t('resetDefaults') }}</button><button class="rounded-lg bg-emerald-300 px-3 py-2 text-xs font-semibold text-slate-950" @click="savePluginMetadata(plugin, device)">{{ $t('saveMetadata') }}</button></div></details>
                  </div>
              </details>
            </template>
          </section>
        </template>
      </section>
      <div v-if="store.pluginErrors.length" class="mt-4 rounded-xl border border-rose-300/20 bg-rose-300/[.05] p-4">
        <p class="text-xs font-semibold text-rose-200">{{ $t('somePluginFilesCouldNotBeLoaded') }}</p>
        <p v-for="item in store.pluginErrors" :key="item.file" class="mt-2 text-xs text-rose-100/70">{{ item.file }}: {{ item.error }}</p>
      </div>
    </section>
    <form class="panel space-y-4" @submit.prevent="installPlugin"><div><p class="text-sm font-semibold">{{ $t('installAPluginFile') }}</p><p class="mt-1 text-xs leading-relaxed text-slate-400">{{ $t('chooseA') }} <code>.pinpilot.zip</code> {{ $t('packagePython') }} <code>.py</code> {{ $t('pluginOr') }} <code>.json</code> {{ $t('manifest2') }}</p></div><input type="file" accept=".pinpilot.zip,.zip,.py,.json,text/x-python,application/json" required class="field-control file:mr-3 file:rounded-lg file:border-0 file:bg-white/10 file:px-3 file:py-2 file:text-xs file:text-slate-200" @change="choosePluginFile"><p class="rounded-lg border border-amber-300/10 bg-amber-300/[.04] p-3 text-[11px] leading-relaxed text-amber-100/70">{{ $t('installPluginFilesYouTrustPythonPackages') }}</p><button :disabled="busy || !pluginFile" class="w-full rounded-xl bg-emerald-300 px-4 py-3 text-sm font-bold text-slate-950 disabled:opacity-40">{{ busy ? $t('working') : $t('installPlugin') }}</button></form>
  </div>
  </div>
</template>
