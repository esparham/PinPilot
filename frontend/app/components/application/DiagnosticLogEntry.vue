<script setup lang="ts">
defineOptions({ name: 'DiagnosticLogEntry' });
defineProps<{
  entry: {
    id: number;
    at: number;
    level: string;
    logger: string;
    message: string;
    traceback: string;
  };
  severityClass?: string;
  locale: string;
}>();
</script>

<template>
  <li class="space-y-2 px-4 py-3.5">
    <div
      class="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-400"
    >
      <AppBadge
        variant="plain"
        class="rounded-md px-2 py-0.5 font-mono font-semibold"
        :class="severityClass"
      >
        {{ entry.level }}
      </AppBadge>
      <time
        class="tabular-nums"
        :datetime="new Date(entry.at * 1000).toISOString()"
      >
        {{ new Date(entry.at * 1000).toLocaleString(locale) }}
      </time>
      <span class="wrap-anywhere font-mono">{{ entry.logger }}</span>
    </div>
    <AppText
      variant="plain"
      class="wrap-anywhere whitespace-pre-wrap text-sm leading-6 text-slate-100"
    >
      {{ entry.message }}
    </AppText>
    <AppAccordion
      v-if="entry.traceback"
      :label="$t('logTraceback')"
      class="rounded-md border border-slate-400/20"
    >
      <pre class="overflow-auto rounded-md bg-control p-3 text-xs">{{
        entry.traceback
      }}</pre>
    </AppAccordion>
  </li>
</template>
