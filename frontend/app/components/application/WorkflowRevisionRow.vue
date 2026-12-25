<script setup lang="ts">
defineOptions({ name: 'WorkflowRevisionRow' });
defineProps<{
  revision: number;
  publishedAt: number;
  current: boolean;
  locale: string;
  busy: boolean;
}>();
const emit = defineEmits<{ restore: [] }>();
</script>

<template>
  <li class="flex flex-wrap items-center justify-between gap-2 text-sm">
    <span>
      {{ $t('revision') }} {{ revision }}
      <template v-if="publishedAt">
        · {{ new Date(publishedAt * 1000).toLocaleString(locale) }}
      </template>
    </span>
    <AppButton
      variant="plain"
      v-if="!current"
      type="button"
      class="workflow-secondary"
      :disabled="!!busy"
      @click="emit('restore')"
    >
      {{ $t('restoreRevision') }}
    </AppButton>
    <span v-else class="text-xs text-slate-400">{{ $t('published') }}</span>
  </li>
</template>
