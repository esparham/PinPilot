<script setup lang="ts">
import AppText from './AppText.vue';
withDefaults(
  defineProps<{
    title?: string;
    description?: string;
    as?: 'div' | 'section' | 'article';
    variant?: 'default' | 'plain';
  }>(),
  { as: 'div', variant: 'default' },
);
</script>

<template>
  <component :is="as" :class="variant !== 'plain' && ['app-card', 'app-stack']">
    <header v-if="title || description || $slots.header">
      <slot name="header">
        <strong v-if="title">{{ title }}</strong>
        <AppText
          variant="plain"
          v-if="description"
          class="app-item-description"
        >
          {{ description }}
        </AppText>
      </slot>
    </header>
    <slot />
    <footer v-if="$slots.footer"><slot name="footer" /></footer>
  </component>
</template>
