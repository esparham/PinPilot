<script setup lang="ts">
import AppText from './AppText.vue';
defineProps<{ title?: string; description?: string }>();
</script>

<template>
  <div class="app-empty-state app-stack">
    <slot name="icon" />
    <slot>
      <strong v-if="title">{{ title }}</strong>
      <AppText variant="plain" v-if="description" class="app-item-description">
        {{ description }}
      </AppText>
    </slot>
    <slot name="actions" />
  </div>
</template>
