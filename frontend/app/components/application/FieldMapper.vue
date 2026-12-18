<script setup lang="ts">
import type { FieldMapping } from '~/composables/usePinpilot'

const { t } = useI18n()

/**
 * The mapping table: each row is one port the source will publish.
 *
 * This is the piece that fixes "one value per source". A row is name + path +
 * type + optional reduce/map, and the live sample column shows what it resolves
 * to right now so a wrong path is obvious before saving.
 */
const props = withDefaults(defineProps<{
  modelValue: FieldMapping[]
  /** Live resolved ports keyed by field name, from the last preview. */
  samples?: Record<string, any>
  errors?: Record<string, string>
}>(), { samples: () => ({}), errors: () => ({}) })

const emit = defineEmits<{ 'update:modelValue': [value: FieldMapping[]] }>()

const typeOptions = computed(() => [
  { value: 'json', label: t('anyValue') },
  { value: 'text', label: t('text') },
  { value: 'number', label: t('number') },
  { value: 'integer', label: t('wholeNumber') },
  { value: 'boolean', label: t('trueFalse') },
  { value: 'array', label: t('arraySeries') },
  { value: 'object', label: t('object') },
])
const reduceOptions = computed(() => [
  { value: '', label: t('keepTheArray') },
  { value: 'sum', label: t('sum') },
  { value: 'average', label: t('average') },
  { value: 'min', label: t('smallest') },
  { value: 'max', label: t('largest') },
  { value: 'count', label: t('countItems') },
  { value: 'first', label: t('firstItem') },
  { value: 'last', label: t('lastItem') },
  { value: 'join', label: t('joinAsText') },
])

function update(index: number, patch: Partial<FieldMapping>) {
  const next = props.modelValue.map((field, position) => position === index ? { ...field, ...patch } : field)
  emit('update:modelValue', next)
}

function remove(index: number) {
  emit('update:modelValue', props.modelValue.filter((_, position) => position !== index))
}

function add() {
  emit('update:modelValue', [...props.modelValue, {
    name: `field_${props.modelValue.length + 1}`,
    path: '', type: 'json', reduce: '', map: '', label: '', unit: '',
  }])
}

/** Turn "data.readings[*].temp" into a sensible port name. */
function suggestName(path: string): string {
  if (!path) return ''
  const cleaned = path
    .replace(/\[\*\]/g, '')
    .replace(/\[\d+\]/g, '')
    .replace(/^[$.]+/, '')
    .split(/[.[\]]+/)
    .filter(Boolean)
    .pop() || 'value'
  return cleaned.replace(/[^A-Za-z0-9_]/g, '_').replace(/^(\d)/, 'f_$1').toLowerCase()
}

function sampleText(name: string): string {
  if (!(name in props.samples)) return '—'
  const value = props.samples[name]
  if (value === null) return 'null'
  if (Array.isArray(value)) {
    if (value.some(item => item && typeof item === 'object')) return t('itemCount', value.length)
    return `[${value.slice(0, 6).map(item => JSON.stringify(item)).join(', ')}${value.length > 6 ? ', …' : ''}]`
  }
  if (typeof value === 'object') return t('fieldCount', Object.keys(value).length)
  return String(value)
}

const duplicateNames = computed(() => {
  const seen = new Set<string>()
  const dupes = new Set<string>()
  for (const field of props.modelValue) {
    if (seen.has(field.name)) dupes.add(field.name)
    seen.add(field.name)
  }
  return [...dupes]
})
</script>

