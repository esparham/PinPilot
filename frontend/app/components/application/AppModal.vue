<script lang="ts">
const modalStack: HTMLElement[] = [];
const blockedRoots = new Set<HTMLElement>();
</script>

<script setup lang="ts">
import { onBeforeMount, onBeforeUnmount, onMounted, ref } from 'vue';

defineOptions({ inheritAttrs: false });
defineProps<{ dismissOnBackdrop?: boolean; drawer?: boolean }>();
const emit = defineEmits<{ dismiss: [] }>();
const overlay = ref<HTMLElement | null>(null);
const panel = ref<HTMLElement | null>(null);
let opener: HTMLElement | null = null;

function syncBackground() {
  const top = modalStack.at(-1);
  modalStack.forEach((item, index) => {
    item.inert = item !== top;
    item.style.zIndex = String(100 + index);
  });
  if (!top) {
    for (const root of blockedRoots) root.inert = false;
    blockedRoots.clear();
    return;
  }
  const nuxtRoot = document.getElementById('__nuxt');
  const roots =
    nuxtRoot && !nuxtRoot.contains(top)
      ? [nuxtRoot]
      : [...document.body.children];
  for (const root of roots) {
    if (
      !(root instanceof HTMLElement) ||
      root.inert ||
      root.contains(top) ||
      root.matches('[data-app-modal], script, style, link')
    )
      continue;
    root.inert = true;
    blockedRoots.add(root);
  }
}

function handleKey(event: KeyboardEvent) {
  if (
    !overlay.value ||
    overlay.value.inert ||
    event.defaultPrevented ||
    event.isComposing
  )
    return;
  if (event.key === 'Escape') {
    event.preventDefault();
    emit('dismiss');
  } else if (event.key === 'Tab') {
    const stops = [
      ...(panel.value?.querySelectorAll<HTMLElement>(
        'button, input, select, textarea, a[href], summary, [tabindex], [contenteditable="true"]',
      ) || []),
    ].filter(
      (item) =>
        (item.tabIndex >= 0 || item.matches('summary:first-child')) &&
        !item.matches(':disabled') &&
        item.getClientRects().length,
    );
    const index = stops.indexOf(document.activeElement as HTMLElement);
    if (
      !stops.length ||
      (event.shiftKey
        ? index <= 0
        : index === stops.length - 1 ||
          !panel.value?.contains(document.activeElement))
    ) {
      event.preventDefault();
      const target = (event.shiftKey ? stops.at(-1) : stops[0]) ?? panel.value;
      target?.focus();
    }
  }
}

onBeforeMount(() => {
  opener = document.activeElement as HTMLElement | null;
});
onMounted(() => {
  if (!overlay.value) return;
  modalStack.push(overlay.value);
  const alreadyFocused = panel.value?.contains(document.activeElement);
  syncBackground();
  if (!alreadyFocused)
    (
      panel.value?.querySelector<HTMLElement>('[data-modal-focus]') ??
      panel.value
    )?.focus({ preventScroll: true });
  document.addEventListener('keydown', handleKey);
});
onBeforeUnmount(() => {
  document.removeEventListener('keydown', handleKey);
  if (overlay.value) {
    overlay.value.inert = true;
    const index = modalStack.indexOf(overlay.value);
    if (index >= 0) modalStack.splice(index, 1);
  }
  syncBackground();
  if (opener?.isConnected) opener.focus({ preventScroll: true });
});
</script>

<template>
  <div
    ref="overlay"
    data-app-modal
    :class="
      drawer
        ? 'app-drawer-overlay'
        : 'fixed inset-0 z-[100] grid grid-cols-[minmax(0,1fr)] place-items-center bg-scrim/75 p-3 backdrop-blur-sm'
    "
    @click.self="dismissOnBackdrop && emit('dismiss')"
  >
    <section
      v-bind="$attrs"
      ref="panel"
      role="dialog"
      aria-modal="true"
      tabindex="-1"
      :class="drawer ? 'app-drawer-panel' : 'min-w-0 focus:outline-none'"
    >
      <slot />
    </section>
  </div>
</template>
