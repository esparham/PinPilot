<script setup lang="ts">
defineProps<{ type?: 'text' | 'search' | 'number' | 'range' | 'date' | 'time' | 'datetime-local' | 'month' | 'week' | 'color' | 'email' | 'password' | 'tel' | 'url' }>()
const value = defineModel<string | number>()
</script>

<template>
  <input v-model="value" class="field-control" :type="type ?? 'text'">
</template>
