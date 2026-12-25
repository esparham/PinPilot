<script setup lang="ts">
import { computed, watchEffect } from 'vue';
import AppButton from './AppButton.vue';
const props = defineProps<{
  label: string;
  pages: number;
  previousLabel: string;
  nextLabel: string;
}>();
const page = defineModel<number>({ default: 1 });
const count = computed(() =>
  Number.isFinite(props.pages) ? Math.max(1, Math.floor(props.pages)) : 1,
);
watchEffect(() => {
  const next = Number.isFinite(page.value)
    ? Math.min(count.value, Math.max(1, Math.floor(page.value)))
    : 1;
  if (page.value !== next) page.value = next;
});
</script>

<template>
  <nav class="app-pagination" :aria-label="label">
    <AppButton :disabled="page <= 1" @click="page--">
      {{ previousLabel }}
    </AppButton>
    <slot :page="page" :pages="count">
      <span aria-current="page">{{ page }} / {{ count }}</span>
    </slot>
    <AppButton :disabled="page >= count" @click="page++">
      {{ nextLabel }}
    </AppButton>
  </nav>
</template>
