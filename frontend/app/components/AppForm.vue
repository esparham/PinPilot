<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{ submitLabel?: string; busy?: boolean }>()
</script>

<template>
  <form class="app-stack" :aria-busy="busy || undefined">
    <slot />
    <slot name="actions">
      <AppButton v-if="submitLabel" type="submit" variant="primary" :disabled="busy">{{ submitLabel }}</AppButton>
    </slot>
  </form>
</template>
