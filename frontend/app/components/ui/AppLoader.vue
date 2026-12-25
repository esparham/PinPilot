<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string;
    size?: 'sm' | 'md' | 'lg';
    inline?: boolean;
  }>(),
  {
    size: 'md',
    inline: false,
  },
);
</script>

<template>
  <div
    class="app-loader"
    :class="[`app-loader-${size}`, { 'app-loader-inline': inline }]"
    role="status"
    aria-live="polite"
  >
    <span class="app-loader-ring" aria-hidden="true" />
    <span v-if="label || $slots.default" class="app-loader-label">
      <slot>{{ label }}</slot>
    </span>
  </div>
</template>
