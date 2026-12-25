<script setup lang="ts">
import { ref, useId } from 'vue';
import AppButton from './AppButton.vue';

const props = defineProps<{
  label: string;
  items: { value: string; label: string; disabled?: boolean }[];
  context?: boolean;
}>();
const emit = defineEmits<{ select: [value: string] }>();
const id = useId();
const menu = ref<HTMLElement | null>(null);
const trigger = ref<HTMLElement | null>(null);
const open = ref(false);

function actions() {
  return [
    ...(menu.value?.querySelectorAll<HTMLButtonElement>(
      'button:not(:disabled)',
    ) ?? []),
  ];
}

function show(event?: MouseEvent) {
  if (event) event.preventDefault();
  const panel = menu.value;
  if (!panel) return;
  const anchor = trigger.value?.getBoundingClientRect();
  if (!anchor) return;
  const point = props.context && event && (event.clientX || event.clientY);
  const x = point ? event.clientX : anchor.left;
  const y = point ? event.clientY : anchor.bottom;
  if (!panel.matches(':popover-open')) panel.showPopover();
  const { width, height } = panel.getBoundingClientRect();
  const top = !point && y + height > innerHeight ? anchor.top - height : y;
  panel.style.setProperty(
    '--app-menu-x',
    `${Math.max(0, Math.min(x, innerWidth - width))}px`,
  );
  panel.style.setProperty(
    '--app-menu-y',
    `${Math.max(0, Math.min(top, innerHeight - height))}px`,
  );
  actions()[0]?.focus();
}

function close() {
  menu.value?.hidePopover();
  trigger.value?.querySelector('button')?.focus();
}

function navigate(event: KeyboardEvent) {
  if (event.key === 'Escape') {
    event.preventDefault();
    close();
    return;
  }
  if (event.key === 'Tab') {
    close();
    return;
  }
  const enabled = actions();
  const index = enabled.indexOf(document.activeElement as HTMLButtonElement);
  const next = {
    ArrowDown: (index + 1) % enabled.length,
    ArrowUp: (index + enabled.length - 1) % enabled.length,
    Home: 0,
    End: enabled.length - 1,
  }[event.key];
  if (next === undefined) return;
  event.preventDefault();
  enabled[next]?.focus();
}
</script>

<template>
  <span
    ref="trigger"
    class="app-menu-trigger"
    tabindex="-1"
    @contextmenu="context && show($event)"
    @keydown.shift.f10="context && ($event.preventDefault(), show())"
    @keydown.menu="context && ($event.preventDefault(), show())"
  >
    <AppButton
      aria-haspopup="menu"
      :aria-controls="id"
      :aria-expanded="open"
      :aria-label="label"
      @click="show()"
    >
      <slot>{{ label }}</slot>
    </AppButton>
  </span>
  <div
    :id="id"
    ref="menu"
    class="app-popover app-menu"
    popover="auto"
    role="menu"
    :aria-label="label"
    @toggle="open = menu?.matches(':popover-open') ?? false"
    @keydown="navigate"
  >
    <AppButton
      v-for="item in items"
      :key="item.value"
      role="menuitem"
      tabindex="-1"
      :disabled="item.disabled"
      @click="(close(), emit('select', item.value))"
    >
      {{ item.label }}
    </AppButton>
  </div>
</template>
