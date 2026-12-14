<script setup lang="ts">
defineProps<{ title?: string; description?: string }>()
</script>

<template>
  <div class="app-card app-stack">
    <header v-if="title || description || $slots.header">
      <slot name="header">
        <strong v-if="title">{{ title }}</strong>
        <p v-if="description" class="app-item-description">{{ description }}</p>
      </slot>
    </header>
    <slot />
    <footer v-if="$slots.footer"><slot name="footer" /></footer>
  </div>
</template>
