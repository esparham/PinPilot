<script setup lang="ts">
import { exportedDevicePorts, usePinpilot, type PluginSummary } from '~/composables/usePinpilot'

const props = defineProps<{ plugin: PluginSummary; busy: boolean }>()
const emit = defineEmits<{ dismiss: []; uninstall: [] }>()
const opened = ref(true)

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
  <AppDrawer v-model:open="opened" :label="plugin.name" dismiss-on-backdrop class="flex flex-col"
    @dismiss="emit('dismiss')">
    <header class="shrink-0 border-b border-white/10 px-4 py-3 sm:px-6 sm:py-4">
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <AppText as="h2" variant="heading">{{ plugin.name }}</AppText>
          <AppText variant="muted">v{{ plugin.version }} · {{ $t(plugin.builtin ? 'builtIn' : 'thirdParty') }}</AppText>
          <div v-if="plugin.author || plugin.author_url || plugin.repository_url" class="mt-2 flex flex-wrap gap-x-4 gap-y-1 break-all text-xs">
            <AppLink variant="plain" v-if="plugin.author_url" :href="plugin.author_url" target="_blank" rel="noopener noreferrer" class="text-emerald-200 underline">{{ plugin.author || $t('pluginAuthorPage') }}</AppLink>
            <span v-else-if="plugin.author" class="text-slate-300">{{ plugin.author }}</span>
            <AppLink variant="plain" v-if="plugin.repository_url" :href="plugin.repository_url" target="_blank" rel="noopener noreferrer" class="text-emerald-200 underline">{{ $t('pluginRepository') }}</AppLink>
          </div>
        </div>
        <AppButton variant="ghost" data-modal-focus :aria-label="$t('closeDialog')" @click="emit('dismiss')">×</AppButton>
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
      <AppButton variant="plain" v-for="section in sections" :id="`plugin-details-tab-${section.id}`" :key="section.id" type="button" role="tab"
        :aria-selected="current === section.id" :aria-controls="`plugin-details-panel-${section.id}`"
        :tabindex="current === section.id ? 0 : -1"
        class="shrink-0 border-b-2 border-transparent py-2.5 text-sm font-medium text-slate-400 hover:text-slate-100 aria-selected:border-emerald-300 aria-selected:text-emerald-200"
        @click="current = section.id">
        {{ $t(section.label) }}
      </AppButton>
    </div>

    <section v-for="section in sections" v-show="current === section.id" :id="`plugin-details-panel-${section.id}`"
      :key="section.id" role="tabpanel" :aria-labelledby="`plugin-details-tab-${section.id}`" tabindex="0"
      class="min-h-0 flex-1 space-y-4 overflow-y-auto px-4 py-4 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-emerald-300 sm:px-6">
      <template v-if="current === section.id && device">
        <template v-if="section.id === 'setup'">
          <div class="space-y-2 text-sm text-slate-300">
            <AppText variant="plain" v-if="device.description" class="leading-relaxed">{{ device.description }}</AppText>
            <AppText variant="plain" class="text-xs text-slate-400">
              {{ $t('pluginConfigureIn', [$t(setupPage)]) }}
              <template v-if="device.panels?.setup || device.setup_editor">{{ $t('pluginCustomSetup') }}</template>
            </AppText>
            <AppText variant="plain" v-if="technical" class="break-all font-mono text-xs text-slate-400">{{ device.kind }}</AppText>
          </div>
          <SharedI2cPins v-if="isSharedI2c" :device="instance" class="rounded-lg border border-white/10 bg-well p-3" />
          <div v-else-if="device.pins" class="space-y-1 rounded-lg border border-white/10 bg-well p-3 text-xs text-slate-300">
            <AppText variant="plain" class="font-medium text-slate-100">{{ $t('pluginWiring') }}</AppText>
            <AppText variant="plain">{{ device.interface.toUpperCase() }} · {{ $t('pinCount', device.pins) }}</AppText>
            <AppText variant="plain" v-if="device.pin_roles?.length">{{ device.pin_roles.join(' · ') }}</AppText>
            <AppText variant="plain" v-if="device.pin_constraints?.fixed_bcm?.length">{{ $t('pluginRequiredPins', [device.pin_constraints.fixed_bcm.join(', ')]) }}</AppText>
          </div>
          <PluginCapabilityFields v-if="device.options_schema?.some(field => !field.hidden)"
            :fields="device.options_schema" :technical="technical" />
          <AppText variant="plain" v-else class="text-sm text-slate-400">{{ $t('pluginNoSettings') }}</AppText>
        </template>

        <template v-else>
          <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">{{ $t(section.hint) }}</AppText>
          <template v-if="section.id === 'outputs'">
            <AppText variant="plain" v-if="definition?.poll_interval_ms" class="text-xs text-slate-400">
              {{ $t(instance ? 'pluginInstancePollingInterval' : 'pluginPollingInterval') }}
              {{ $t('pluginMilliseconds', [definition.poll_interval_ms]) }}
            </AppText>
            <PluginCapabilityFields v-if="outputs.length" :fields="outputs" :technical="technical" />
            <AppText variant="plain" v-else class="text-sm text-slate-400">{{ $t('pluginNoOutputs') }}</AppText>
          </template>
          <ul v-else-if="capabilities.length" class="divide-y divide-white/[.08] rounded-lg border border-white/10">
            <li v-for="capability in capabilities" :key="capability.name">
              <AppAccordion v-if="capability.groups.length">
                <template #summary>
                  <span class="font-medium">{{ capability.label || capability.name }}</span>
                  <code v-if="technical && capability.label !== capability.name" class="text-xs text-slate-400">{{ capability.name }}</code>
                  <span class="text-xs text-slate-400">{{ capability.groups.map(group => $t(group.label)).join(' · ') }}</span>
                </template>
                <div class="space-y-3">
                  <AppText variant="plain" v-for="indicator in capability.indicators" :key="indicator" class="text-xs text-slate-400">{{ $t(indicator) }}</AppText>
                  <div v-for="group in capability.groups" :key="group.label">
                    <AppText variant="plain" as="h3" class="mb-1.5 text-xs font-medium text-slate-300">{{ $t(group.label) }}</AppText>
                    <PluginCapabilityFields :fields="group.fields" :technical="technical" />
                  </div>
                </div>
              </AppAccordion>
              <div v-else class="flex flex-wrap items-baseline gap-x-3 gap-y-1 px-3 py-2.5">
                <span class="font-medium">{{ capability.label || capability.name }}</span>
                <code v-if="technical && capability.label !== capability.name" class="text-xs text-slate-400">{{ capability.name }}</code>
                <span v-for="indicator in capability.indicators" :key="indicator" class="text-xs text-slate-400">{{ $t(indicator) }}</span>
              </div>
            </li>
          </ul>
          <AppText variant="plain" v-else class="text-sm text-slate-400">{{ $t(section.id === 'actions' ? 'pluginNoActions' : 'pluginNoEvents') }}</AppText>
        </template>
      </template>
    </section>

    <footer class="flex shrink-0 flex-wrap items-center justify-between gap-2 border-t border-white/10 px-4 py-3 sm:px-6">
      <AppText variant="plain" as="label" class="flex items-center gap-2 text-xs text-slate-300">
        <AppCheckbox v-model="technical" type="checkbox" class="accent-emerald-300" />
        {{ $t('pluginTechnicalNames') }}
      </AppText>
      <div class="flex flex-wrap gap-2">
        <AppButton v-if="!plugin.builtin" variant="ghost" :disabled="busy"
          @click="emit('uninstall')">{{ $t('uninstallPlugin') }}</AppButton>
      </div>
      <AppText variant="plain" v-if="technical" class="w-full break-all font-mono text-xs text-slate-400">{{ plugin.plugin_id }} · {{ plugin.file }}</AppText>
    </footer>
  </AppDrawer>
</template>
