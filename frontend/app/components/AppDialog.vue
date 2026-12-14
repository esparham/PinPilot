<script setup lang="ts">
import { watchPostEffect, ref } from 'vue'

defineProps<{ label: string; alert?: boolean }>()
const open = defineModel<boolean>('open', { required: true })
const dialog = ref<HTMLDialogElement | null>(null)

function close() {
  open.value = false
}

watchPostEffect(() => {
  const panel = dialog.value
  if (!panel) return
  if (open.value && !panel.open) panel.showModal()
  if (!open.value && panel.open) panel.close()
})
</script>

<template>
  <dialog ref="dialog" class="app-dialog" :role="alert ? 'alertdialog' : undefined"
    :aria-label="label" @cancel.prevent="close" @close="!dialog?.open && close()">
    <slot :close="close" />
  </dialog>
</template>
