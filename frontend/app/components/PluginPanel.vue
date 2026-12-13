<script setup lang="ts">
import type { Device } from '~/composables/usePinpilot'
import { getAppearanceFont } from '~/composables/useAppearancePreferences'

const props = defineProps<{
  url: string; kind: string; mode: 'setup' | 'live'
  device?: Device | null; options?: Record<string, any>
}>()
const emit = defineEmits<{ draft: [options: Record<string, any>]; valid: [valid: boolean] }>()
const frame = ref<HTMLIFrameElement>()
let loaded = false
let ready = false
let busy = false
let themeObserver: MutationObserver | undefined

const themeColors = {
  canvas: '--color-canvas',
  panel: '--color-panel',
  dialog: '--color-dialog',
  control: '--color-control',
  input: '--color-input',
  text: '--page-ink',
  mutedText: '--color-slate-400',
  brand: '--brand',
  accent: '--accent-rgb',
  accentText: '--primary-ink',
}

function send(type: string, body: object = {}) {
  // Public device options and ports can contain Vue proxies, which postMessage cannot clone.
  const message = JSON.parse(JSON.stringify({ protocol: 2, type, ...body }))
  frame.value?.contentWindow?.postMessage(message, '*')
}
function readHostTheme() {
  const root = document.documentElement
  const { theme, accent, uiSize, density, motion, contrast, uiFont } = root.dataset
  const font = getAppearanceFont(uiFont)
  const style = getComputedStyle(root)
  const colors = Object.fromEntries(Object.entries(themeColors).map(([name, token]) => {
    const value = style.getPropertyValue(token).trim()
    return [name, name === 'accent' ? `rgb(${value})` : value]
  }))
  return {
    name: theme,
    accent: accent || 'theme',
    colorScheme: style.colorScheme,
    appearance: { size: uiSize, density, motion, contrast },
    colors,
    font,
  }
}
function sendState() {
  if (ready && props.mode === 'live') send('state', {
    state: { ports: props.device?.ports || {}, available: props.device?.available, error: props.device?.sensor_error },
  })
}
function initialize() {
  if (loaded) {
    ready = false
    themeObserver?.disconnect()
    if (props.mode === 'setup') emit('valid', false)
    return
  }
  loaded = true
  ready = true
  // Setup frames start from saved public options. Draft credentials stay in the editing frame.
  send('init', { kind: props.kind, options: props.device?.options || {}, theme: readHostTheme() })
  // Read the applied CSS after the host updates its root attributes and accent style.
  themeObserver = new MutationObserver(() => send('theme', { theme: readHostTheme() }))
  themeObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['data-theme', 'data-accent', 'style', 'data-ui-size', 'data-density', 'data-motion', 'data-contrast', 'data-ui-font'],
  })
  sendState()
}

async function receive(event: MessageEvent) {
  if (!ready || event.origin !== 'null' || event.source !== frame.value?.contentWindow || event.data?.protocol !== 2) return
  const { type, options, action, parameters, id } = event.data
  if (props.mode === 'setup' && type === 'invalidDraft') emit('valid', false)
  if (props.mode === 'setup' && type === 'draft' && options && typeof options === 'object' && !Array.isArray(options)) {
    emit('draft', options)
    emit('valid', true)
  }
  if (busy) return
  const preview = props.mode === 'setup' && type === 'preview'
  const invoke = props.mode === 'live' && type === 'action' && props.device?.definition?.actions?.some(spec => spec.name === action)
  if (!preview && !invoke) return
  busy = true
  const source = frame.value
  try {
    if (preview) {
      const result = await $fetch('/api/plugin-packages/preview/' + encodeURIComponent(props.kind), {
        method: 'POST', body: { options: props.options || {}, instance_id: props.device?.id }, credentials: 'include',
      })
      if (source === frame.value) send('previewResult', { id, result })
    } else {
      const state = await $fetch<Device & { action_result: any }>(`/api/devices/${props.device!.id}/actions`, {
        method: 'POST', body: { action, parameters }, credentials: 'include',
      })
      if (source === frame.value) send('actionResult', { id, result: state.action_result })
    }
  } catch (error: any) {
    if (source === frame.value) send('error', { id, message: error?.data?.detail || error.message })
  } finally {
    busy = false
  }
}
watch(() => props.device, sendState, { deep: true })
onMounted(() => window.addEventListener('message', receive))
onBeforeUnmount(() => {
  themeObserver?.disconnect()
  window.removeEventListener('message', receive)
})
</script>

<template>
  <iframe ref="frame" :src="url" :title="$t('valueValuePanel', [kind, mode])" sandbox="allow-scripts"
    class="w-full rounded-lg border border-white/10 bg-dialog" :class="mode === 'setup' ? 'h-[520px]' : 'h-64'" @load="initialize" />
</template>
