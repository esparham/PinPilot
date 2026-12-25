<script setup lang="ts">
import AppStepperStep from './AppStepperStep.vue';

defineProps<{
  steps: { value: string; label: string; disabled?: boolean }[];
  interactive?: boolean;
}>();
const current = defineModel<string>({ default: '' });
</script>

<template>
  <ol class="app-stepper">
    <AppStepperStep
      v-for="step in steps"
      :key="step.value"
      :label="step.label"
      :disabled="step.disabled"
      :selected="step.value === current"
      :interactive="interactive"
      @select="current = step.value"
    />
  </ol>
</template>
