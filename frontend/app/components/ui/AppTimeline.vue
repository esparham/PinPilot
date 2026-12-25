<script setup lang="ts">
import AppText from './AppText.vue';
defineProps<{
  items?: {
    id: string | number;
    title: string;
    time?: string;
    dateTime?: string;
    description?: string;
  }[];
  emptyText?: string;
}>();
</script>

<template>
  <div
    v-if="items?.length === 0 && (emptyText || $slots.empty)"
    class="app-empty-state"
  >
    <slot name="empty">{{ emptyText }}</slot>
  </div>
  <ol v-else class="app-timeline">
    <template v-if="items">
      <li v-for="item in items" :key="item.id">
        <slot name="item" :item="item">
          <time v-if="item.time" :datetime="item.dateTime">
            {{ item.time }}
          </time>
          <strong>{{ item.title }}</strong>
          <AppText
            variant="plain"
            v-if="item.description"
            class="app-item-description"
          >
            {{ item.description }}
          </AppText>
        </slot>
      </li>
    </template>
    <slot v-else />
  </ol>
</template>
