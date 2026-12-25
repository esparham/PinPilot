<script setup lang="ts">
import AppLink from './AppLink.vue';
import AppText from './AppText.vue';
defineProps<{
  items?: {
    id: string | number;
    title: string;
    description?: string;
    href?: string;
  }[];
  ordered?: boolean;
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
  <component :is="ordered ? 'ol' : 'ul'" v-else class="app-list">
    <template v-if="items">
      <li v-for="item in items" :key="item.id">
        <slot name="item" :item="item">
          <AppLink v-if="item.href" class="app-link" :href="item.href">
            {{ item.title }}
          </AppLink>
          <strong v-else>{{ item.title }}</strong>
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
  </component>
</template>
