<script setup lang="ts">
import type { CapabilityField } from '~/types/pluginCapability';

defineOptions({ name: 'PluginCapabilityItem' });
defineProps<{
  capability: {
    name: string;
    label?: string;
    indicators: string[];
    groups: { label: string; fields: CapabilityField[] }[];
  };
  technical: boolean;
}>();
</script>

<template>
  <li>
    <AppAccordion v-if="capability.groups.length">
      <template #summary>
        <span class="font-medium">
          {{ capability.label || capability.name }}
        </span>
        <code
          v-if="technical && capability.label !== capability.name"
          class="text-xs text-slate-400"
        >
          {{ capability.name }}
        </code>
        <span class="text-xs text-slate-400">
          {{ capability.groups.map((group) => $t(group.label)).join(' · ') }}
        </span>
      </template>
      <div class="space-y-3">
        <AppText
          variant="plain"
          v-for="indicator in capability.indicators"
          :key="indicator"
          class="text-xs text-slate-400"
        >
          {{ $t(indicator) }}
        </AppText>
        <div v-for="group in capability.groups" :key="group.label">
          <AppText
            variant="plain"
            as="h3"
            class="mb-1.5 text-xs font-medium text-slate-300"
          >
            {{ $t(group.label) }}
          </AppText>
          <PluginCapabilityFields
            :fields="group.fields"
            :technical="technical"
          />
        </div>
      </div>
    </AppAccordion>
    <div
      v-else
      class="flex flex-wrap items-baseline gap-x-3 gap-y-1 rounded-xl border border-white/10 px-3 py-2.5"
    >
      <span class="font-medium">{{ capability.label || capability.name }}</span>
      <code
        v-if="technical && capability.label !== capability.name"
        class="text-xs text-slate-400"
      >
        {{ capability.name }}
      </code>
      <span
        v-for="indicator in capability.indicators"
        :key="indicator"
        class="text-xs text-slate-400"
      >
        {{ $t(indicator) }}
      </span>
    </div>
  </li>
</template>
