<script setup lang="ts">
defineOptions({ name: 'SourcePortPreview' });
defineProps<{
  name: string;
  value: unknown;
  type: string;
  preview: string;
  isAi: boolean;
}>();
</script>

<template>
  <div
    class="min-w-0 rounded-lg border border-white/[.07] bg-inset/25 px-3 py-2"
  >
    <div class="flex items-start justify-between gap-3">
      <AppText
        variant="plain"
        class="min-w-0 wrap-anywhere font-mono text-[11px] font-semibold text-emerald-100"
      >
        {{ name }}
      </AppText>
      <AppBadge
        variant="plain"
        class="shrink-0 rounded bg-white/[.06] px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-slate-400"
      >
        {{ type }}
      </AppBadge>
    </div>
    <ResultValue v-if="isAi" class="mt-2" :value="value" />
    <AppText
      variant="plain"
      v-else
      class="mt-0.5 break-all font-mono text-[10px] text-slate-400"
    >
      {{ preview }}
    </AppText>
  </div>
</template>
