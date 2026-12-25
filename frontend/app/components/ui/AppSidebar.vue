<script setup lang="ts">
import AppNavbar from './AppNavbar.vue';

defineProps<{
  title?: string;
  label?: string;
  items?: { href: string; label: string; current?: boolean }[];
}>();
</script>

<template>
  <aside class="app-sidebar">
    <header v-if="title || $slots.header">
      <slot name="header">
        <strong>{{ title }}</strong>
      </slot>
    </header>
    <AppNavbar v-if="items" :label="label || title" :items="items" />
    <slot />
    <footer v-if="$slots.footer"><slot name="footer" /></footer>
  </aside>
</template>
