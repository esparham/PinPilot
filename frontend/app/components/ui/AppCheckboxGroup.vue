<script setup lang="ts">
import AppCheckbox from './AppCheckbox.vue';

defineProps<{
  label?: string;
  options?: { value: string; label: string; disabled?: boolean }[];
}>();
const selected = defineModel<string[]>({ default: () => [] });
</script>

<template>
  <fieldset class="app-checkbox-group">
    <legend v-if="label || $slots.legend">
      <slot name="legend">{{ label }}</slot>
    </legend>
    <template v-if="options">
      <label
        v-for="option in options"
        :key="option.value"
        class="app-checkbox-option"
      >
        <AppCheckbox
          :model-value="selected"
          :value="option.value"
          :disabled="option.disabled"
          @update:model-value="selected = $event as string[]"
        />
        {{ option.label }}
      </label>
    </template>
    <slot v-else />
  </fieldset>
</template>
