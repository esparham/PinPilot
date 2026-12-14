<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{ title?: string; message?: string; urgent?: boolean; dismissLabel?: string }>()
const emit = defineEmits<{ dismiss: [] }>()
</script>

<template>
  <div class="app-alert">
    <div :role="urgent ? 'alert' : 'status'">
      <strong v-if="title">{{ title }}</strong>
      <slot><p v-if="message" class="app-item-description">{{ message }}</p></slot>
    </div>
    <div v-if="dismissLabel || $slots.actions" class="app-flex">
      <slot name="actions" />
      <AppButton v-if="dismissLabel" variant="ghost" @click="emit('dismiss')">{{ dismissLabel }}</AppButton>
    </div>
  </div>
</template>
