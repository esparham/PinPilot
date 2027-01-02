<script setup lang="ts">
defineProps<{
  open: boolean
  labelledby: string
  inert?: boolean
  expanded?: boolean
}>()
const emit = defineEmits<{ dismiss: [] }>()
</script>

<template>
  <Teleport to="#teleports">
    <Transition
      name="menu"
      @before-leave="(element) => element.setAttribute('inert', '')"
    >
      <AppModal
        v-if="open"
        class="workflow-picker"
        :class="expanded ? 'workflow-picker-expanded' : 'workflow-picker-docked'"
        :inline="!expanded"
        :aria-labelledby="labelledby"
        :inert="inert"
        @dismiss="emit('dismiss')"
        @keydown.esc="
          !expanded &&
          !$event.defaultPrevented &&
          ($event.stopPropagation(), emit('dismiss'))
        "
      >
        <header class="workflow-picker-header">
          <slot name="header" />
        </header>
        <slot />
      </AppModal>
    </Transition>
  </Teleport>
</template>
