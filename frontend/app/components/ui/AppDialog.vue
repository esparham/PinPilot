<script setup lang="ts">
import { watchPostEffect, ref } from 'vue';

const props = defineProps<{
  label: string;
  alert?: boolean;
  dismissOnBackdrop?: boolean;
}>();
const emit = defineEmits<{ dismiss: [] }>();
const open = defineModel<boolean>('open', { default: false });
const dialog = ref<HTMLDialogElement | null>(null);

function close() {
  if (!open.value) return;
  open.value = false;
  emit('dismiss');
}

function backdrop(event: MouseEvent) {
  if (!props.dismissOnBackdrop || event.target !== dialog.value) return;
  const bounds = dialog.value!.getBoundingClientRect();
  if (
    event.clientX < bounds.left ||
    event.clientX > bounds.right ||
    event.clientY < bounds.top ||
    event.clientY > bounds.bottom
  )
    close();
}
watchPostEffect(() => {
  const panel = dialog.value;
  if (!panel) return;
  if (open.value && !panel.open) panel.showModal();
  if (!open.value && panel.open) panel.close();
});
</script>

<template>
  <dialog
    ref="dialog"
    class="app-dialog"
    data-select-overlay
    :role="alert ? 'alertdialog' : undefined"
    :aria-label="label"
    @click="backdrop"
    @cancel.prevent="close"
    @close="!dialog?.open && close()"
  >
    <slot :close="close" />
  </dialog>
</template>
