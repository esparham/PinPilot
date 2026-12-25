<script setup lang="ts">
import AppLink from './AppLink.vue';
defineProps<{
  label?: string;
  items?: { href: string; label: string; current?: boolean }[];
}>();
</script>

<template>
  <nav class="app-navbar" :aria-label="label">
    <slot name="brand" />
    <ul v-if="items" class="app-nav-links">
      <li v-for="item in items" :key="item.href">
        <AppLink
          class="app-link"
          :href="item.href"
          :aria-current="item.current ? 'page' : undefined"
        >
          {{ item.label }}
        </AppLink>
      </li>
    </ul>
    <slot />
  </nav>
</template>
