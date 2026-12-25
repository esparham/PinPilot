<script setup lang="ts">
import type { DeviceDefinition, PortDefinition } from '~/types/pinpilot';
import type { CapabilityField } from '~/types/pluginCapability';

defineOptions({ name: 'PluginDetailsSection' });
defineProps<{
  section: { id: string; hint?: string };
  active: boolean;
  device?: DeviceDefinition & { poll_interval_ms?: number };
  outputs: PortDefinition[];
  technical: boolean;
  setupPage: string;
  isSharedI2c: boolean;
  capabilities: {
    name: string;
    label?: string;
    indicators: string[];
    groups: { label: string; fields: CapabilityField[] }[];
  }[];
}>();
</script>

<template>
  <section
    v-show="active"
    :id="`plugin-details-panel-${section.id}`"
    role="tabpanel"
    :aria-labelledby="`plugin-details-tab-${section.id}`"
    tabindex="0"
    class="min-h-0 flex-1 space-y-4 overflow-y-auto px-4 py-4 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-emerald-300 sm:px-6"
  >
    <template v-if="active && device">
      <template v-if="section.id === 'setup'">
        <div class="space-y-2 text-sm text-slate-300">
          <AppText
            variant="plain"
            v-if="device.description"
            class="leading-relaxed"
          >
            {{ device.description }}
          </AppText>
          <AppText variant="plain" class="text-xs text-slate-400">
            {{ $t('pluginConfigureIn', [$t(setupPage)]) }}
            <template v-if="device.panels?.setup || device.setup_editor">
              {{ $t('pluginCustomSetup') }}
            </template>
          </AppText>
          <AppText
            variant="plain"
            v-if="technical"
            class="break-all font-mono text-xs text-slate-400"
          >
            {{ device.kind }}
          </AppText>
        </div>
        <SharedI2cPins
          v-if="isSharedI2c"
          hide-users
          class="rounded-lg border border-white/10 bg-well p-3"
        />
        <div
          v-else-if="device.pins"
          class="space-y-1 rounded-lg border border-white/10 bg-well p-3 text-xs text-slate-300"
        >
          <AppText variant="plain" class="font-medium text-slate-100">
            {{ $t('pluginWiring') }}
          </AppText>
          <AppText variant="plain">
            {{ device.interface.toUpperCase() }} ·
            {{ $t('pinCount', device.pins) }}
          </AppText>
          <AppText variant="plain" v-if="device.pin_roles?.length">
            {{ device.pin_roles.join(' · ') }}
          </AppText>
          <AppText
            variant="plain"
            v-if="device.pin_constraints?.fixed_bcm?.length"
          >
            {{
              $t('pluginRequiredPins', [
                device.pin_constraints.fixed_bcm.join(', '),
              ])
            }}
          </AppText>
        </div>
        <PluginCapabilityFields
          v-if="device.options_schema?.some((field) => !field.hidden)"
          :fields="device.options_schema"
          :technical="technical"
        />
        <AppText variant="plain" v-else class="text-sm text-slate-400">
          {{ $t('pluginNoSettings') }}
        </AppText>
      </template>

      <template v-else>
        <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">
          {{ $t(section.hint!) }}
        </AppText>
        <template v-if="section.id === 'outputs'">
          <AppText
            variant="plain"
            v-if="device.poll_interval_ms"
            class="text-xs text-slate-400"
          >
            {{ $t('pluginPollingInterval') }}
            {{ $t('pluginMilliseconds', [device.poll_interval_ms]) }}
          </AppText>
          <PluginCapabilityFields
            v-if="outputs.length"
            :fields="outputs"
            :technical="technical"
          />
          <AppText variant="plain" v-else class="text-sm text-slate-400">
            {{ $t('pluginNoOutputs') }}
          </AppText>
        </template>
        <ul v-else-if="capabilities.length" class="space-y-1.5">
          <PluginCapabilityItem
            v-for="capability in capabilities"
            :key="capability.name"
            :capability="capability"
            :technical="technical"
          />
        </ul>
        <AppText variant="plain" v-else class="text-sm text-slate-400">
          {{
            $t(section.id === 'actions' ? 'pluginNoActions' : 'pluginNoEvents')
          }}
        </AppText>
      </template>
    </template>
  </section>
</template>
