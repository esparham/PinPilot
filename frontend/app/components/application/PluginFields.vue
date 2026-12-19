<script setup lang="ts">
import { useId } from 'vue'
import { localizePluginMetadata } from '~/utils/pinpilot/pluginText'

const { t, locale } = useI18n()
const fieldId = useId()
const props = defineProps<{ schema: any[]; editorRows?: number; compactJsonLabel?: string; configuredSecrets?: string[] }>()
const model = defineModel<Record<string, any>>({ required: true })
const errors = ref<Record<string, string>>({})
const fields = computed(() => localizePluginMetadata(props.schema, locale.value))

function set(name: string, selected: any) {
  const next = { ...model.value }
  if (selected === undefined) delete next[name]
  else next[name] = selected
  for (const editor of props.schema.filter(field => field.editor_runtime === name && field.inactive_code_field)) {
    const enteringPython = selected === 'python'
    if (enteringPython === (editorLanguage(editor) === 'python')) continue
    const inactive = editor.inactive_code_field
    next[editor.name] = model.value[inactive] ?? (enteringPython ? editor.python_default : editor.default)
    next[inactive] = value(editor)
  }
  model.value = next
}

function value(field: any) { return Object.hasOwn(model.value, field.name) ? model.value[field.name] : field.default }
function editorLanguage(field: any) {
  return field.editor_runtime && model.value[field.editor_runtime] === 'python' ? 'python' : 'javascript'
}
function scriptRuntime(field: any): string {
  return model.value[field.editor_runtime] ?? 'quickjs'
}
function shown(field: any) {
  return !field.hidden && (!field.show_if || (model.value[field.show_if.field] ??
    props.schema.find(item => item.name === field.show_if.field)?.default) === field.show_if.equals)
}
function array(field: any): any[] { return value(field) || [] }
function changeItem(field: any, index: number, item: any) {
  const items = [...array(field)]
  items[index] = item
  set(field.name, items)
}
function changeJson(field: any, input: HTMLTextAreaElement) {
  try {
    set(field.name, input.value.trim() ? JSON.parse(input.value) : undefined)
    delete errors.value[field.name]
    input.setCustomValidity('')
  } catch {
    if (field.raw_text) {
      set(field.name, input.value)
      return
    }
    errors.value[field.name] = t('enterValidJson')
    input.setCustomValidity(errors.value[field.name]!)
  }
}
function changeInput(field: any, input: HTMLInputElement) {
  set(field.name, input.value === '' ? undefined : input.type === 'number' ? input.valueAsNumber : input.value)
}
</script>

