<script setup lang="ts">
defineProps<{
  label?: string;
  tone?: 'neutral' | 'primary' | 'accent' | 'warning' | 'danger';
  variant?: 'plain';
}>();
</script>

<template>
  <span :class="variant !== 'plain' && 'app-badge'" :data-tone="tone">
    <slot>{{ label }}</slot>
  </span>
</template>
