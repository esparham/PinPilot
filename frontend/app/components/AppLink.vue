<script setup lang="ts">
defineProps<{ variant?: 'plain' }>()
</script>

<template>
  <a :class="variant !== 'plain' && 'app-link'"><slot /></a>
</template>
