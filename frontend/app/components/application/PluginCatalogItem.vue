<script setup lang="ts">
defineOptions({ name: 'PluginCatalogItem' });
defineProps<{ name: string; version: string }>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <li class="min-w-0">
    <AppButton
      type="button"
      aria-haspopup="dialog"
      class="plugin-choice flex w-full items-center justify-between gap-3 rounded-lg border border-white/10 bg-tile px-3 py-2.5 text-left hover:border-emerald-300/35 hover:bg-emerald-300/[.04] focus-visible:outline-2 focus-visible:outline-emerald-300"
      @click="emit('select')"
    >
      <span class="min-w-0">
        <span class="block truncate text-sm font-medium" :title="name">
          {{ name }}
        </span>
        <span class="block text-xs text-slate-400">v{{ version }}</span>
      </span>
      <span
        aria-hidden="true"
        class="shrink-0 text-lg leading-none text-slate-400"
      >
        ›
      </span>
    </AppButton>
  </li>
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
