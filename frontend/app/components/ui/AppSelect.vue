<script setup lang="ts">
import {
  computed,
  getCurrentInstance,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  useId,
  watch,
} from 'vue';

import AppSelectOption from './AppSelectOption.vue';

export interface SelectOption {
  value: string;
  label: string;
  disabled?: boolean;
}

const props = withDefaults(
  defineProps<{
    options: SelectOption[];
    label?: string;
    placeholder?: string;
    required?: boolean;
    disabled?: boolean;
    search?: string;
    searchOptions?: SelectOption[];
    emptySearchLabel?: string;
  }>(),
  {
    required: false,
    disabled: false,
  },
);
const model = defineModel<string>({ default: '' });
const emit = defineEmits<{
  'update:search': [value: string];
  change: [value: string];
}>();
const translate = getCurrentInstance()?.appContext.config.globalProperties.$t;
const open = ref(false);
const floating = ref(false);
const root = ref<HTMLElement | null>(null);
const trigger = ref<HTMLButtonElement | null>(null);
const searchInput = ref<HTMLInputElement | null>(null);
const menu = ref<HTMLElement | null>(null);
const listId = useId();
const anchor = `--select-${listId}`;
const active = ref('');
const selected = computed(() =>
  props.options.find((option) => option.value === model.value),
);
const searchable = computed(() => props.searchOptions !== undefined);
const visibleOptions = computed(() => props.searchOptions ?? props.options);
const enabledOptions = computed(() =>
  visibleOptions.value.filter((option) => !option.disabled),
);

function optionId(option: SelectOption) {
  return `${listId}-${visibleOptions.value.indexOf(option)}`;
}

function highlight(option?: SelectOption) {
  active.value = option ? optionId(option) : '';
  if (option)
    nextTick(() =>
      document
        .getElementById(optionId(option))
        ?.scrollIntoView({ block: 'nearest' }),
    );
}

function openMenu(backward = false) {
  if (props.disabled || open.value) return;
  const overlay = !!root.value?.closest(
    '[data-app-modal], [data-select-overlay]',
  );
  floating.value =
    overlay &&
    typeof HTMLElement.prototype.showPopover === 'function' &&
    CSS.supports('position-try-fallbacks', 'flip-block');
  open.value = true;
  if (floating.value) nextTick(() => menu.value?.showPopover());
  else if (overlay)
    nextTick(() => menu.value?.scrollIntoView({ block: 'nearest' }));
  highlight(
    enabledOptions.value.find((option) => option.value === model.value) ??
      (backward ? enabledOptions.value.at(-1) : enabledOptions.value[0]),
  );
}

function closeMenu() {
  open.value = false;
  if (props.search) emit('update:search', '');
}

function updateSearch(event: Event) {
  openMenu();
  emit('update:search', (event.target as HTMLInputElement).value);
}

watch(
  () => props.disabled,
  (disabled) => {
    if (disabled) closeMenu();
  },
);

watch(
  () => props.search,
  () => {
    if (open.value) highlight(enabledOptions.value[0]);
  },
);

function choose(option: SelectOption) {
  if (option.disabled || props.disabled) return;
  model.value = option.value;
  emit('change', option.value);
  closeMenu();
  if (searchable.value) nextTick(() => searchInput.value?.select());
  trigger.value?.focus();
}
function onOutside(event: PointerEvent) {
  if (root.value && !root.value.contains(event.target as Node)) closeMenu();
}
function onKeydown(event: KeyboardEvent) {
  if (props.disabled || event.isComposing) return;
  if (event.key === 'Escape' || event.key === 'Tab') {
    if (event.key === 'Escape' && open.value) {
      event.preventDefault();
      event.stopPropagation();
      if (searchable.value) nextTick(() => searchInput.value?.select());
    }
    closeMenu();
    return;
  }
  const options = enabledOptions.value;
  const index = options.findIndex(
    (option) => optionId(option) === active.value,
  );
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault();
    const backward = event.key === 'ArrowUp';
    if (!open.value) openMenu(backward);
    else
      highlight(
        options[
          Math.min(options.length - 1, Math.max(0, index + (backward ? -1 : 1)))
        ],
      );
  } else if (
    !searchable.value &&
    open.value &&
    (event.key === 'Home' || event.key === 'End')
  ) {
    event.preventDefault();
    highlight(event.key === 'Home' ? options[0] : options.at(-1));
  } else if (
    (event.key === 'Enter' && (open.value || searchable.value)) ||
    (event.key === ' ' && open.value && !searchable.value)
  ) {
    event.preventDefault();
    if (!open.value) openMenu();
    else if (options[index]) choose(options[index]);
  }
}
onMounted(() => document.addEventListener('pointerdown', onOutside));
onBeforeUnmount(() => document.removeEventListener('pointerdown', onOutside));
</script>

<template>
  <div ref="root" class="app-select" @keydown="onKeydown">
    <div v-if="searchable" class="app-select-search">
      <input
        ref="searchInput"
        type="text"
        class="app-select-trigger"
        role="combobox"
        autocomplete="off"
        :style="floating ? { 'anchor-name': anchor } : undefined"
        :value="open ? search : selected?.label"
        :placeholder="placeholder"
        aria-autocomplete="list"
        aria-haspopup="listbox"
        :aria-expanded="open"
        :aria-label="label"
        :aria-controls="open ? listId : undefined"
        :aria-activedescendant="open && active ? active : undefined"
        :aria-required="required"
        :disabled="disabled"
        @click="openMenu()"
        @focus="openMenu()"
        @blur="closeMenu"
        @input="updateSearch"
      />
      <svg
        class="app-select-chevron"
        viewBox="0 0 20 20"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="m5 7.5 5 5 5-5"
          stroke="currentColor"
          stroke-width="1.6"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </div>
    <button
      v-else
      ref="trigger"
      type="button"
      class="app-select-trigger"
      :style="floating ? { 'anchor-name': anchor } : undefined"
      role="combobox"
      aria-haspopup="listbox"
      :aria-expanded="open"
      :aria-label="label"
      :aria-controls="open ? listId : undefined"
      :aria-activedescendant="open && active ? active : undefined"
      :aria-required="required"
      :disabled="disabled"
      @click="open ? closeMenu() : openMenu()"
    >
      <span :class="selected ? 'app-select-value' : 'app-select-placeholder'">
        {{
          selected?.label ||
          (placeholder ?? translate?.('chooseAnOption') ?? 'Choose an option')
        }}
      </span>
      <svg
        class="app-select-chevron"
        viewBox="0 0 20 20"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="m5 7.5 5 5 5-5"
          stroke="currentColor"
          stroke-width="1.6"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </button>
    <Transition
      name="menu"
      @before-leave="(element) => element.setAttribute('inert', '')"
    >
      <div
        v-if="open"
        :id="listId"
        ref="menu"
        class="app-select-menu"
        role="listbox"
        :aria-label="label"
        :popover="floating ? 'manual' : undefined"
        :style="floating ? { 'position-anchor': anchor } : undefined"
      >
        <p
          v-if="searchable && !visibleOptions.length"
          role="option"
          aria-disabled="true"
          class="app-select-option app-select-option-disabled"
        >
          {{
            emptySearchLabel ?? translate?.('noMatchingPlugins') ?? 'No matches'
          }}
        </p>
        <AppSelectOption
          v-for="option in visibleOptions"
          :key="option.value"
          :id="optionId(option)"
          :label="option.label"
          :selected="option.value === model"
          :active="optionId(option) === active"
          :disabled="option.disabled"
          :searchable="searchable"
          @choose="choose(option)"
        />
      </div>
    </Transition>
  </div>
</template>
