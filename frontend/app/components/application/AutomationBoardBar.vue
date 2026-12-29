<script setup lang="ts">
defineProps<{ title: string }>();
</script>

<template>
  <div class="workflow-board-bar mt-4">
    <div class="min-w-0">
      <AppText
        variant="plain"
        as="h2"
        class="text-base font-semibold text-white"
      >
        {{ title }}
      </AppText>
      <slot name="description" />
    </div>
    <div class="flex flex-wrap gap-2">
      <slot />
    </div>
  </div>
</template>
