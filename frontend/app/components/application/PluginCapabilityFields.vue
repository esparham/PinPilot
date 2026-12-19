<script setup lang="ts">
import { localizePluginMetadata } from '~/utils/pinpilot/pluginText'

interface CapabilityValue {
  type?: string
  label?: string
  unit?: string
  required?: boolean
  help?: string
  default?: unknown
  min?: number
  max?: number
  step?: number
  options?: { value: unknown; label: string }[]
  show_if?: { field: string; equals: unknown }
  fields?: CapabilityField[]
  items?: CapabilityValue
  workflow_only?: boolean
}

interface CapabilityField extends CapabilityValue {
  name: string
  hidden?: boolean
}

const props = defineProps<{ fields: CapabilityField[]; technical?: boolean }>()
const { t, locale } = useI18n()
const fields = computed(() => localizePluginMetadata(props.fields, locale.value))
const visibleFields = computed(() => fields.value.filter(field => !field.hidden))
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
}

function describeType(field: CapabilityValue): string {
  const name = field.type
  const label = name ? (typeLabels[name] ? t(typeLabels[name]) : name) : ''
  return field.items ? t('pluginListOf', [describeType(field.items)]) : label
}

function formatValue(value: unknown, field?: CapabilityValue) {
  const choice = field?.options?.find(option => option.value === value)
  if (choice) return choice.label
  if (value === true) return t('on')
  if (value === false) return t('off')
  if (value === '') return t('pluginEmptyValue')
  if (value === null) return t('none')
  return typeof value === 'string' ? value : JSON.stringify(value, null, 2)
}

const rows = computed(() => visibleFields.value.map(field => {
  const condition = field.show_if
  const controller = condition && fields.value.find(item => item.name === condition.field)
  return {
    field,
    defaultValue: field.type === 'secret' ? undefined : formatValue(field.default, field),
    condition: condition ? t('pluginShownWhen', [controller?.label || condition.field, formatValue(condition.equals, controller || undefined) ?? '']) : '',
    children: field.fields || field.items?.fields || [],
  }
}))
</script>

<template>
  <ul v-if="rows.length" class="divide-y divide-white/[.08] rounded-lg border border-white/10">
    <li v-for="{ field, defaultValue, condition, children } in rows" :key="field.name"
      class="min-w-0 space-y-1 px-3 py-2.5 [overflow-wrap:anywhere]">
      <div class="flex flex-wrap items-baseline gap-x-2 gap-y-1">
        <span class="text-sm font-medium text-slate-100">{{ field.label || field.name }}</span>
        <span v-if="field.required" class="text-xs text-amber-200">{{ $t('required') }}</span>
        <span v-if="describeType(field) || field.unit" class="ml-auto text-xs text-slate-400">
          {{ [describeType(field), field.unit].filter(Boolean).join(' · ') }}
        </span>
      </div>
      <code v-if="technical && field.label && field.label !== field.name" class="block text-xs text-slate-400">{{ field.name }}</code>
      <AppText variant="plain" v-if="field.help" class="text-xs leading-relaxed text-slate-400">{{ field.help }}</AppText>
      <AppText variant="plain" v-if="condition" class="text-xs text-slate-400">{{ condition }}</AppText>
      <AppText variant="plain" v-if="field.workflow_only" class="text-xs text-slate-400">{{ $t('pluginWorkflowOnlyField') }}</AppText>
      <AppText variant="plain" v-if="field.options?.length" class="text-xs text-slate-400">
        {{ $t('pluginChoices', [field.options.map(choice => choice.label).join(', ')]) }}
      </AppText>
      <AppText variant="plain" v-if="field.min !== undefined || field.max !== undefined || field.step !== undefined"
        class="flex flex-wrap gap-x-3 text-xs text-slate-400">
        <span v-if="field.min !== undefined">{{ $t('pluginMinimum', [field.min]) }}</span>
        <span v-if="field.max !== undefined">{{ $t('pluginMaximum', [field.max]) }}</span>
        <span v-if="field.step !== undefined">{{ $t('pluginIncrement', [field.step]) }}</span>
      </AppText>
      <template v-if="defaultValue !== undefined">
        <details v-if="defaultValue.length > 80 || defaultValue.includes('\n')" class="text-xs text-slate-400">
          <summary class="cursor-pointer hover:text-slate-200">{{ $t('pluginShowDefault') }}</summary>
          <pre class="mt-1 max-h-40 overflow-auto rounded-md bg-well p-2 whitespace-pre-wrap text-slate-200">{{ defaultValue }}</pre>
        </details>
        <AppText variant="plain" v-else class="flex flex-wrap gap-x-2 text-xs">
          <span class="text-slate-400">{{ $t('default') }}</span>
          <span class="font-medium text-slate-200">{{ defaultValue }}</span>
        </AppText>
      </template>
      <details v-if="children.some(child => !child.hidden)" class="pt-1 text-xs text-slate-400">
        <summary class="mb-1.5 cursor-pointer hover:text-slate-200">{{ $t('pluginNestedFields') }}</summary>
        <PluginCapabilityFields :fields="children" :technical="technical" />
      </details>
    </li>
  </ul>
</template>
