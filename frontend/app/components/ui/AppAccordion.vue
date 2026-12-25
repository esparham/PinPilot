<script setup lang="ts">
import { useId } from 'vue';
defineProps<{ label?: string }>();
const open = defineModel<boolean>('open', { default: false });
const id = useId();
</script>

<template>
  <div class="app-accordion" :data-open="open">
    <button
      type="button"
      class="app-accordion-summary"
      :aria-expanded="open"
      :aria-controls="id"
      @click="open = !open"
    >
      <span class="app-accordion-label">
        <slot name="summary">{{ label }}</slot>
      </span>
      <svg
        class="app-accordion-chevron"
        viewBox="0 0 20 20"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="m5 7.5 5 5 5-5"
          stroke="currentColor"
          stroke-width="1.6"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </button>
    <div :id="id" class="app-accordion-collapse" :inert="!open">
      <div class="app-accordion-inner">
        <div class="app-accordion-content"><slot /></div>
      </div>
    </div>
  </div>
</template>
