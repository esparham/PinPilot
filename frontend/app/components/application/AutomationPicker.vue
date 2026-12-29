<script setup lang="ts">
defineProps<{
  open: boolean
  labelledby: string
  inert?: boolean
}>()
const emit = defineEmits<{ dismiss: [] }>()
</script>

<template>
  <Teleport to="body">
    <Transition
      name="menu"
      @before-leave="(element) => element.setAttribute('inert', '')"
    >
      <aside
        v-if="open"
        class="workflow-picker"
        data-select-overlay
        :aria-labelledby="labelledby"
        :inert="inert"
        @keydown.esc.stop="emit('dismiss')"
      >
        <header class="workflow-picker-header">
          <slot name="header" />
        </header>
        <slot />
      </aside>
    </Transition>
  </Teleport>
</template>
