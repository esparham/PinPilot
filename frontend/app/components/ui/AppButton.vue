<script setup lang="ts">
import { ref } from 'vue';

withDefaults(
  defineProps<{
    type?: 'button' | 'submit' | 'reset';
    variant?: 'neutral' | 'accent' | 'primary' | 'danger' | 'ghost' | 'plain';
  }>(),
  { type: 'button', variant: 'neutral' },
);
const element = ref<HTMLButtonElement>();
defineExpose({
  focus: (options?: FocusOptions) => element.value?.focus(options),
});
</script>

<template>
  <button
    ref="element"
    :type="type"
    :class="variant !== 'plain' && ['app-button', 'app-button-' + variant]"
  >
    <slot />
  </button>
</template>
