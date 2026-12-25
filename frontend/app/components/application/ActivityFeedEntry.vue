<script setup lang="ts">
defineOptions({ name: 'ActivityFeedEntry' });
defineProps<{
  levelClass: string;
  glyph: string;
  message: string;
  time: string;
  test: boolean;
}>();
</script>

<template>
  <div
    class="flex items-start gap-2.5 rounded-lg border border-white/[.05] bg-white/[.02] px-3 py-2"
  >
    <AppBadge
      variant="plain"
      class="mt-1.5 size-1.5 shrink-0 rounded-full"
      :class="levelClass"
    />
    <div class="min-w-0 flex-1">
      <AppText variant="plain" class="text-xs leading-5 text-slate-200">
        <span class="mr-1.5 text-slate-500">{{ glyph }}</span>
        {{ message }}
      </AppText>
      <AppText
        variant="plain"
        class="mt-0.5 flex flex-wrap items-center gap-2 text-[10px] text-slate-600"
      >
        <span>{{ time }}</span>
        <AppBadge
          variant="plain"
          v-if="test"
          class="rounded bg-amber-300/10 px-1.5 text-amber-200"
        >
          {{ $t('test2') }}
        </AppBadge>
      </AppText>
    </div>
  </div>
</template>
