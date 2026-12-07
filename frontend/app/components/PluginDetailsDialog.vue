<script setup lang="ts">
import { exportedDevicePorts, usePinpilot, type PluginSummary } from '~/composables/usePinpilot'

const props = defineProps<{ plugin: PluginSummary; busy: boolean; copyError?: string }>()
defineEmits<{ dismiss: []; uninstall: []; copy: [] }>()

const store = usePinpilot()
const kind = ref(props.plugin.devices[0]?.kind || '')
const instanceId = ref('')
const technical = ref(false)
const sections = [
  { id: 'setup', label: 'pluginSetupOptions' },
  { id: 'actions', label: 'pluginActions', hint: 'pluginActionsHint' },
  { id: 'events', label: 'pluginEvents', hint: 'pluginEventsHint' },
  { id: 'outputs', label: 'pluginOutputs', hint: 'pluginOutputsHint' },
] as const
const current = ref<typeof sections[number]['id']>('setup')

const device = computed(() => props.plugin.devices.find(device => device.kind === kind.value))
const instances = computed(() => store.devices.filter(device => device.kind === kind.value && device.available !== false))
const instance = computed(() => instances.value.find(device => device.id === instanceId.value))
const definition = computed(() => instance.value?.definition || device.value)
const outputs = computed(() => (instance.value
  ? exportedDevicePorts(store.board, instance.value)
  : device.value?.outputs || []).filter(field => !field.hidden))
const capabilities = computed(() => current.value === 'actions'
  ? (definition.value?.actions || []).map(action => ({
      name: action.name, label: action.label, indicators: [action.dynamic_result ? 'pluginDynamicResult' : ''].filter(Boolean),
      groups: [
        { label: 'pluginParameters', fields: (action.parameters || []).map(field => ({ ...field, required: field.required ?? !Object.hasOwn(field, 'default') })) },
        { label: 'pluginResult', fields: action.result || [] },
      ].filter(group => group.fields.some(field => !field.hidden)),
    }))
  : (definition.value?.events || []).map(event => ({
      name: event.name, label: event.label, indicators: [],
      groups: event.payload?.some(field => !field.hidden) ? [{ label: 'pluginEventPayload', fields: event.payload }] : [],
    })))
const setupPage = computed(() => props.plugin.group === 'data_sources' ? 'dataSources' : 'hardware')
const isSharedI2c = computed(() => device.value?.interface === 'i2c' && device.value.pins === 0)

watch(kind, () => { instanceId.value = '' })
</script>

