<script setup lang="ts">
import AppButton from './AppButton.vue';
import AppIcon from './AppIcon.vue';
defineProps<{
  icon?: string;
  label?: string;
  size?: 'sm' | 'md' | 'lg' | 'small' | 'medium' | 'large';
  variant?: 'neutral' | 'primary' | 'accent' | 'danger' | 'ghost' | 'plain';
}>();
</script>

<template>
  <AppButton
    class="app-icon-button"
    :variant="variant"
    :aria-label="label"
    :title="label"
  >
    <slot><AppIcon :name="icon" :size="size" /></slot>
  </AppButton>
</template>
