<script setup lang="ts">
defineProps<{ title?: string; description?: string }>()
</script>

<template>
  <div class="app-empty-state app-stack">
    <slot name="icon" />
    <slot>
      <strong v-if="title">{{ title }}</strong>
      <p v-if="description" class="app-item-description">{{ description }}</p>
    </slot>
    <slot name="actions" />
  </div>
</template>