<template>
  <AppModal aria-labelledby="plugin-details-title" dismiss-on-backdrop
    class="flex h-[min(42rem,calc(100dvh-1.5rem))] w-full max-w-3xl flex-col overflow-hidden rounded-xl border border-white/10 bg-dialog shadow-2xl"
    @dismiss="$emit('dismiss')">
    <header class="shrink-0 border-b border-white/10 px-4 py-3 sm:px-6 sm:py-4">
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <h2 id="plugin-details-title" class="break-words text-xl font-semibold">{{ plugin.name }}</h2>
          <p class="mt-1 text-xs text-slate-400">v{{ plugin.version }} · {{ $t(plugin.builtin ? 'builtIn' : 'thirdParty') }}</p>
          <div v-if="plugin.author || plugin.author_url || plugin.repository_url" class="mt-2 flex flex-wrap gap-x-4 gap-y-1 break-all text-xs">
            <a v-if="plugin.author_url" :href="plugin.author_url" target="_blank" rel="noopener noreferrer" class="text-emerald-200 underline">{{ plugin.author || $t('pluginDevelopment.authorPage') }}</a>
            <span v-else-if="plugin.author" class="text-slate-300">{{ plugin.author }}</span>
            <a v-if="plugin.repository_url" :href="plugin.repository_url" target="_blank" rel="noopener noreferrer" class="text-emerald-200 underline">{{ $t('pluginDevelopment.repository') }}</a>
          </div>
        </div>
        <button type="button" data-modal-focus class="rounded-md px-2.5 text-xl text-slate-400 hover:bg-white/10 hover:text-slate-100"
          :aria-label="$t('closeDialog')" @click="$emit('dismiss')">×</button>
      </div>
      <div v-if="plugin.devices.length > 1 || instances.length" class="mt-3 flex flex-wrap gap-3">
        <div v-if="plugin.devices.length > 1" class="field-label min-w-0">
          {{ $t('componentType') }}
          <AppSelect v-model="kind" :label="$t('componentType')"
            :options="plugin.devices.map(item => ({ value: item.kind, label: item.name }))" />
        </div>
        <div v-if="instances.length" class="field-label min-w-0">
          {{ $t('pluginInspectDevice') }}
          <AppSelect v-model="instanceId" :label="$t('pluginInspectDevice')"
            :options="[{ value: '', label: $t('pluginDeclaredCapabilities') }, ...instances.map(item => ({ value: item.id, label: item.name }))]" />
        </div>
      </div>
    </header>

    <div role="tablist" :aria-label="$t('pluginCapabilities')"
      class="flex shrink-0 gap-4 overflow-x-auto border-b border-white/10 px-4 sm:px-6" @keydown="navigateTabs">
      <button v-for="section in sections" :id="`plugin-details-tab-${section.id}`" :key="section.id" type="button" role="tab"
        :aria-selected="current === section.id" :aria-controls="`plugin-details-panel-${section.id}`"
        :tabindex="current === section.id ? 0 : -1"
        class="shrink-0 border-b-2 border-transparent py-2.5 text-sm font-medium text-slate-400 hover:text-slate-100 aria-selected:border-emerald-300 aria-selected:text-emerald-200"
        @click="current = section.id">
        {{ $t(section.label) }}
      </button>
    </div>

    <section v-for="section in sections" v-show="current === section.id" :id="`plugin-details-panel-${section.id}`"
      :key="section.id" role="tabpanel" :aria-labelledby="`plugin-details-tab-${section.id}`" tabindex="0"
      class="min-h-0 flex-1 space-y-4 overflow-y-auto px-4 py-4 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-emerald-300 sm:px-6">
      <template v-if="current === section.id && device">
        <template v-if="section.id === 'setup'">
          <div class="space-y-2 text-sm text-slate-300">
            <p v-if="device.description" class="leading-relaxed">{{ device.description }}</p>
            <p class="text-xs text-slate-400">
              {{ $t('pluginConfigureIn', [$t(setupPage)]) }}
              <template v-if="device.panels?.setup || device.setup_editor">{{ $t('pluginCustomSetup') }}</template>
            </p>
            <p v-if="technical" class="break-all font-mono text-xs text-slate-400">{{ device.kind }}</p>
          </div>
          <SharedI2cPins v-if="isSharedI2c" :device="instance" class="rounded-lg border border-white/10 bg-well p-3" />
          <div v-else-if="device.pins" class="space-y-1 rounded-lg border border-white/10 bg-well p-3 text-xs text-slate-300">
            <p class="font-medium text-slate-100">{{ $t('pluginWiring') }}</p>
            <p>{{ device.interface.toUpperCase() }} · {{ $t('pinCount', device.pins) }}</p>
            <p v-if="device.pin_roles?.length">{{ device.pin_roles.join(' · ') }}</p>
            <p v-if="device.pin_constraints?.fixed_bcm?.length">{{ $t('pluginRequiredPins', [device.pin_constraints.fixed_bcm.join(', ')]) }}</p>
          </div>
          <PluginCapabilityFields v-if="device.options_schema?.some(field => !field.hidden)"
            :fields="device.options_schema" :technical="technical" />
          <p v-else class="text-sm text-slate-400">{{ $t('pluginNoSettings') }}</p>
        </template>

        <template v-else>
          <p class="text-sm leading-relaxed text-slate-400">{{ $t(section.hint) }}</p>
          <template v-if="section.id === 'outputs'">
            <p v-if="definition?.poll_interval_ms" class="text-xs text-slate-400">
              {{ $t(instance ? 'pluginInstancePollingInterval' : 'pluginPollingInterval') }}
              {{ $t('pluginMilliseconds', [definition.poll_interval_ms]) }}
            </p>
            <PluginCapabilityFields v-if="outputs.length" :fields="outputs" :technical="technical" />
            <p v-else class="text-sm text-slate-400">{{ $t('pluginNoOutputs') }}</p>
          </template>
          <ul v-else-if="capabilities.length" class="divide-y divide-white/[.08] rounded-lg border border-white/10">
            <li v-for="capability in capabilities" :key="capability.name">
              <details v-if="capability.groups.length" class="group">
                <summary class="flex cursor-pointer flex-wrap items-baseline gap-x-3 gap-y-1 px-3 py-2.5 hover:bg-white/[.04]">
                  <span class="font-medium">{{ capability.label || capability.name }}</span>
                  <code v-if="technical && capability.label !== capability.name" class="text-xs text-slate-400">{{ capability.name }}</code>
                  <span class="text-xs text-slate-400">{{ capability.groups.map(group => $t(group.label)).join(' · ') }}</span>
                  <span aria-hidden="true" class="ml-auto text-sm group-open:rotate-180">⌄</span>
                </summary>
                <div class="space-y-3 px-3 pb-3">
                  <p v-for="indicator in capability.indicators" :key="indicator" class="text-xs text-slate-400">{{ $t(indicator) }}</p>
                  <div v-for="group in capability.groups" :key="group.label">
                    <h3 class="mb-1.5 text-xs font-medium text-slate-300">{{ $t(group.label) }}</h3>
                    <PluginCapabilityFields :fields="group.fields" :technical="technical" />
                  </div>
                </div>
              </details>
              <div v-else class="flex flex-wrap items-baseline gap-x-3 gap-y-1 px-3 py-2.5">
                <span class="font-medium">{{ capability.label || capability.name }}</span>
                <code v-if="technical && capability.label !== capability.name" class="text-xs text-slate-400">{{ capability.name }}</code>
                <span v-for="indicator in capability.indicators" :key="indicator" class="text-xs text-slate-400">{{ $t(indicator) }}</span>
              </div>
            </li>
          </ul>
          <p v-else class="text-sm text-slate-400">{{ $t(section.id === 'actions' ? 'pluginNoActions' : 'pluginNoEvents') }}</p>
        </template>
      </template>
    </section>

    <footer class="flex shrink-0 flex-wrap items-center justify-between gap-2 border-t border-white/10 px-4 py-3 sm:px-6">
      <label class="flex items-center gap-2 text-xs text-slate-300">
        <input v-model="technical" type="checkbox" class="accent-emerald-300">
        {{ $t('pluginTechnicalNames') }}
      </label>
      <div class="flex flex-wrap gap-2">
        <button v-if="plugin.editable" type="button" :disabled="busy"
          class="rounded-lg border border-emerald-300/25 bg-emerald-300/10 px-3 py-1.5 text-sm font-medium text-emerald-200 hover:bg-emerald-300/15 disabled:opacity-40"
          @click="$emit('copy')">{{ $t('pluginDevelopment.editCopy') }}</button>
        <button v-if="!plugin.builtin" type="button" :disabled="busy"
          class="rounded-md px-2 py-1.5 text-xs text-slate-400 hover:bg-rose-300/10 hover:text-rose-200"
          @click="$emit('uninstall')">{{ $t('uninstallPlugin') }}</button>
      </div>
      <p v-if="copyError" role="alert" class="w-full break-words text-sm text-rose-300">{{ copyError }}</p>
      <p v-if="technical" class="w-full break-all font-mono text-xs text-slate-400">{{ plugin.plugin_id }} · {{ plugin.file }}</p>
    </footer>
  </AppModal>
</template>
