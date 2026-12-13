<script setup lang="ts">
defineOptions({ inheritAttrs: false })
defineProps<{ dismissOnBackdrop?: boolean }>()
const emit = defineEmits<{ dismiss: [] }>()
const overlay = ref<HTMLElement | null>(null)
const panel = ref<HTMLElement | null>(null)
let opener: HTMLElement | null = null

function syncBackground() {
  const overlays = [...document.querySelectorAll<HTMLElement>('[data-app-modal]:not([data-closing])')]
  const top = overlays.at(-1)
  for (const item of overlays) item.inert = item !== top
  const root = document.getElementById('__nuxt')
  if (root) root.inert = !!top
}

function handleKey(event: KeyboardEvent) {
  if (!overlay.value || overlay.value.inert || event.defaultPrevented || event.isComposing) return
  if (event.key === 'Escape') {
    event.preventDefault()
    emit('dismiss')
  } else if (event.key === 'Tab') {
    const stops = [...(panel.value?.querySelectorAll<HTMLElement>('button, input, select, textarea, a[href], summary, [tabindex], [contenteditable="true"]') || [])]
      .filter(item => (item.tabIndex >= 0 || item.matches('summary:first-child')) && !item.matches(':disabled') && item.getClientRects().length)
    const index = stops.indexOf(document.activeElement as HTMLElement)
    if (!stops.length || (event.shiftKey ? index <= 0 : index === stops.length - 1 || !panel.value?.contains(document.activeElement))) {
      event.preventDefault()
      const target = (event.shiftKey ? stops.at(-1) : stops[0]) ?? panel.value
      target?.focus()
    }
  }
}

onBeforeMount(() => { opener = document.activeElement as HTMLElement | null })
onMounted(() => {
  const alreadyFocused = panel.value?.contains(document.activeElement)
  syncBackground()
  if (!alreadyFocused) (panel.value?.querySelector<HTMLElement>('[data-modal-focus]') ?? panel.value)?.focus({ preventScroll: true })
  document.addEventListener('keydown', handleKey)
})
onBeforeUnmount(() => {
  document.removeEventListener('keydown', handleKey)
  if (overlay.value) {
    overlay.value.inert = true
    overlay.value.setAttribute('data-closing', '')
  }
  syncBackground()
  if (opener?.isConnected) opener.focus({ preventScroll: true })
})
</script>

<template>
  <div ref="overlay" data-app-modal class="fixed inset-0 z-[100] grid grid-cols-[minmax(0,1fr)] place-items-center bg-scrim/75 p-3 backdrop-blur-sm"
    @click.self="dismissOnBackdrop && emit('dismiss')">
    <section v-bind="$attrs" ref="panel" role="dialog" aria-modal="true" tabindex="-1" class="min-w-0 focus:outline-none">
      <slot />
    </section>
  </div>
</template>
