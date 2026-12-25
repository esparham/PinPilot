<script setup lang="ts">
withDefaults(defineProps<{ lines?: number }>(), { lines: 1 });
</script>

<template>
  <div class="app-skeleton-group" aria-hidden="true">
    <div v-for="line in lines" :key="line" class="app-skeleton" />
  </div>
</template>
