<script setup lang="ts">
import { usePinpilot, usesDataSourcesPage, exportedDevicePorts, publishedSourcePorts, statusText, type Device, type DeviceDefinition } from '~/composables/usePinpilot'

const { t } = useI18n()

const store = usePinpilot()
const { ask } = useAppConfirm()

const pickerOpen = ref(false)
const builderOpen = ref(false)
const editing = ref<any>(null)
const builderKind = ref('')
const builderKindName = ref('')
const builderKindDescription = ref('')
const builderDefinition = ref<any>(null)

const sourceDefinitions = computed(() =>
  (store.board?.devices || []).filter(definition => usesDataSourcesPage(definition)),
)
const { search: pluginSearch, matches: matchingSources } = usePluginSearch(sourceDefinitions)
const sources = computed(() => store.devices.filter(device => usesDataSourcesPage(device, store.board) && !device.workflow_only))
const hardware = computed(() => store.devices.filter(device => !usesDataSourcesPage(device, store.board)))

function openNew(definition: DeviceDefinition) {
  pickerOpen.value = false
  editing.value = null
  builderKind.value = definition.kind
  builderKindName.value = definition.name
  builderKindDescription.value = definition.description
  builderDefinition.value = definition
  builderOpen.value = true
}

function openEdit(device: any) {
  const definition = sourceDefinitions.value.find((item: any) => item.kind === device.kind)
  editing.value = device
  builderKind.value = device.kind
  builderKindName.value = definition?.name || device.kind
  builderKindDescription.value = definition?.description || ''
  builderDefinition.value = definition || null
  builderOpen.value = true
}

function closeBuilder() {
  builderOpen.value = false
  editing.value = null
}

async function removeSource(device: any) {
  if (!await ask({ title: t('removeValue', [device.name]), description: t('automationsUsingThisDataSourceWillStop'), action: t('removeDataSource') })) return
  try {
    await store.deleteDevice(device.id)
  } catch (error: any) {
    store.error = error?.data?.detail || error?.message || t('couldNotRemoveThisSource')
  }
}

/** Ports a source is actually publishing right now. */
function livePorts(device: Device) {
  return publishedSourcePorts(device).map(([name, value]) => ({ name, value }))
}

function portPreview(value: any): string {
  if (value === null || value === undefined) return '—'
  if (Array.isArray(value)) return `[${value.slice(0, 4).map(item => JSON.stringify(item)).join(', ')}${value.length > 4 ? ', …' : ''}]`
  if (typeof value === 'object') return JSON.stringify(value).slice(0, 80)
  return String(value)
}

/**
 * Glyph for a source. The plugin declares its own icon; anything that does not
 * gets a neutral mark, so a third-party plugin never renders as a broken icon
 * and adding a built-in never needs a frontend edit.
 */
function sourceIcon(kind: string): string {
  const definition = sourceDefinitions.value.find((item: any) => item.kind === kind)
  return definition?.icon || '⌁'
}

/** Short category label for a source kind, derived from its plugin definition. */
function sourceTag(kind: string): string {
  const definition = sourceDefinitions.value.find((item: any) => item.kind === kind)
  if (definition?.setup_editor === 'http') return 'HTTP'
  if (kind === 'ai_source') return 'AI'
  if (!definition) return 'Plugin'
  return definition.interface === 'virtual' ? 'System' : 'Plugin'
}

/** One-line summary of a source's configuration, whatever its plugin declares. */
function configSummary(device: any): string {
  if (device.options?.url) {
    try { const url = new URL(device.options.url); return url.origin + url.pathname } catch { return '' }
  }
  const schema = sourceDefinitions.value.find((item: any) => item.kind === device.kind)?.options_schema || []
  const parts = schema
    .map((option: any) => {
      const value = device.options?.[option.name]
      if (option.hidden || option.saved_credential || option.multiline || option.editor === 'javascript' || option.type === 'secret' || (value && typeof value === 'object' && !Array.isArray(value))) return null
      if (value === undefined || value === null || value === '' || value === option.default) return null
      // A list reads as its entries, not as a comma-spliced array.
      const shown = Array.isArray(value) ? value.join(', ') : String(value)
      return `${option.label || option.name}: ${shown}`
    })
    .filter(Boolean)
  return parts.slice(0, 2).join(' · ')
}

