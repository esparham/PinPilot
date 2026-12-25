<script setup lang="ts">
import AppButton from './AppButton.vue';

defineOptions({ name: 'AppStepperStep' });
defineProps<{
  label: string;
  disabled?: boolean;
  selected: boolean;
  interactive?: boolean;
}>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <li :aria-current="selected ? 'step' : undefined">
    <AppButton v-if="interactive" :disabled="disabled" @click="emit('select')">
      {{ label }}
    </AppButton>
    <span v-else>{{ label }}</span>
  </li>
</template>