<template>
  <div class="@container min-w-0 space-y-3">
    <div v-if="modelValue.length" class="space-y-2">
      <div
        v-for="(field, index) in modelValue" :key="index"
        class="min-w-0 rounded-xl border p-3"
        :class="errors[field.name] || duplicateNames.includes(field.name) ? 'border-rose-400/30 bg-rose-400/[.04]' : 'border-white/[.07] bg-white/[.02]'"
      >
        <div class="grid items-start gap-3 @min-[19rem]:grid-cols-2">
          <AppText variant="plain" as="label" class="field-label min-w-0">
            {{ $t('portName') }}
            <AppInput variant="plain"
              :value="field.name"
              class="field-control font-mono text-xs"
              placeholder="temperature"
              @input="update(index, { name: ($event.target as HTMLInputElement).value })"
             />
          </AppText>
          <div class="min-w-0">
            <AppText variant="plain" as="label" class="field-label">
              {{ $t('responsePath') }}
              <AppInput variant="plain"
                :value="field.path"
                class="field-control font-mono text-xs"
                placeholder="data.readings[*].temp"
                @input="update(index, { path: ($event.target as HTMLInputElement).value })"
               />
            </AppText>
              <AppButton variant="plain" type="button"
                v-if="!field.name || field.name.startsWith('field_')"
                class="mt-1 text-[10px] text-emerald-300 hover:text-emerald-200"
                @click="update(index, { name: suggestName(field.path) })"
              >{{ $t('useSuggestedName', [suggestName(field.path) || 'value']) }}</AppButton>
          </div>
          <div class="min-w-0">
            <span class="field-label">{{ $t('type') }}</span>
            <AppSelect
              :label="$t('type')"
              :model-value="field.type"
              :options="typeOptions"
              @change="update(index, { type: $event })"
            />
          </div>
          <div class="min-w-0">
            <span class="field-label">{{ $t('arrayHandling') }}</span>
            <AppSelect
              :label="$t('arrayHandling')"
              :model-value="field.reduce"
              :options="reduceOptions"
              @change="update(index, { reduce: $event })"
            />
          </div>
        </div>

        <div class="mt-3 min-w-0 space-y-2">
          <AppText variant="plain" v-if="duplicateNames.includes(field.name)" class="text-[11px] text-rose-300">{{ $t('duplicateFieldName', [field.name]) }}</AppText>
          <AppText variant="plain" v-else-if="errors[field.name]" class="text-[11px] text-rose-300">{{ errors[field.name] }}</AppText>
          <details v-else-if="samples[field.name] && typeof samples[field.name] === 'object'" class="min-w-0 rounded-lg bg-emerald-300/[.08] p-2">
            <summary class="cursor-pointer wrap-anywhere font-mono text-[11px] text-emerald-200">{{ sampleText(field.name) }}</summary>
            <ResultValue class="mt-2 wrap-anywhere" :value="samples[field.name]" />
          </details>
          <AppText variant="plain" v-else-if="Object.hasOwn(samples, field.name)" class="scrollable-preview max-h-36 overflow-auto whitespace-pre-wrap wrap-anywhere rounded-lg bg-emerald-300/[.08] p-2 font-mono text-[11px] text-emerald-200">{{ sampleText(field.name) }}</AppText>
          <AppText variant="plain" v-if="field.path.includes('[*]') && !field.reduce && field.type !== 'array'" class="text-[11px] text-amber-200/80">
            {{ $t('thisPathFansOutToAnArray') }}
          </AppText>
        </div>
        <div class="mt-2 flex justify-end">
          <AppButton variant="plain" type="button" class="rounded-lg px-2 py-1 text-xs text-slate-400 hover:text-rose-300" :aria-label="$t('removeFieldValue', [field.name || index + 1])" @click="remove(index)">{{ $t('removeField') }}</AppButton>
        </div>
      </div>
    </div>

    <AppButton variant="plain" type="submit" class="w-full rounded-xl border border-dashed border-white/15 px-4 py-3 text-xs font-semibold text-slate-300 hover:border-emerald-300/40 hover:text-emerald-200" @click="add">
      {{ $t('addAField') }}
    </AppButton>
    <AppText variant="plain" v-if="!modelValue.length" class="text-xs leading-relaxed text-slate-500">
      {{ $t('noFieldsMappedYetClickAValue') }}
    </AppText>
  </div>
</template>
