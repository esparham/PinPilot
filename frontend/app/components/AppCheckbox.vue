<script setup lang="ts">
const value = defineModel<boolean | string[] | Set<string>>()
</script>

<template>
  <input v-model="value" class="app-checkbox" type="checkbox">
</template>
