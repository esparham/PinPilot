<script setup lang="ts">
defineProps<{ value: unknown }>();
</script>

<template>
  <pre
    tabindex="0"
    class="scrollable-preview max-h-80 overflow-auto whitespace-pre-wrap break-words rounded-lg border border-slate-700/60 bg-inset/20 p-3 font-mono text-xs leading-relaxed text-slate-200"
    >{{
      typeof value === 'string' ? value : JSON.stringify(value, null, 2)
    }}</pre>
</template>
