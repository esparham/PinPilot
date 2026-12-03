<script setup lang="ts">
import type { Device } from '~/composables/usePinpilot'

const props = defineProps<{
  url: string; kind: string; mode: 'setup' | 'live'
  device?: Device | null; options?: Record<string, any>
}>()
const emit = defineEmits<{ draft: [options: Record<string, any>]; valid: [valid: boolean] }>()
const frame = ref<HTMLIFrameElement>()
let loaded = false
let ready = false
let busy = false

function send(type: string, body: object = {}) {
  frame.value?.contentWindow?.postMessage({ protocol: 2, type, ...body }, '*')
}
function sendState() {
  if (ready && props.mode === 'live') send('state', {
    state: { ports: props.device?.ports || {}, available: props.device?.available, error: props.device?.sensor_error },
  })
}
function initialize() {
  if (loaded) {
    ready = false
    if (props.mode === 'setup') emit('valid', false)
    return
  }
  loaded = true
  ready = true
  // Setup frames start from saved public options. Draft credentials stay in the editing frame.
  send('init', { kind: props.kind, options: props.device?.options || {} })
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
onBeforeUnmount(() => window.removeEventListener('message', receive))
</script>

<template>
  <iframe ref="frame" :src="url" :title="$t('valueValuePanel', [kind, mode])" sandbox="allow-scripts"
    class="w-full rounded-lg border border-white/10 bg-dialog" :class="mode === 'setup' ? 'h-[520px]' : 'h-64'" @load="initialize" />
</template>
