<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string;
    value?: number;
    max?: number;
    tone?: 'accent' | 'primary' | 'neutral' | 'warning' | 'danger';
  }>(),
  { max: 100, tone: 'accent' },
);
</script>

<template>
  <progress
    class="app-progress"
    :aria-label="label"
    :value="value"
    :max="max"
    :data-tone="tone"
  >
    <slot />
  </progress>
</template>
