<script setup lang="ts">
import type { FieldMapping } from '~/composables/usePinpilot';

const { t } = useI18n();

/**
 * The mapping table: each row is one port the source will publish.
 *
 * This is the piece that fixes "one value per source". A row is name + path +
 * type + optional reduce/map, and the live sample column shows what it resolves
 * to right now so a wrong path is obvious before saving.
 */
const props = withDefaults(
  defineProps<{
    modelValue: FieldMapping[];
    /** Live resolved ports keyed by field name, from the last preview. */
    samples?: Record<string, any>;
    errors?: Record<string, string>;
  }>(),
  { samples: () => ({}), errors: () => ({}) },
);

const emit = defineEmits<{ 'update:modelValue': [value: FieldMapping[]] }>();

const typeOptions = computed(() => [
  { value: 'json', label: t('anyValue') },
  { value: 'text', label: t('text') },
  { value: 'number', label: t('number') },
  { value: 'integer', label: t('wholeNumber') },
  { value: 'boolean', label: t('trueFalse') },
  { value: 'array', label: t('arraySeries') },
  { value: 'object', label: t('object') },
]);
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
]);

// A mapping name is editable and may temporarily be duplicated.
const rowKeys = new WeakMap<FieldMapping, symbol>();
function rowKey(field: FieldMapping) {
  const raw = toRaw(field);
  let key = rowKeys.get(raw);
  if (!key) {
    key = Symbol();
    rowKeys.set(raw, key);
  }
  return key;
}

function update(index: number, patch: Partial<FieldMapping>) {
  const next = props.modelValue.map((field, position) => {
    if (position !== index) return field;
    const updated = { ...field, ...patch };
    rowKeys.set(updated, rowKey(field));
    return updated;
  });
  emit('update:modelValue', next);
}

function remove(index: number) {
  emit(
    'update:modelValue',
    props.modelValue.filter((_, position) => position !== index),
  );
}

function add() {
  emit('update:modelValue', [
    ...props.modelValue,
    {
      name: `field_${props.modelValue.length + 1}`,
      path: '',
      type: 'json',
      reduce: '',
      map: '',
      label: '',
      unit: '',
    },
  ]);
}

/** Turn "data.readings[*].temp" into a sensible port name. */
function suggestName(path: string): string {
  if (!path) return '';
  const cleaned =
    path
      .replace(/\[\*\]/g, '')
      .replace(/\[\d+\]/g, '')
      .replace(/^[$.]+/, '')
      .split(/[.[\]]+/)
      .filter(Boolean)
      .pop() || 'value';
  return cleaned
    .replace(/[^A-Za-z0-9_]/g, '_')
    .replace(/^(\d)/, 'f_$1')
    .toLowerCase();
}

function sampleText(name: string): string {
  if (!(name in props.samples)) return '—';
  const value = props.samples[name];
  if (value === null) return 'null';
  if (Array.isArray(value)) {
    if (value.some((item) => item && typeof item === 'object'))
      return t('itemCount', value.length);
    return `[${value
      .slice(0, 6)
      .map((item) => JSON.stringify(item))
      .join(', ')}${value.length > 6 ? ', …' : ''}]`;
  }
  if (typeof value === 'object')
    return t('fieldCount', Object.keys(value).length);
  return String(value);
}

const duplicateNames = computed(() => {
  const seen = new Set<string>();
  const dupes = new Set<string>();
  for (const field of props.modelValue) {
    if (seen.has(field.name)) dupes.add(field.name);
    seen.add(field.name);
  }
  return [...dupes];
});
</script>

<template>
  <div class="@container min-w-0 space-y-3">
    <div v-if="modelValue.length" class="space-y-2">
      <FieldMappingRow
        v-for="(field, index) in modelValue"
        :key="rowKey(field)"
        :field="field"
        :index="index"
        :error="errors[field.name]"
        :duplicate="duplicateNames.includes(field.name)"
        :sample="samples[field.name]"
        :has-sample="Object.hasOwn(samples, field.name)"
        :sample-text="sampleText(field.name)"
        :suggested-name="suggestName(field.path)"
        :type-options="typeOptions"
        :reduce-options="reduceOptions"
        @update="update(index, $event)"
        @remove="remove(index)"
      />
    </div>

    <AppButton
      variant="plain"
      type="submit"
      class="w-full rounded-xl border border-dashed border-white/15 px-4 py-3 text-xs font-semibold text-slate-300 hover:border-emerald-300/40 hover:text-emerald-200"
      @click="add"
    >
      {{ $t('addAField') }}
    </AppButton>
    <AppText
      variant="plain"
      v-if="!modelValue.length"
      class="text-xs leading-relaxed text-slate-500"
    >
      {{ $t('noFieldsMappedYetClickAValue') }}
    </AppText>
  </div>
</template>
