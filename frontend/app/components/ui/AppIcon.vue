<script setup lang="ts">
import { computed } from 'vue';
const props = withDefaults(
  defineProps<{
    name?: string;
    size?: 'sm' | 'md' | 'lg' | 'small' | 'medium' | 'large';
    label?: string;
  }>(),
  { size: 'md' },
);
// Small built-in set; slots accept custom SVGs without unsafe markup or another icon dependency.
const paths: Record<string, string> = {
  home: 'm3 10 9-7 9 7M5 9v12h5v-7h4v7h5V9',
  close: 'm6 6 12 12M6 18 18 6',
  check: 'm5 12 4 4L19 6',
  settings:
    'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2',
  lock: 'M6 10h12a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2Zm2 0V7a4 4 0 0 1 8 0v3m-4 5v2',
  info: 'M12 11v6m0-10v1M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20',
};
const path = computed(() => (props.name ? paths[props.name] : undefined));
</script>

<template>
  <span
    class="app-icon"
    :data-size="size"
    :role="label ? 'img' : undefined"
    :aria-label="label"
    :aria-hidden="label ? undefined : true"
  >
    <slot>
      <svg
        v-if="path"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="1.7"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
      >
        <path :d="path" />
      </svg>
    </slot>
  </span>
</template>
