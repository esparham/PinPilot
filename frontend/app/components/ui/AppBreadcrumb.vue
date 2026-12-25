<script setup lang="ts">
import AppLink from './AppLink.vue';
defineProps<{ label?: string; items?: { label: string; href?: string }[] }>();
</script>

<template>
  <nav class="app-breadcrumb" :aria-label="label">
    <ol v-if="items?.length">
      <li v-for="(item, index) in items" :key="index">
        <AppLink
          v-if="item.href && index < items.length - 1"
          class="app-link"
          :href="item.href"
        >
          {{ item.label }}
        </AppLink>
        <span
          v-else
          :aria-current="index === items.length - 1 ? 'page' : undefined"
        >
          {{ item.label }}
        </span>
      </li>
    </ol>
    <slot v-else />
  </nav>
</template>
