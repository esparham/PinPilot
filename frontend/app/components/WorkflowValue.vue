<script setup lang="ts">
import { bindingKey, bindingValue, readDraggedOutput, type Binding, type FieldChoice } from '~/utils/workflow'

const { t } = useI18n()

const props = defineProps<{ field: any; choices: FieldChoice[]; picked?: Binding | null; depth?: number; path?: string; error?: string; embedded?: boolean; native?: boolean; clearable?: boolean; resolveSample?: (binding: Binding) => unknown }>()
const model = defineModel<any>()
type ValueMode = 'fixed' | 'reference' | 'object'
function containsBinding(value: unknown): boolean {
  return bindingValue(value) || (!!value && typeof value === 'object' && Object.values(value).some(containsBinding))
}
const isObject = model.value && !Array.isArray(model.value) && typeof model.value === 'object'
const mode = ref<ValueMode>(
  bindingValue(model.value) ? 'reference' : isObject && (!props.native || containsBinding(model.value)) ? 'object' : 'fixed',
)
const entries = computed<[string, any][]>(() => mode.value === 'object' && model.value && !bindingValue(model.value)
  ? Object.entries(model.value) : [])
const draftName = ref('')
const message = ref('')
const depth = computed(() => props.depth || 0)
const type = computed(() => props.field.type || 'json')
const canBuild = computed(() => depth.value < 8 && ['json', 'object'].includes(type.value))
const binding = computed(() => bindingValue(model.value) ? bindingKey(model.value) : '')
const sample = computed(() => bindingValue(model.value) ? props.resolveSample?.(model.value) : undefined)
const fieldPath = computed(() => props.path || props.field.label || props.field.name)
const modes = computed(() => [
  { value: 'fixed', label: t('fixedValue') },
  { value: 'reference', label: t('fromAStep'), disabled: !props.choices.length },
  ...(canBuild.value ? [{ value: 'object', label: t('buildObject') }] : []),
])

watch(() => model.value, value => {
  if (bindingValue(value)) mode.value = 'reference'
  else if (mode.value === 'reference' && value !== undefined) mode.value = 'fixed'
})

function switchMode(next: ValueMode) {
  if (next === mode.value) return
  mode.value = next
  message.value = ''
  model.value = next === 'object' ? {} : undefined
}

function select(key: string) {
  model.value = props.choices.find(option => option.value === key)?.binding
}

function applyBinding(value: Binding) {
  if (!props.choices.some(option => option.value === bindingKey(value))) {
    message.value = t('chooseAFieldFromAnEarlierStep')
    return
  }
  message.value = ''
  mode.value = 'reference'
  model.value = value
}

function drop(event: DragEvent) {
  try {
    const binding = readDraggedOutput(event)
    if (binding) applyBinding(binding)
  } catch {
    message.value = t('couldNotReadThisOutputBinding')
  }
}

function add() {
  const key = draftName.value.trim()
  if (!key || entries.value.some(([name]) => name === key)) {
    message.value = t('enterAUniqueFieldName')
    return
  }
  model.value = { ...model.value, [key]: '' }
  draftName.value = ''
  message.value = ''
}
</script>

<template>
  <div class="space-y-2" :class="(embedded || native) ? '' : ['rounded-lg border p-3', error ? 'border-rose-500/60' : 'border-slate-700/60']" @dragover.prevent @drop.stop.prevent="drop">
    <div v-if="!native || choices.length || mode !== 'fixed'" class="flex flex-wrap items-center justify-between gap-2">
      <span v-if="!native || mode !== 'fixed'" class="text-xs font-medium text-slate-200">{{ embedded ? $t('valueSource') : field.label || field.name }}</span>
      <AppSelect class="value-source-select" :label="$t('valueSourceForValue', [fieldPath])" :model-value="mode" :options="modes"
        @update:model-value="switchMode($event as ValueMode)" />
    </div>
    <template v-if="mode === 'reference'">
      <AppSelect :label="$t('outputFieldForValue', [fieldPath])" :model-value="binding" :options="choices" :disabled="!choices.length"
        :placeholder="choices.length ? $t('chooseAnOutputField') : $t('noEarlierOutputs')" @update:model-value="select" />
      <ResultValue v-if="sample !== undefined && type !== 'secret'" :value="sample" />
      <p v-if="binding && !choices.some(item => item.value === binding)" class="text-xs text-amber-200">{{ $t('thisBindingIsUnavailableInTheCurrent') }}</p>
    </template>
    <template v-else-if="mode === 'object'">
      <div v-for="[key, value] in entries" :key="key" class="flex items-start gap-2">
        <WorkflowValue class="min-w-0 flex-1" :field="{ name: key, label: key, type: 'json', raw_text: true }" :model-value="value"
          :choices="choices" :picked="picked" :resolve-sample="resolveSample" :depth="depth + 1" :path="`${fieldPath}.${key}`"
          @update:model-value="model = { ...model, [key]: $event }" />
        <button type="button" class="device-action" :aria-label="$t('removeValue2', [key])"
          @click="model = Object.fromEntries(entries.filter(([name]) => name !== key))">×</button>
      </div>
      <div class="flex gap-2">
        <input v-model="draftName" class="field-control" :aria-label="$t('newFieldForValue', [fieldPath])" :placeholder="$t('fieldName')" @keydown.enter.prevent="add">
        <button type="button" class="device-action whitespace-nowrap" @click="add">{{ $t('addField') }}</button>
      </div>
    </template>
    <template v-else>
      <slot name="fixed">
        <PluginFields v-if="type !== 'secret'" :schema="[{ ...field, label: native ? field.label : $t('value'), help: undefined }]"
          :model-value="model === undefined ? {} : { [field.name]: model }" @update:model-value="model = $event[field.name]" />
        <p v-else class="text-xs text-slate-400">{{ $t('useTheDeviceConfigurationOrBindAn') }}</p>
      </slot>
    </template>
    <button v-if="picked && choices.some(option => option.value === bindingKey(picked))" type="button" class="device-action text-xs" @click="applyBinding(picked)">{{ $t('useSelectedOutput') }}</button>
    <button v-if="clearable && model !== undefined" type="button" class="device-action text-xs"
      @click="model = undefined; mode = 'fixed'; message = ''">{{ $t('resetInput') }}</button>
    <p v-if="message || error" class="text-xs text-rose-300">{{ message || error }}</p>
    <p v-else-if="field.help" class="text-[11px] text-slate-400">{{ field.help }}</p>
  </div>
</template>

<style scoped>
.value-source-select { width: auto; min-width: 8.5rem; margin-top: 0; }
.value-source-select :deep(.app-select-trigger) { min-height: 2rem; padding: .25rem .5rem; font-size: .75rem; }
</style>
