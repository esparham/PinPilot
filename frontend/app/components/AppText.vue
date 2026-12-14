<script setup lang="ts">
withDefaults(defineProps<{
  as?: 'p' | 'span' | 'h1' | 'h2' | 'h3' | 'h4' | 'label'
  variant?: 'body' | 'heading' | 'muted' | 'label'
}>(), { as: 'p', variant: 'body' })
</script>

<template>
  <component :is="as" class="app-text" :class="'app-text-' + variant"><slot /></component>
</template>
