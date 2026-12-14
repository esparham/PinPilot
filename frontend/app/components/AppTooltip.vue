<script setup lang="ts">
import { ref, useId } from 'vue'

defineProps<{ text: string }>()
const descriptionId = useId()
const dismissed = ref(false)

function dismiss(event: KeyboardEvent) {
  if (dismissed.value) return
  event.stopPropagation()
  dismissed.value = true
}
</script>

<template>
  <span class="app-tooltip" :data-dismissed="dismissed"
    @mouseenter="dismissed = false" @focusin="dismissed = false" @keydown.esc="dismiss">
    <slot :described-by="descriptionId" />
    <span :id="descriptionId" role="tooltip">{{ text }}</span>
  </span>
</template>
