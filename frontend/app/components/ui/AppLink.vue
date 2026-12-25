<script setup lang="ts">
import { getCurrentInstance } from 'vue';
defineProps<{ href?: string; to?: string; variant?: 'plain' }>();
// The host registers NuxtLink; the standalone plugin SDK has no Nuxt router.
const link = getCurrentInstance()?.appContext.components.PinPilotLink ?? 'a';
</script>

<template>
  <component
    :is="link"
    v-bind="link === 'a' ? { href: to ?? href } : { to: to ?? href }"
    :class="variant !== 'plain' && 'app-link'"
  >
    <slot />
  </component>
</template>
