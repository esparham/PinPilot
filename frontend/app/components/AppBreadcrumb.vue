<script setup lang="ts">
defineProps<{ label?: string; items?: { label: string; href?: string }[] }>()
</script>

<template>
  <nav class="app-breadcrumb" :aria-label="label">
    <ol v-if="items?.length">
      <li v-for="(item, index) in items" :key="index">
        <a v-if="item.href && index < items.length - 1" class="app-link" :href="item.href">{{ item.label }}</a>
        <span v-else :aria-current="index === items.length - 1 ? 'page' : undefined">{{ item.label }}</span>
      </li>
    </ol>
    <slot v-else />
  </nav>
</template>
