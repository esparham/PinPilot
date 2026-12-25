<script setup lang="ts">
defineOptions({ name: 'RecipeDeviceAssignment' });
defineProps<{
  kind: string;
  label: string;
  modelValue: string;
  busy: boolean;
  options: { value: string; label: string }[];
  hasDevices: boolean;
}>();
const emit = defineEmits<{ 'update:modelValue': [value: string] }>();
</script>

<template>
  <div class="field-label">
    {{ label }}
    <AppSelect
      :model-value="modelValue"
      :disabled="busy"
      :label="label"
      :options="options"
      @update:model-value="emit('update:modelValue', $event)"
    />
    <NuxtLink
      v-if="!hasDevices"
      :to="{ path: '/hardware', query: { add: kind } }"
      class="text-emerald-300 underline"
    >
      {{ $t('addADevice') }}
    </NuxtLink>
  </div>
</template>