function workflowsUsing(deviceId: string) {
  return store.workflows.filter(workflow => workflow.draft.steps.some(step => step.device_id === deviceId)).length
}
</script>

<template>
  <div>
    <p class="mb-6 max-w-2xl text-sm text-slate-400">
      {{ $t('runSourcesOnDemandInspectTheirOutputs') }}
    </p>

    <!-- Configured sources -->
    <section class="panel mb-6">
      <div class="section-head flex-wrap">
        <div>
          <h2 class="section-title">{{ $t('yourSources') }} <span class="ml-2 text-sm font-normal text-slate-500">{{ sources.length }}</span></h2>
        </div>
        <div class="flex flex-wrap gap-2">
          <NuxtLink to="/history" class="device-action">{{ $t('outputHistory') }}</NuxtLink>
          <button type="button" class="device-action device-action-on" aria-haspopup="dialog" @click="pluginSearch = ''; pickerOpen = true">{{ $t('addADataSource') }}</button>
        </div>
      </div>

      <div v-if="sources.length" class="space-y-3">
        <article v-for="device in sources" :key="device.id" class="rounded-2xl border border-white/[.08] bg-white/[.025] p-4">
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="flex min-w-0 items-start gap-3">
              <div class="device-icon" :class="device.error ? 'border-rose-400/30 text-rose-300' : 'device-icon-on'">
                {{ sourceIcon(device.kind) }}
              </div>
              <div class="min-w-0">
                <div class="flex flex-wrap items-center gap-2">
                  <p class="truncate font-semibold">{{ device.name }}</p>
                  <span class="rounded bg-violet-200/[.08] px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-violet-100">
                    {{ sourceTag(device.kind) }}
                  </span>
                  <span v-if="device.available === false" class="rounded bg-rose-400/10 px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-rose-300">{{ $t('offline') }}</span>
                </div>
                <p v-if="configSummary(device)" class="mt-1 max-w-xl wrap-anywhere font-mono text-xs text-slate-300">
                  <span v-if="sourceTag(device.kind) === 'HTTP'" class="mr-1 text-emerald-200">{{ device.options?.method || 'GET' }}</span>
                  {{ configSummary(device) }}
                </p>
                <p v-if="!device.error" class="mt-1 break-words text-xs text-slate-400">
                  {{ sourceTag(device.kind) === 'HTTP' && device.status_code ? `HTTP ${device.status_code}` : statusText($t, device, store.board) }}
                </p>
              </div>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <span v-if="workflowsUsing(device.id)" class="rounded-lg bg-emerald-300/[.08] px-2 py-1 text-[10px] text-emerald-200">
                {{ $t('automationCount', workflowsUsing(device.id)) }}
              </span>
              <button class="device-action" @click="openEdit(device)">{{ $t('edit') }}</button>
              <NuxtLink v-if="exportedDevicePorts(store.board, device).length" :to="{ path: '/history', query: { device: device.id } }" class="device-action">
                {{ $t('outputHistory') }}
              </NuxtLink>
              <button class="device-action hover:text-rose-300" @click="removeSource(device)">{{ $t('remove') }}</button>
            </div>
          </div>

          <PluginControls v-if="device.definition?.protocol === 2 && (device.definition.actions?.length || device.definition.panels?.live || device.sensor_error)"
            :device="device" compact />

          <details v-if="livePorts(device).length" class="mt-3 rounded-lg border border-white/[.08] p-3">
            <summary class="cursor-pointer text-xs font-medium text-slate-300 hover:text-emerald-200">
              {{ $t('publishedOutputCount', livePorts(device).length) }}
            </summary>
            <div class="mt-2 grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
              <div v-for="port in livePorts(device)" :key="port.name" class="min-w-0 rounded-lg bg-inset/20 px-3 py-2">
                <p class="wrap-anywhere font-mono text-[11px] font-semibold text-emerald-100">{{ port.name }}</p>
                <ResultValue v-if="device.kind === 'result_viewer'" class="mt-1" :value="port.value" />
                <p v-else class="mt-0.5 break-all font-mono text-[10px] text-slate-400">{{ portPreview(port.value) }}</p>
              </div>
            </div>
          </details>

          <p v-if="device.error" class="mt-3 rounded-lg border border-rose-400/20 bg-rose-400/[.05] px-3 py-2 text-[11px] text-rose-200">
            {{ device.error }}
          </p>
        </article>
      </div>

      <div v-else class="empty-state">
        <div class="empty-glyph">⇄</div>
        <p class="font-medium">{{ $t('noDataSourcesYet') }}</p>
      </div>
    </section>

    <AppModal v-if="pickerOpen" aria-labelledby="source-picker-title" dismiss-on-backdrop @dismiss="pickerOpen = false"
      class="flex max-h-[calc(100dvh-1.5rem)] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl">
      <header class="flex shrink-0 items-start justify-between gap-4 border-b border-white/[.08] p-4 sm:p-5">
        <div class="min-w-0">
          <h2 id="source-picker-title" class="text-xl font-semibold">{{ $t('availableSourceTypes') }}</h2>
          <p class="mt-1 text-xs text-slate-400">{{ $t('theseRunOnTheHostAndNeed') }}</p>
        </div>
        <button type="button" class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5"
          :aria-label="$t('closeDialog')" @click="pickerOpen = false">×</button>
      </header>
      <div class="shrink-0 px-4 pt-4 sm:px-5 sm:pt-5">
        <input v-model="pluginSearch" type="search" data-modal-focus class="field-control"
          :placeholder="$t('searchPlugins')" :aria-label="$t('searchPlugins')">
      </div>
      <div class="grid min-h-0 gap-3 overflow-y-auto p-4 sm:grid-cols-2 sm:p-5">
        <article
          v-for="definition in matchingSources" :key="definition.kind"
          class="flex flex-col rounded-2xl border border-white/10 bg-card p-4 transition hover:border-violet-200/25 hover:bg-violet-200/[.025]"
        >
          <div class="flex items-start justify-between gap-3">
            <div>
              <p class="font-semibold text-slate-100">{{ definition.name }}</p>
              <p class="mt-1 text-xs leading-5 text-slate-400">{{ definition.description }}</p>
            </div>
            <span class="rounded-lg bg-violet-200/[.08] px-2 py-1 text-[9px] uppercase tracking-wider text-violet-100">
              {{ sourceTag(definition.kind) }}
            </span>
          </div>
          <div class="mt-3 flex grow flex-wrap content-start gap-1.5">
            <span v-for="port in definition.outputs || []" :key="port.name" class="rounded-md border border-white/[.07] px-2 py-1 text-[9px] text-slate-400">
              {{ port.label || port.name }}
            </span>
          </div>
          <button type="button" class="mt-4 w-full rounded-xl border border-violet-200/20 bg-violet-200/[.08] px-3 py-2.5 text-xs font-semibold text-violet-50 hover:bg-violet-200/[.14]" @click="openNew(definition)">
            {{ $t('addValue', [definition.name]) }} <span aria-hidden="true" class="ml-1">→</span>
          </button>
        </article>
        <p v-if="!matchingSources.length" role="status" class="text-xs text-slate-400 sm:col-span-2">
          {{ $t(sourceDefinitions.length ? 'noMatchingPlugins' : 'noVirtualSourceTypesAreInstalled') }}
        </p>
      </div>
    </AppModal>

    <p v-if="hardware.length" class="mt-6 text-xs text-slate-500">
      <i18n-t scope="global" keypath="hardwareDevicesLiveIn" :plural="hardware.length">
        <template #count>{{ hardware.length }}</template>
        <template #hardware><NuxtLink to="/hardware" class="text-emerald-300 hover:text-emerald-200">{{ $t('hardware') }}</NuxtLink></template>
      </i18n-t>
    </p>

    <SourceBuilder
      v-if="builderOpen"
      :device="editing" :kind="builderKind" :kind-name="builderKindName" :kind-description="builderKindDescription"
      :definition="builderDefinition"
      @close="closeBuilder" @saved="closeBuilder"
    />
  </div>
</template>
