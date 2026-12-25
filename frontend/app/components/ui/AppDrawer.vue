<script setup lang="ts">
import AppDialog from './AppDialog.vue';
defineProps<{ label: string; dismissOnBackdrop?: boolean }>();
const open = defineModel<boolean>('open', { default: false });
const emit = defineEmits<{ dismiss: [] }>();
function dismiss() {
  open.value = false;
  emit('dismiss');
}
</script>

<template>
  <AppDialog
    v-model:open="open"
    class="app-drawer-panel"
    :label="label"
    :dismiss-on-backdrop="dismissOnBackdrop"
    @dismiss="dismiss"
  >
    <slot :close="dismiss" />
  </AppDialog>
</template>
