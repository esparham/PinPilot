<script setup lang="ts">
defineProps<{ label?: string; items?: { href: string; label: string; current?: boolean }[] }>()
</script>

<template>
  <nav class="app-navbar" :aria-label="label">
    <slot name="brand" />
    <ul v-if="items" class="app-nav-links">
      <li v-for="item in items" :key="item.href">
        <a class="app-link" :href="item.href" :aria-current="item.current ? 'page' : undefined">{{ item.label }}</a>
      </li>
    </ul>
    <slot />
  </nav>
</template>
