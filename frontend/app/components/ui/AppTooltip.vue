<script setup lang="ts">
import { ref, useId } from 'vue';

defineProps<{ text?: string; message?: string; label?: string }>();
const descriptionId = useId();
const dismissed = ref(false);

function dismiss(event: KeyboardEvent) {
  if (dismissed.value) return;
  event.stopPropagation();
  dismissed.value = true;
}
</script>

<template>
  <span
    class="app-tooltip"
    :data-dismissed="dismissed"
    @mouseenter="dismissed = false"
    @focusin="dismissed = false"
    @keydown.esc="dismiss"
  >
    <slot :described-by="descriptionId">
      <button
        type="button"
        class="app-tooltip-trigger"
        :aria-describedby="descriptionId"
      >
        {{ label }}
      </button>
    </slot>
    <span :id="descriptionId" role="tooltip">{{ text ?? message }}</span>
  </span>
</template>
