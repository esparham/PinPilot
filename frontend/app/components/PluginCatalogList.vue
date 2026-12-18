<script setup lang="ts">
import type { PluginSummary } from '~/composables/usePinpilot'

defineProps<{ plugins: PluginSummary[] }>()
defineEmits<{ select: [plugin: PluginSummary] }>()
</script>

<template>
  <ul class="grid gap-2 sm:grid-cols-2">
    <li v-for="plugin in plugins" :key="plugin.plugin_id" class="min-w-0">
      <AppButton type="button" aria-haspopup="dialog"
        class="plugin-choice flex w-full items-center justify-between gap-3 rounded-lg border border-white/10 bg-tile px-3 py-2.5 text-left hover:border-emerald-300/35 hover:bg-emerald-300/[.04] focus-visible:outline-2 focus-visible:outline-emerald-300"
        @click="$emit('select', plugin)">
        <span class="min-w-0">
          <span class="block truncate text-sm font-medium" :title="plugin.name">{{ plugin.name }}</span>
          <span class="block text-xs text-slate-400">v{{ plugin.version }}</span>
        </span>
        <span aria-hidden="true" class="shrink-0 text-lg leading-none text-slate-400">›</span>
      </AppButton>
    </li>
  </ul>
</template>

<style scoped>
.plugin-choice {
  display: flex;
  justify-content: space-between;
  width: 100%;
  text-align: left;
  background: var(--color-tile);
}
</style>
