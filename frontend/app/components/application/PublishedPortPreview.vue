<script setup lang="ts">
defineOptions({ name: 'PublishedPortPreview' });
defineProps<{ name: string; preview: string; fromJavascript: boolean }>();
</script>

<template>
  <div class="rounded-lg border border-white/[.07] bg-inset/25 px-3 py-2">
    <AppText
      variant="plain"
      class="wrap-anywhere font-mono text-[11px] font-semibold text-emerald-100"
    >
      {{ name }}
    </AppText>
    <AppText
      variant="plain"
      class="mt-0.5 break-all font-mono text-[10px] text-slate-400"
    >
      {{ preview }}
    </AppText>
    <AppText
      variant="plain"
      v-if="fromJavascript"
      class="mt-1 text-[9px] uppercase tracking-wider text-violet-300/70"
    >
      {{ $t('fromJavascript') }}
    </AppText>
  </div>
</template>
