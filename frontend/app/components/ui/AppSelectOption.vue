<script setup lang="ts">
defineOptions({ name: 'AppSelectOption' });
defineProps<{
  id: string;
  label: string;
  selected: boolean;
  active: boolean;
  disabled?: boolean;
  searchable: boolean;
}>();
const emit = defineEmits<{ choose: [] }>();
</script>

<template>
  <button
    :id="id"
    type="button"
    role="option"
    tabindex="-1"
    :aria-selected="selected"
    :disabled="disabled"
    class="app-select-option"
    :class="[
      selected && 'app-select-option-selected',
      active && 'app-select-option-active',
      disabled && 'app-select-option-disabled',
    ]"
    @mousedown="searchable && $event.preventDefault()"
    @click="emit('choose')"
  >
    <span>{{ label }}</span>
    <span v-if="selected" aria-hidden="true" class="app-select-check">✓</span>
  </button>
</template>
