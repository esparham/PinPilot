<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{ label: string; pages: number; previousLabel: string; nextLabel: string }>()
const page = defineModel<number>({ required: true })
</script>

<template>
  <nav class="app-pagination" :aria-label="label">
    <AppButton :disabled="page <= 1" @click="page--">{{ previousLabel }}</AppButton>
    <slot :page="page" :pages="pages">
      <span aria-current="page">{{ page }} / {{ pages }}</span>
    </slot>
    <AppButton :disabled="page >= pages" @click="page++">{{ nextLabel }}</AppButton>
  </nav>
</template>
