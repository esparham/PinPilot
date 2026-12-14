<script setup lang="ts">
const value = defineModel<string>()
</script>

<template>
  <textarea v-model="value" class="field-control" />
</template>
