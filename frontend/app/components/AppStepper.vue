<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{ steps: { value: string; label: string; disabled?: boolean }[]; interactive?: boolean }>()
const current = defineModel<string>({ required: true })
</script>

<template>
  <ol class="app-stepper">
    <li v-for="step in steps" :key="step.value" :aria-current="step.value === current ? 'step' : undefined">
      <AppButton v-if="interactive" :disabled="step.disabled" @click="current = step.value">
        {{ step.label }}
      </AppButton>
      <span v-else>{{ step.label }}</span>
    </li>
  </ol>
</template>
