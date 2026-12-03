<script setup lang="ts">
const { t } = useI18n()
/**
 * Renders a plugin's declared ``options_schema`` as a real form.
 *
 * Sources and hardware are plugins, so their configuration is whatever the
 * plugin declares: a clock has one timezone, a weather source wants a city name,
 * a sensor wants a unit from a fixed list. Driving the form from the schema means
 * a third-party plugin gets a working setup screen without any frontend change.
 *
 * The type list here mirrors ``OPTION_TYPES`` in ``backend/plugins/manifest.py``.
 * Adding a type means adding a branch below and nothing else.
 */
export interface SchemaOption {
  name: string
  label?: string
  type?: string
  editor?: string
  default?: any
  placeholder?: string
  help?: string
  min?: number
  max?: number
  step?: number
  max_items?: number
  options?: Array<{ value: string; label: string }>
  required?: boolean
  language?: string
  pattern?: string
}

const props = withDefaults(defineProps<{
  schema: SchemaOption[]
  modelValue: Record<string, any>
  disabled?: boolean
}>(), { disabled: false })

const emit = defineEmits<{ 'update:modelValue': [value: Record<string, any>] }>()

const LIST_TYPES = ['multiselect', 'text_list', 'number_list']
const CHOICE_TYPES = ['select', 'radio', 'multiselect']

/** Sensible defaults so a fresh source is valid before the user touches it. */
function defaultFor(option: SchemaOption): any {
  if (option.default !== undefined) return option.default
  if (LIST_TYPES.includes(option.type || '')) return []
  switch (option.type) {
    case 'boolean': return false
    case 'integer':
    case 'number': return option.min ?? 0
    case 'json': return []
    case 'select':
    case 'radio': return option.options?.[0]?.value ?? ''
    default: return ''
  }
}

const values = computed(() => {
  const out: Record<string, any> = {}
  for (const option of props.schema) {
    out[option.name] = props.modelValue?.[option.name] ?? defaultFor(option)
  }
  return out
})

function update(name: string, value: any) {
  emit('update:modelValue', { ...props.modelValue, [name]: value })
}

function asText(option: SchemaOption): string {
  const value = values.value[option.name]
  if (option.type === 'json') {
    return typeof value === 'string' ? value : JSON.stringify(value ?? [], null, 2)
  }
  return value === null || value === undefined ? '' : String(value)
}

function setText(option: SchemaOption, raw: string) {
  if (option.type === 'integer') {
    const parsed = Number.parseInt(raw, 10)
    update(option.name, Number.isNaN(parsed) ? '' : parsed)
    return
  }
  if (option.type === 'number') {
    const parsed = Number.parseFloat(raw)
    update(option.name, Number.isNaN(parsed) ? '' : parsed)
    return
  }
  if (option.type === 'json') {
    // Keep the raw string while it is mid-edit; the caller parses on save.
    update(option.name, raw)
    return
  }
  update(option.name, raw)
}

function jsonError(option: SchemaOption): string {
  if (option.type !== 'json') return ''
  const value = values.value[option.name]
  if (value === '' || value === undefined || value === null) return ''
  if (typeof value !== 'string') return ''
  try { JSON.parse(value); return '' }
  catch { return t('notValidJsonYet') }
}

// ---------------------------------------------------------------- list helpers

function listValue(option: SchemaOption): any[] {
  const value = values.value[option.name]
  return Array.isArray(value) ? value : []
}

function setListItem(option: SchemaOption, index: number, raw: string) {
  const next = [...listValue(option)]
  if (option.type === 'number_list') {
    const parsed = Number.parseFloat(raw)
    next[index] = Number.isNaN(parsed) ? '' : parsed
  } else {
    next[index] = raw
  }
  update(option.name, next)
}

function addListItem(option: SchemaOption) {
  if (option.max_items && listValue(option).length >= option.max_items) return
  update(option.name, [...listValue(option), option.type === 'number_list' ? 0 : ''])
}

function removeListItem(option: SchemaOption, index: number) {
  update(option.name, listValue(option).filter((_, position) => position !== index))
}

function toggleChoice(option: SchemaOption, value: string) {
  const current = listValue(option)
  update(option.name, current.includes(value)
    ? current.filter(item => item !== value)
    : [...current, value])
}

