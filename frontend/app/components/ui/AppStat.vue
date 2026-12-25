<script setup lang="ts">
import AppText from './AppText.vue';
defineProps<{ label?: string; value?: string | number; detail?: string }>();
</script>

<template>
  <div class="app-stat">
    <slot>
      <dl>
        <dt v-if="label">{{ label }}</dt>
        <dd v-if="value !== undefined">{{ value }}</dd>
      </dl>
      <AppText variant="plain" v-if="detail" class="app-item-description">
        {{ detail }}
      </AppText>
    </slot>
  </div>
</template>
