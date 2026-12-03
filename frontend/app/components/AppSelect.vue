<script setup lang="ts">
export interface SelectOption { value: string; label: string; disabled?: boolean }

const props = withDefaults(defineProps<{ modelValue: string; options: SelectOption[]; label?: string; placeholder?: string; required?: boolean; disabled?: boolean }>(), {
  required: false, disabled: false,
})
const emit = defineEmits<{ 'update:modelValue': [value: string]; change: [value: string] }>()
const open = ref(false)
const floating = ref(false)
const root = ref<HTMLElement | null>(null)
const trigger = ref<HTMLButtonElement | null>(null)
const menu = ref<HTMLElement | null>(null)
const listId = useId()
const anchor = `--select-${listId}`
const active = ref('')
const selected = computed(() => props.options.find(option => option.value === props.modelValue))
const enabledOptions = computed(() => props.options.filter(option => !option.disabled))

function optionId(option: SelectOption) {
  return `${listId}-${props.options.indexOf(option)}`
}

function highlight(option?: SelectOption) {
  active.value = option ? optionId(option) : ''
  if (option) nextTick(() => document.getElementById(optionId(option))?.scrollIntoView({ block: 'nearest' }))
}

function openMenu(backward = false) {
  if (props.disabled) return
  floating.value = !!root.value?.closest('[data-app-modal], [data-select-overlay]')
    && typeof HTMLElement.prototype.showPopover === 'function'
    && CSS.supports('position-try-fallbacks', 'flip-block')
  open.value = true
  if (floating.value) nextTick(() => menu.value?.showPopover())
  highlight(enabledOptions.value.find(option => option.value === props.modelValue)
    ?? (backward ? enabledOptions.value.at(-1) : enabledOptions.value[0]))
}

function choose(option: SelectOption) {
  if (option.disabled || props.disabled) return
  emit('update:modelValue', option.value)
  emit('change', option.value)
  open.value = false
  trigger.value?.focus()
}
function onOutside(event: PointerEvent) {
  if (root.value && !root.value.contains(event.target as Node)) open.value = false
}
function onKeydown(event: KeyboardEvent) {
  if (props.disabled) return
  if (event.key === 'Escape' || event.key === 'Tab') {
    if (event.key === 'Escape' && open.value) {
      event.preventDefault()
      event.stopPropagation()
    }
    open.value = false
    return
  }
  const options = enabledOptions.value
  const index = options.findIndex(option => optionId(option) === active.value)
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    const backward = event.key === 'ArrowUp'
    if (!open.value) openMenu(backward)
    else highlight(options[Math.min(options.length - 1, Math.max(0, index + (backward ? -1 : 1)))])
  } else if (open.value && (event.key === 'Home' || event.key === 'End')) {
    event.preventDefault()
    highlight(event.key === 'Home' ? options[0] : options.at(-1))
  } else if (open.value && (event.key === 'Enter' || event.key === ' ')) {
    event.preventDefault()
    if (options[index]) choose(options[index])
  }
}
onMounted(() => document.addEventListener('pointerdown', onOutside))
onBeforeUnmount(() => document.removeEventListener('pointerdown', onOutside))
</script>

<template>
  <div ref="root" class="app-select" @keydown="onKeydown">
    <button ref="trigger" type="button" class="app-select-trigger" :style="floating ? { 'anchor-name': anchor } : undefined"
      role="combobox" aria-haspopup="listbox" :aria-expanded="open"
      :aria-label="label" :aria-controls="open ? listId : undefined" :aria-activedescendant="open && active ? active : undefined"
      :aria-required="required" :disabled="disabled" @click="open ? open = false : openMenu()">
      <span :class="selected ? 'text-slate-100' : 'text-slate-500'">{{ selected?.label || (placeholder ?? $t('chooseAnOption')) }}</span>
      <svg class="size-4 shrink-0 text-slate-400 transition" :class="open && 'rotate-180'" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m5 7.5 5 5 5-5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
    <div v-if="open" :id="listId" ref="menu" class="app-select-menu" role="listbox" :aria-label="label"
      :popover="floating ? 'manual' : undefined" :style="floating ? { 'position-anchor': anchor } : undefined">
      <button v-for="option in options" :id="optionId(option)" :key="option.value" type="button" role="option" tabindex="-1"
        :aria-selected="option.value === modelValue" :disabled="option.disabled" class="app-select-option"
        :class="[option.value === modelValue && 'app-select-option-selected', optionId(option) === active && 'app-select-option-active', option.disabled && 'app-select-option-disabled']" @click="choose(option)">
        <span>{{ option.label }}</span><span v-if="option.value === modelValue" aria-hidden="true" class="text-emerald-300">✓</span>
      </button>
    </div>
  </div>
</template>
