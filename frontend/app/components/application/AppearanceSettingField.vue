<script setup lang="ts">
defineOptions({ name: 'AppearanceSettingField' });
defineProps<{
  label: string;
  modelValue: string;
  options: { value: string; label: string }[];
}>();
const emit = defineEmits<{ 'update:modelValue': [value: string] }>();
</script>

<template>
  <div>
    <AppText variant="plain" class="field-label">{{ label }}</AppText>
    <AppSelect
      :model-value="modelValue"
      @update:model-value="emit('update:modelValue', $event)"
      :label="label"
      :options="options"
    />
  </div>
</template>
