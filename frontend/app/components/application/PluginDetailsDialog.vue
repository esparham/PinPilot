<script setup lang="ts">
import type { PluginSummary } from '~/composables/usePinpilot';

const props = defineProps<{ plugin: PluginSummary; busy: boolean }>();
const emit = defineEmits<{ dismiss: []; uninstall: [] }>();
const opened = ref(true);

const kind = ref(props.plugin.devices[0]?.kind || '');
const technical = ref(false);
const sections = [
  { id: 'setup', label: 'pluginSetupOptions' },
  { id: 'actions', label: 'pluginActions', hint: 'pluginActionsHint' },
  { id: 'events', label: 'pluginEvents', hint: 'pluginEventsHint' },
  { id: 'outputs', label: 'pluginOutputs', hint: 'pluginOutputsHint' },
] as const;
const current = ref<(typeof sections)[number]['id']>('setup');

const device = computed(() =>
  props.plugin.devices.find((device) => device.kind === kind.value),
);
const outputs = computed(() =>
  (device.value?.outputs || []).filter((field) => !field.hidden),
);
const capabilities = computed(() =>
  current.value === 'actions'
    ? (device.value?.actions || []).map((action) => ({
        name: action.name,
        label: action.label,
        indicators: [action.dynamic_result ? 'pluginDynamicResult' : ''].filter(
          Boolean,
        ),
        groups: [
          {
            label: 'pluginParameters',
            fields: (action.parameters || []).map((field) => ({
              ...field,
              required: field.required ?? !Object.hasOwn(field, 'default'),
            })),
          },
          { label: 'pluginResult', fields: action.result || [] },
        ].filter((group) => group.fields.some((field) => !field.hidden)),
      }))
    : (device.value?.events || []).map((event) => ({
        name: event.name,
        label: event.label,
        indicators: [],
        groups: event.payload?.some((field) => !field.hidden)
          ? [{ label: 'pluginEventPayload', fields: event.payload }]
          : [],
      })),
);
const setupPage = computed(() =>
  props.plugin.group === 'data_sources' ? 'dataSources' : 'hardware',
);
const isSharedI2c = computed(
  () => device.value?.interface === 'i2c' && device.value.pins === 0,
);
</script>

<template>
  <AppDrawer
    v-model:open="opened"
    :label="plugin.name"
    dismiss-on-backdrop
    class="flex flex-col"
    @dismiss="emit('dismiss')"
  >
    <header class="shrink-0 border-b border-white/10 px-4 py-3 sm:px-6 sm:py-4">
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <AppText as="h2" variant="heading">{{ plugin.name }}</AppText>
          <AppText variant="muted">
            v{{ plugin.version }} ·
            {{ $t(plugin.builtin ? 'builtIn' : 'market.external') }}
          </AppText>
          <AppText v-if="plugin.requires_pinpilot" variant="muted" class="mt-1 text-xs">
            {{ $t('pluginRequiresPinpilot', [plugin.requires_pinpilot]) }}
          </AppText>
          <div
            v-if="plugin.author || plugin.author_url || plugin.repository_url"
            class="mt-2 flex flex-wrap gap-x-4 gap-y-1 break-all text-xs"
          >
            <AppLink
              variant="plain"
              v-if="plugin.author_url"
              :href="plugin.author_url"
              target="_blank"
              rel="noopener noreferrer"
              class="text-emerald-200 underline"
            >
              {{ plugin.author || $t('pluginAuthorPage') }}
            </AppLink>
            <span v-else-if="plugin.author" class="text-slate-300">
              {{ plugin.author }}
            </span>
            <AppLink
              variant="plain"
              v-if="plugin.repository_url"
              :href="plugin.repository_url"
              target="_blank"
              rel="noopener noreferrer"
              class="text-emerald-200 underline"
            >
              {{ $t('pluginRepository') }}
            </AppLink>
          </div>
        </div>
        <AppButton
          variant="ghost"
          data-modal-focus
          :aria-label="$t('closeDialog')"
          @click="emit('dismiss')"
        >
          ×
        </AppButton>
      </div>
      <div v-if="plugin.devices.length > 1" class="mt-3 flex flex-wrap gap-3">
        <div class="field-label min-w-0">
          {{ $t('componentType') }}
          <AppSelect
            v-model="kind"
            :label="$t('componentType')"
            :options="
              plugin.devices.map((item) => ({
                value: item.kind,
                label: item.name,
              }))
            "
          />
        </div>
      </div>
    </header>

    <div
      role="tablist"
      :aria-label="$t('pluginCapabilities')"
      class="flex shrink-0 gap-4 overflow-x-auto border-b border-white/10 px-4 sm:px-6"
      @keydown="navigateTabs"
    >
      <AppButton
        variant="plain"
        v-for="section in sections"
        :id="`plugin-details-tab-${section.id}`"
        :key="section.id"
        type="button"
        role="tab"
        :aria-selected="current === section.id"
        :aria-controls="`plugin-details-panel-${section.id}`"
        :tabindex="current === section.id ? 0 : -1"
        class="shrink-0 border-b-2 border-transparent py-2.5 text-sm font-medium text-slate-400 hover:text-slate-100 aria-selected:border-emerald-300 aria-selected:text-emerald-200"
        @click="current = section.id"
      >
        {{ $t(section.label) }}
      </AppButton>
    </div>

    <PluginDetailsSection
      v-for="section in sections"
      :key="section.id"
      :section="section"
      :active="current === section.id"
      :device="device"
      :outputs="outputs"
      :technical="technical"
      :setup-page="setupPage"
      :is-shared-i2c="isSharedI2c"
      :capabilities="capabilities"
    />

    <footer
      class="flex shrink-0 flex-wrap items-center justify-between gap-2 border-t border-white/10 px-4 py-3 sm:px-6"
    >
      <AppText
        variant="plain"
        as="label"
        class="flex items-center gap-2 text-xs text-slate-300"
      >
        <AppCheckbox
          v-model="technical"
          type="checkbox"
          class="accent-emerald-300"
        />
        {{ $t('pluginTechnicalNames') }}
      </AppText>
      <div class="flex flex-wrap gap-2">
        <AppButton
          v-if="!plugin.builtin"
          variant="ghost"
          :disabled="busy"
          @click="emit('uninstall')"
        >
          {{ $t('uninstallPlugin') }}
        </AppButton>
      </div>
      <AppText
        variant="plain"
        v-if="technical"
        class="w-full break-all font-mono text-xs text-slate-400"
      >
        {{ plugin.plugin_id }} · {{ plugin.file }}
      </AppText>
    </footer>
  </AppDrawer>
</template>
