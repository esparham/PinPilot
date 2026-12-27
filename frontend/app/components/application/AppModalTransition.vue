<script setup lang="ts">
defineProps<{ inline?: boolean }>()
</script>

<!-- Keep the transition outside the modal’s v-if so parent-driven removal can animate. -->
<template>
  <Teleport to="#teleports" :disabled="inline">
    <Transition name="modal" appear>
      <slot />
    </Transition>
  </Teleport>
</template>
