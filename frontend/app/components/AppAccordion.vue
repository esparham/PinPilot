<script setup lang="ts">
defineProps<{ label?: string }>()
const open = defineModel<boolean>('open')

function toggle(event: Event) {
  open.value = (event.currentTarget as HTMLDetailsElement).open
}
</script>

<template>
  <details :open="open" class="app-accordion" @toggle="toggle">
    <summary class="app-accordion-summary">
      <span class="app-accordion-label"><slot name="summary">{{ label }}</slot></span>
      <svg class="app-accordion-chevron" viewBox="0 0 20 20" fill="none" aria-hidden="true">
        <path d="m5 7.5 5 5 5-5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </summary>
    <div class="app-accordion-content"><slot /></div>
  </details>
</template>
