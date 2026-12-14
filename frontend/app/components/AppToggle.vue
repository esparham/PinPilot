<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{ asSwitch?: boolean }>()
const pressed = defineModel<boolean>({ required: true })
</script>

<template>
  <AppButton :role="asSwitch ? 'switch' : undefined" :aria-checked="asSwitch ? pressed : undefined"
    :aria-pressed="asSwitch ? undefined : pressed" :variant="pressed ? 'primary' : 'neutral'"
    @click="pressed = !pressed">
    <slot />
  </AppButton>
</template>
