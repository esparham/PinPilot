<script setup lang="ts">
import { computed, ref, useId } from 'vue';

defineOptions({ inheritAttrs: false });
const id = useId();
const props = defineProps<{
  label?: string;
  id?: string;
  value?: string;
  variant?: 'plain';
}>();
const model = defineModel<string>();
const value = computed({
  get: () => (props.value !== undefined ? props.value : model.value),
  set: (next: string | undefined) => {
    model.value = next;
  },
});
const element = ref<HTMLTextAreaElement>();
defineExpose({
  focus: (options?: FocusOptions) => element.value?.focus(options),
});
</script>

<template>
  <label v-if="label" :for="props.id || id" class="field-label">
    {{ label }}
  </label>
  <textarea
    v-bind="$attrs"
    :id="props.id || id"
    ref="element"
    v-model="value"
    :class="variant !== 'plain' && 'field-control'"
  />
</template>
