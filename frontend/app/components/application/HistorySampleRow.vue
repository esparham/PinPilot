<script setup lang="ts">
defineOptions({ name: 'HistorySampleRow' });
defineProps<{
  sample: {
    id: number;
    at: number;
    expandable: boolean;
    preview: string;
    unit?: string | null;
    value: unknown;
  };
  latest: boolean;
  date: string;
  unit?: string | null;
  expanded: boolean;
}>();
const emit = defineEmits<{ toggle: [] }>();
</script>

<template>
  <li class="min-w-0 py-3">
    <div class="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
      <div class="min-w-0 flex-1 basis-40">
        <div
          class="history-muted flex flex-wrap items-baseline gap-x-2 text-xs tabular-nums"
        >
          <span v-if="latest" class="font-semibold">
            {{ $t('historyLatest') }}
          </span>
          <time :datetime="new Date(sample.at * 1000).toISOString()">
            {{ date }}
          </time>
        </div>
        <AppText
          class="mt-1 text-sm tabular-nums"
          :class="sample.expandable ? 'truncate font-mono' : 'wrap-anywhere'"
        >
          {{ sample.preview }} {{ sample.unit || unit }}
        </AppText>
      </div>
      <AppButton
        v-if="sample.expandable"
        type="button"
        class="history-control history-inspect"
        :aria-expanded="expanded"
        :aria-controls="`history-result-${sample.id}`"
        @click="emit('toggle')"
      >
        {{ $t(expanded ? 'historyHideValue' : 'historyShowValue') }}
      </AppButton>
    </div>
    <div
      v-if="sample.expandable"
      v-show="expanded"
      :id="`history-result-${sample.id}`"
      class="mt-2 min-w-0"
    >
      <ResultValue
        v-if="expanded"
        :value="sample.value"
        class="history-result-body max-w-full wrap-anywhere"
      />
    </div>
  </li>
</template>
