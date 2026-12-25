<script setup lang="ts">
import type { FieldMapping } from '~/types/pinpilot';

defineOptions({ name: 'FieldMappingRow' });
defineProps<{
  field: FieldMapping;
  index: number;
  error?: string;
  duplicate: boolean;
  sample: unknown;
  hasSample: boolean;
  sampleText: string;
  suggestedName: string;
  typeOptions: { value: string; label: string }[];
  reduceOptions: { value: string; label: string }[];
}>();
const emit = defineEmits<{
  update: [patch: Partial<FieldMapping>];
  remove: [];
}>();
</script>

<template>
  <div
    class="min-w-0 rounded-xl border p-3"
    :class="
      error || duplicate
        ? 'border-rose-400/30 bg-rose-400/[.04]'
        : 'border-white/[.07] bg-white/[.02]'
    "
  >
    <div class="grid items-start gap-3 @min-[19rem]:grid-cols-2">
      <AppText variant="plain" as="label" class="field-label min-w-0">
        {{ $t('portName') }}
        <AppInput
          variant="plain"
          :value="field.name"
          class="field-control font-mono text-xs"
          placeholder="temperature"
          @input="
            emit('update', { name: ($event.target as HTMLInputElement).value })
          "
        />
      </AppText>
      <div class="min-w-0">
        <AppText variant="plain" as="label" class="field-label">
          {{ $t('responsePath') }}
          <AppInput
            variant="plain"
            :value="field.path"
            class="field-control font-mono text-xs"
            placeholder="data.readings[*].temp"
            @input="
              emit('update', {
                path: ($event.target as HTMLInputElement).value,
              })
            "
          />
        </AppText>
        <AppButton
          variant="plain"
          type="button"
          v-if="!field.name || field.name.startsWith('field_')"
          class="mt-1 text-[10px] text-emerald-300 hover:text-emerald-200"
          @click="emit('update', { name: suggestedName })"
        >
          {{ $t('useSuggestedName', [suggestedName || 'value']) }}
        </AppButton>
      </div>
      <div class="min-w-0">
        <span class="field-label">{{ $t('type') }}</span>
        <AppSelect
          :label="$t('type')"
          :model-value="field.type"
          :options="typeOptions"
          @change="emit('update', { type: $event })"
        />
      </div>
      <div class="min-w-0">
        <span class="field-label">{{ $t('arrayHandling') }}</span>
        <AppSelect
          :label="$t('arrayHandling')"
          :model-value="field.reduce"
          :options="reduceOptions"
          @change="emit('update', { reduce: $event })"
        />
      </div>
    </div>

    <div class="mt-3 min-w-0 space-y-2">
      <AppText
        variant="plain"
        v-if="duplicate"
        class="text-[11px] text-rose-300"
      >
        {{ $t('duplicateFieldName', [field.name]) }}
      </AppText>
      <AppText
        variant="plain"
        v-else-if="error"
        class="text-[11px] text-rose-300"
      >
        {{ error }}
      </AppText>
      <details
        v-else-if="sample && typeof sample === 'object'"
        class="min-w-0 rounded-lg bg-emerald-300/[.08] p-2"
      >
        <summary
          class="cursor-pointer wrap-anywhere font-mono text-[11px] text-emerald-200"
        >
          {{ sampleText }}
        </summary>
        <ResultValue class="mt-2 wrap-anywhere" :value="sample" />
      </details>
      <AppText
        variant="plain"
        v-else-if="hasSample"
        class="scrollable-preview max-h-36 overflow-auto whitespace-pre-wrap wrap-anywhere rounded-lg bg-emerald-300/[.08] p-2 font-mono text-[11px] text-emerald-200"
      >
        {{ sampleText }}
      </AppText>
      <AppText
        variant="plain"
        v-if="
          field.path.includes('[*]') && !field.reduce && field.type !== 'array'
        "
        class="text-[11px] text-amber-200/80"
      >
        {{ $t('thisPathFansOutToAnArray') }}
      </AppText>
    </div>
    <div class="mt-2 flex justify-end">
      <AppButton
        variant="plain"
        type="button"
        class="rounded-lg px-2 py-1 text-xs text-slate-400 hover:text-rose-300"
        :aria-label="$t('removeFieldValue', [field.name || index + 1])"
        @click="emit('remove')"
      >
        {{ $t('removeField') }}
      </AppButton>
    </div>
  </div>
</template>
