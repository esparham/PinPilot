<script setup lang="ts">
import AppModal from './AppModal.vue'

defineOptions({ inheritAttrs: false })

defineProps<{ label: string; dismissOnBackdrop?: boolean }>()
const open = defineModel<boolean>('open', { required: true })
const emit = defineEmits<{ dismiss: [] }>()

function dismiss() {
  open.value = false
  emit('dismiss')
}
</script>

<template>
  <Teleport to="body">
    <Transition name="drawer">
      <AppModal v-if="open" v-bind="$attrs" drawer :aria-label="label" :dismiss-on-backdrop="dismissOnBackdrop" @dismiss="dismiss">
        <slot :close="dismiss" />
      </AppModal>
    </Transition>
  </Teleport>
</template>
