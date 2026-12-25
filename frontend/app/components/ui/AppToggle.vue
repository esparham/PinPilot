<script setup lang="ts">
import AppButton from './AppButton.vue';

defineProps<{ asSwitch?: boolean }>();
const pressed = defineModel<boolean>({ default: false });
</script>

<template>
  <AppButton
    :role="asSwitch ? 'switch' : undefined"
    :aria-checked="asSwitch ? pressed : undefined"
    :aria-pressed="asSwitch ? undefined : pressed"
    :variant="pressed ? 'primary' : 'neutral'"
    @click="pressed = !pressed"
  >
    <slot />
  </AppButton>
</template>
