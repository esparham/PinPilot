<script setup lang="ts">
import { useId } from 'vue';
import type { SelectOption } from './AppSelect.vue';

defineProps<{
  label: string;
  options: SelectOption[];
  disabled?: boolean;
  required?: boolean;
}>();
const model = defineModel<string>({ required: true });
const name = useId();
</script>

<template>
  <fieldset class="app-radio-group" :disabled="disabled">
    <legend class="field-label">{{ label }}</legend>
    <label
      v-for="option in options"
      :key="option.value"
      class="app-radio-option"
    >
      <input
        v-model="model"
        type="radio"
        :name="name"
        :value="option.value"
        :disabled="option.disabled"
        :required="required"
      />
      {{ option.label }}
    </label>
  </fieldset>
</template>
