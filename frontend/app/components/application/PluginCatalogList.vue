<script setup lang="ts">
import type { PluginSummary } from '~/composables/usePinpilot';

defineProps<{ plugins: PluginSummary[] }>();
defineEmits<{ select: [plugin: PluginSummary] }>();
</script>

<template>
  <ul class="grid gap-2 sm:grid-cols-2">
    <PluginCatalogItem
      v-for="plugin in plugins"
      :key="plugin.plugin_id"
      :name="plugin.name"
      :version="plugin.version"
      @select="$emit('select', plugin)"
    />
  </ul>
</template>
