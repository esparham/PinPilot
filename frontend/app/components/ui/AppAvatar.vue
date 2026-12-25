<script setup lang="ts">
import { ref } from 'vue';

defineProps<{ src?: string; label?: string; initials?: string }>();
const failedSource = ref<string>();
</script>

<template>
  <span
    class="app-avatar"
    :role="label ? 'img' : undefined"
    :aria-label="label"
  >
    <slot>
      <img
        v-if="src && failedSource !== src"
        :src="src"
        alt=""
        @error="failedSource = src"
      />
      <span v-else aria-hidden="true">{{ initials }}</span>
    </slot>
  </span>
</template>
