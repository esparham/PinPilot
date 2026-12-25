<script setup lang="ts">
import { ref } from 'vue';

withDefaults(
  defineProps<{
    as?: 'p' | 'span' | 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6' | 'label';
    variant?: 'body' | 'heading' | 'muted' | 'label' | 'plain';
  }>(),
  { as: 'p', variant: 'body' },
);
const element = ref<HTMLElement>();
defineExpose({
  focus: (options?: FocusOptions) => element.value?.focus(options),
});
</script>

<template>
  <component
    :is="as"
    ref="element"
    :class="variant !== 'plain' && ['app-text', 'app-text-' + variant]"
  >
    <slot />
  </component>
</template>
