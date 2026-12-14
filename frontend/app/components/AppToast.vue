<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{ dismissLabel?: string }>()
const open = defineModel<boolean>('open', { default: true })

function close() {
  open.value = false
}
</script>

<template>
  <div class="app-toast-region">
    <div role="status">
      <div v-if="open" class="app-toast">
        <slot :close="close" />
        <AppButton v-if="dismissLabel" variant="ghost" @click="close">{{ dismissLabel }}</AppButton>
      </div>
    </div>
  </div>
</template>
