<script setup lang="ts">
defineProps<{ label?: string; value?: string | number; detail?: string }>()
</script>

<template>
  <div class="app-stat">
    <slot>
      <dl>
        <dt v-if="label">{{ label }}</dt>
        <dd v-if="value !== undefined">{{ value }}</dd>
      </dl>
      <p v-if="detail" class="app-item-description">{{ detail }}</p>
    </slot>
  </div>
</template>