<template>
  <div class="grid gap-3">
    <div v-for="field in fields.filter(shown)" :key="field.name" class="min-w-0">
      <slot v-if="$slots[field.name]" :name="field.name" :value="value(field)" :set-value="selected => set(field.name, selected)" />
      <fieldset v-else-if="field.type === 'object' && field.fields" class="rounded-lg border border-white/10 p-3">
        <legend class="px-1 text-xs">{{ field.label || field.name }}</legend>
        <PluginFields :schema="field.fields" :model-value="value(field) || {}" @update:model-value="set(field.name, $event)" />
      </fieldset>
      <fieldset v-else-if="field.type === 'array' && field.items" class="space-y-2 rounded-lg border border-white/10 p-3">
        <legend class="px-1 text-xs">{{ field.label || field.name }}</legend>
        <div v-for="(item, index) in array(field)" :key="index" class="flex items-start gap-2">
          <PluginFields class="flex-1" :schema="[{ ...field.items, name: 'item', label: field.items.label || 'Item' }]" :model-value="{ item }" @update:model-value="changeItem(field, index, $event.item)" />
          <AppButton variant="plain" type="button" class="device-action" @click="set(field.name, array(field).filter((_, n) => n !== index))">{{ $t('remove') }}</AppButton>
        </div>
        <AppButton variant="plain" type="button" class="device-action" @click="set(field.name, [...array(field), field.items.default ?? ({ object: {}, array: [], boolean: false, number: 0, integer: 0 } as Record<string, any>)[field.items.type] ?? ''])">{{ $t('addItem') }}</AppButton>
        <AppText variant="plain" v-if="field.help" class="text-xs text-slate-400">{{ field.help }}</AppText>
      </fieldset>
      <CredentialPicker v-else-if="field.saved_credential" :label="field.label"
        :model-value="value(field)" @update:model-value="set(field.name, $event)" />
      <div v-else-if="field.options?.length" class="field-label" :class="{ 'max-w-md': editorRows }">
        {{ field.label || field.name }}
        <AppSelect :label="field.label || field.name" :required="field.required"
          :model-value="String(field.options.findIndex((choice: any) => choice.value === value(field)))"
          :options="field.options.map((choice: any, index: number) => ({ value: String(index), label: choice.label, disabled: choice.disabled }))"
          @update:model-value="set(field.name, field.options[Number($event)]?.value)" />
        <AppText variant="plain" v-if="field.help" class="mt-1 text-slate-400">{{ field.help }}</AppText>
      </div>
      <ScriptFilesEditor v-else-if="field.helper_files_field" :key="scriptRuntime(field)"
        :runtime="scriptRuntime(field)" :language="editorLanguage(field)" :max-length="field.max_length" :rows="editorRows"
        :model-value="value(field) ?? ''" :files="model[field.helper_files_field]?.[scriptRuntime(field)] ?? []"
        @update:model-value="set(field.name, $event)"
        @update:files="set(field.helper_files_field, { ...model[field.helper_files_field], [scriptRuntime(field)]: $event })" />
      <JsCodeEditor v-else-if="field.type === 'text' && field.editor === 'javascript'"
        :key="editorLanguage(field)"
        :label="editorLanguage(field) === 'python' ? 'Python' : field.label || field.name" :language="editorLanguage(field)"
        :model-value="value(field) ?? ''" :max-length="field.max_length" :rows="editorRows"
        @update:model-value="set(field.name, $event)">
        <template #actions><slot name="editor-actions" /></template>
        <template v-if="$slots['editor-feedback']" #feedback><slot name="editor-feedback" /></template>
      </JsCodeEditor>
      <div v-else-if="field.type === 'boolean'" class="field-label">
        <AppText variant="plain" as="label" :for="`${fieldId}-${field.name}`">{{ field.label || field.name }}</AppText>
        <AppSwitch :id="`${fieldId}-${field.name}`" :label="field.label || field.name"
          :model-value="value(field) === true" @update:model-value="set(field.name, $event)" />
        <AppText variant="plain" v-if="field.help" class="mt-1 font-normal text-slate-400">{{ field.help }}</AppText>
      </div>
      <AppText variant="plain" as="label" v-else class="field-label">
        <span v-if="!compactJsonLabel">{{ field.label || field.name }}</span>
        <AppTextarea variant="plain" v-if="field.multiline" class="field-control font-normal leading-relaxed" rows="3"
          :value="value(field) ?? ''" @input="set(field.name, ($event.target as HTMLTextAreaElement).value)" />
        <AppTextarea variant="plain" v-else-if="['json', 'array', 'object'].includes(field.type)" class="field-control font-mono font-normal leading-relaxed"
          :aria-label="compactJsonLabel" :class="compactJsonLabel && 'mt-0! min-h-9! py-1.5! [field-sizing:content]'"
          :rows="compactJsonLabel ? 1 : editorRows ? 8 : undefined"
          :value="value(field) === undefined ? '' : JSON.stringify(value(field), null, 2)" @change="changeJson(field, $event.target as HTMLTextAreaElement)" />
        <AppInput variant="plain" v-else :type="field.type === 'secret' ? 'password' : ['integer', 'number'].includes(field.type) ? 'number' : 'text'" :min="field.min" :max="field.max" :step="field.step ?? (field.type === 'integer' ? 1 : 'any')" :value="value(field) ?? ''"
          :required="field.required && !configuredSecrets?.includes(field.name)" class="field-control" autocomplete="off" @input="changeInput(field, $event.target as HTMLInputElement)" />
        <span v-if="field.type === 'secret' && configuredSecrets?.includes(field.name)" class="text-xs text-slate-400">{{ $t('keepSavedSecret') }}</span>
        <span v-if="errors[field.name]" class="text-rose-300">{{ errors[field.name] }}</span>
        <span v-if="field.help" class="mt-1 block font-normal text-slate-400">{{ field.help }}</span>
      </AppText>
    </div>
  </div>
</template>
