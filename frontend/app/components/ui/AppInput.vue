<script setup lang="ts">
import { computed, ref, useId } from 'vue';

defineOptions({ inheritAttrs: false });
const id = useId();
const props = defineProps<{
  label?: string;
  id?: string;
  type?:
    | 'text'
    | 'search'
    | 'number'
    | 'range'
    | 'date'
    | 'time'
    | 'datetime-local'
    | 'month'
    | 'week'
    | 'color'
    | 'email'
    | 'password'
    | 'tel'
    | 'url';
  value?: string | number;
  variant?: 'plain';
}>();
const [model, modifiers] = defineModel<string | number, 'trim' | 'number'>();
const value = computed({
  get: () => (props.value !== undefined ? props.value : model.value),
  set: (next: string | number | undefined) => {
    if (modifiers.trim && typeof next === 'string') next = next.trim();
    if (modifiers.number && typeof next === 'string') {
      const number = Number.parseFloat(next);
      if (!Number.isNaN(number)) next = number;
    }
    model.value = next;
  },
});
const element = ref<HTMLInputElement>();
defineExpose({
  focus: (options?: FocusOptions) => element.value?.focus(options),
  select: () => element.value?.select(),
});
</script>

<template>
  <label v-if="label" :for="props.id || id" class="field-label">
    {{ label }}
  </label>
  <input
    v-bind="$attrs"
    :id="props.id || id"
    ref="element"
    v-model="value"
    :class="variant !== 'plain' && 'field-control'"
    :type="type ?? 'text'"
  />
</template>
