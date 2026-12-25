<script setup lang="ts">
defineOptions({ name: 'HelpSearchResult' });
defineProps<{
  href: string;
  heading?: string;
  title: string;
  snippet?: string;
}>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <li class="py-4">
    <NuxtLink
      :to="href"
      class="help-link font-semibold"
      @click="emit('select')"
    >
      {{ heading || title }}
    </NuxtLink>
    <AppText variant="plain" v-if="heading" class="help-muted mt-0.5 text-xs">
      {{ title }}
    </AppText>
    <AppText
      variant="plain"
      v-if="snippet"
      class="help-muted mt-1 text-sm leading-relaxed"
    >
      {{ snippet }}
    </AppText>
  </li>
</template>
