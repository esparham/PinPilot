<script setup lang="ts">
withDefaults(defineProps<{
  type?: 'button' | 'submit' | 'reset'
  variant?: 'neutral' | 'primary' | 'danger' | 'ghost'
}>(), { type: 'button', variant: 'neutral' })
</script>

<template>
  <button :type="type" class="app-button" :class="'app-button-' + variant"><slot /></button>
</template>
