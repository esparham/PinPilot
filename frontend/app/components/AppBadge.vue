<script setup lang="ts">
defineProps<{ label?: string; tone?: 'neutral' | 'accent' | 'warning' | 'danger' }>()
</script>

<template>
  <span class="app-badge" :data-tone="tone"><slot>{{ label }}</slot></span>
</template>