function canAdd(option: SchemaOption): boolean {
  return !option.max_items || listValue(option).length < option.max_items
}

/** A required field is empty when it holds nothing a user would call a value. */
function isEmpty(option: SchemaOption): boolean {
  const value = values.value[option.name]
  if (Array.isArray(value)) return value.length === 0 || value.every(item => item === '' || item === null)
  return value === '' || value === null || value === undefined
}

const visible = computed(() => props.schema.filter(option => option.name !== 'fields'))
</script>

<template>
  <div class="space-y-4">
    <div v-for="option in visible" :key="option.name" class="grid gap-1.5">
      <label :for="`opt-${option.name}`" class="field-label">
        {{ option.label || option.name }}
        <span v-if="option.required" class="text-rose-300" :title="$t('required')">*</span>
      </label>

      <!-- Boolean -->
      <button
        v-if="option.type === 'boolean'"
        :id="`opt-${option.name}`" type="button" role="switch" :aria-checked="Boolean(values[option.name])"
        class="flex w-full items-center justify-between rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-left text-sm transition hover:border-white/20"
        :disabled="disabled" @click="update(option.name, !values[option.name])"
      >
        <span class="text-slate-300">{{ values[option.name] ? $t('enabled') : $t('disabled') }}</span>
        <span class="relative h-5 w-9 rounded-full transition" :class="values[option.name] ? 'bg-emerald-300' : 'bg-white/15'">
          <span class="absolute top-0.5 size-4 rounded-full bg-white transition-all" :class="values[option.name] ? 'left-[1.15rem]' : 'left-0.5'" />
        </span>
      </button>

      <!-- Select -->
      <AppSelect
        v-else-if="option.type === 'select'"
        :model-value="String(values[option.name] ?? '')"
        :options="option.options || []"
        :disabled="disabled"
        @change="update(option.name, $event)"
      />

      <!-- Radio -->
      <div v-else-if="option.type === 'radio'" :id="`opt-${option.name}`" class="grid gap-1.5" role="radiogroup">
        <button
          v-for="choice in option.options || []" :key="choice.value" type="button" role="radio"
          :aria-checked="values[option.name] === choice.value"
          class="flex items-center gap-2.5 rounded-xl border px-3 py-2 text-left text-sm transition"
          :class="values[option.name] === choice.value
            ? 'border-emerald-300/50 bg-emerald-300/10 text-emerald-100'
            : 'border-white/[.09] bg-inset/20 text-slate-300 hover:border-white/20'"
          :disabled="disabled" @click="update(option.name, choice.value)"
        >
          <span class="grid size-3.5 shrink-0 place-items-center rounded-full border" :class="values[option.name] === choice.value ? 'border-emerald-300' : 'border-slate-500'">
            <span v-if="values[option.name] === choice.value" class="size-1.5 rounded-full bg-emerald-300" />
          </span>
          {{ choice.label }}
        </button>
      </div>

      <!-- Multiselect -->
      <div v-else-if="option.type === 'multiselect'" :id="`opt-${option.name}`" class="flex flex-wrap gap-1.5">
        <button
          v-for="choice in option.options || []" :key="choice.value" type="button"
          :aria-pressed="listValue(option).includes(choice.value)"
          class="rounded-lg border px-2.5 py-1.5 text-xs transition"
          :class="listValue(option).includes(choice.value)
            ? 'border-emerald-300/50 bg-emerald-300/15 text-emerald-100'
            : 'border-white/[.09] bg-inset/20 text-slate-300 hover:border-white/20'"
          :disabled="disabled" @click="toggleChoice(option, choice.value)"
        >{{ choice.label }}</button>
      </div>

      <!-- Text list / number list -->
      <div v-else-if="option.type === 'text_list' || option.type === 'number_list'" :id="`opt-${option.name}`" class="space-y-1.5">
        <div v-for="(_, index) in listValue(option)" :key="`${option.name}-${index}`" class="flex items-center gap-1.5">
          <input
            :type="option.type === 'number_list' ? 'number' : 'text'"
            :step="option.type === 'number_list' ? (option.step ?? 'any') : undefined"
            :min="option.type === 'number_list' ? option.min : undefined"
            :max="option.type === 'number_list' ? option.max : undefined"
            class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2 text-sm text-slate-200 outline-none focus:border-emerald-300/40"
            :class="option.type === 'text_list' && 'font-mono text-xs'"
            :value="listValue(option)[index]" :disabled="disabled"
            :placeholder="option.placeholder"
            @input="setListItem(option, index, ($event.target as HTMLInputElement).value)"
          >
          <button
            type="button" class="shrink-0 rounded-lg border border-white/[.09] px-2 py-2 text-xs text-slate-400 hover:border-rose-300/30 hover:text-rose-300"
            :disabled="disabled" :aria-label="$t('removeValueEntry', [option.label || option.name])"
            @click="removeListItem(option, index)"
          >✕</button>
        </div>
        <button
          type="button" class="rounded-lg border border-white/[.09] px-2.5 py-1.5 text-xs text-slate-300 transition hover:border-emerald-300/40 hover:text-emerald-200"
          :disabled="disabled || !canAdd(option)" @click="addListItem(option)"
        >{{ $t('add2') }} {{ option.type === 'number_list' ? 'number' : 'entry' }}</button>
        <p v-if="option.max_items" class="text-[10px] text-slate-500">{{ listValue(option).length }} / {{ option.max_items }}</p>
      </div>

      <!-- Long text / JSON -->
      <textarea
        v-else-if="option.type === 'json'"
        :id="`opt-${option.name}`" rows="4" spellcheck="false"
        class="w-full rounded-xl border border-white/[.09] bg-inset/30 px-3 py-2 font-mono text-[11px] leading-5 text-slate-200 outline-none focus:border-emerald-300/40"
        :value="asText(option)" :disabled="disabled" :placeholder="option.placeholder"
        @input="setText(option, ($event.target as HTMLTextAreaElement).value)"
      />

      <!-- Code. Wrapped so the language hint stays inside this branch: a bare
           sibling element here would restart the v-if chain and make every
           option fall through to the text input. -->
      <div v-else-if="option.type === 'code'" class="grid gap-1">
        <textarea
          :id="`opt-${option.name}`" :rows="option.max ?? 8" spellcheck="false"
          class="w-full rounded-xl border border-white/[.09] bg-canvas px-3 py-2 font-mono text-[11px] leading-5 text-slate-200 outline-none focus:border-emerald-300/40"
          :value="asText(option)" :disabled="disabled" :placeholder="option.placeholder"
          @input="setText(option, ($event.target as HTMLTextAreaElement).value)"
        />
        <p v-if="option.language" class="text-[10px] text-slate-500">{{ option.language }}</p>
      </div>

      <!-- Secret -->
      <input
        v-else-if="option.type === 'secret'"
        :id="`opt-${option.name}`" type="password" autocomplete="new-password"
        class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 font-mono text-xs text-slate-200 outline-none focus:border-emerald-300/40"
        :value="asText(option)" :disabled="disabled" :placeholder="option.placeholder"
        @input="setText(option, ($event.target as HTMLInputElement).value)"
      />

      <!-- Number -->
      <input
        v-else-if="option.type === 'number' || option.type === 'integer'"
        :id="`opt-${option.name}`" type="number" inputmode="decimal"
        class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-emerald-300/40"
        :value="asText(option)" :min="option.min" :max="option.max" :step="option.step ?? (option.type === 'integer' ? 1 : 'any')"
        :disabled="disabled" :placeholder="option.placeholder"
        @input="setText(option, ($event.target as HTMLInputElement).value)"
      />

      <!-- Text -->
      <input
        v-else
        :id="`opt-${option.name}`" type="text"
        class="w-full rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 font-mono text-xs text-slate-200 outline-none focus:border-emerald-300/40"
        :value="asText(option)" :disabled="disabled" :placeholder="option.placeholder"
        :pattern="option.pattern"
        @input="setText(option, ($event.target as HTMLInputElement).value)"
      />

      <p v-if="jsonError(option)" class="text-[10px] text-amber-300">{{ jsonError(option) }}</p>
      <p v-else-if="option.required && isEmpty(option)" class="text-[10px] text-amber-300">{{ $t('required') }}</p>
      <p v-else-if="option.help" class="text-[10px] leading-4 text-slate-500">{{ option.help }}</p>
    </div>

    <p v-if="!visible.length" class="text-xs text-slate-500">{{ $t('thisDeviceNeedsNoConfiguration') }}</p>
  </div>
</template>
