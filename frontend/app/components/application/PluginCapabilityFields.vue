<script setup lang="ts">
import { localizePluginMetadata } from '~/utils/pinpilot/pluginText';

import type {
  CapabilityField,
  CapabilityValue,
} from '~/types/pluginCapability';

const props = defineProps<{ fields: CapabilityField[]; technical?: boolean }>();
const { t, locale } = useI18n();
const fields = computed(() =>
  localizePluginMetadata(props.fields, locale.value),
);
const visibleFields = computed(() =>
  fields.value.filter((field) => !field.hidden),
);
const typeLabels: Record<string, string> = {
  boolean: 'pluginTypeBoolean',
  integer: 'pluginTypeInteger',
  number: 'number',
  text: 'text',
  string: 'text',
  secret: 'pluginTypeSecret',
  array: 'pluginTypeList',
  object: 'pluginTypeObject',
  json: 'pluginTypeJson',
};

function describeType(field: CapabilityValue): string {
  const name = field.type;
  const label = name ? (typeLabels[name] ? t(typeLabels[name]) : name) : '';
  return field.items ? t('pluginListOf', [describeType(field.items)]) : label;
}

function formatValue(value: unknown, field?: CapabilityValue) {
  const choice = field?.options?.find((option) => option.value === value);
  if (choice) return choice.label;
  if (value === true) return t('on');
  if (value === false) return t('off');
  if (value === '') return t('pluginEmptyValue');
  if (value === null) return t('none');
  return typeof value === 'string' ? value : JSON.stringify(value, null, 2);
}

const rows = computed(() =>
  visibleFields.value.map((field) => {
    const condition = field.show_if;
    const controller =
      condition && fields.value.find((item) => item.name === condition.field);
    return {
      field,
      defaultValue:
        field.type === 'secret' ? undefined : formatValue(field.default, field),
      condition: condition
        ? t('pluginShownWhen', [
            controller?.label || condition.field,
            formatValue(condition.equals, controller || undefined) ?? '',
          ])
        : '',
      children: field.fields || field.items?.fields || [],
    };
  }),
);
</script>

<template>
  <ul
    v-if="rows.length"
    class="divide-y divide-white/[.08] rounded-lg border border-white/10"
  >
    <PluginCapabilityField
      v-for="{ field, defaultValue, condition, children } in rows"
      :key="field.name"
      :field="field"
      :default-value="defaultValue"
      :condition="condition"
      :children="children"
      :technical="technical"
      :type-label="describeType(field)"
    />
  </ul>
</template>
