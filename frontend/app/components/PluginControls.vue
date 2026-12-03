<script setup lang="ts">
import { usePinpilot, type Device } from '~/composables/usePinpilot'
const props = defineProps<{ device: Device; compact?: boolean }>()
const store = usePinpilot()
const parameters = ref<Record<string, Record<string, any>>>({})
const busy = ref(false)
const message = ref('')
const result = ref<{ label: string; value: unknown } | null>(null)
const http = computed(() => props.device.definition?.setup_editor === 'http')

async function invoke(action: string, label: string) {
  busy.value = true
  message.value = ''
  result.value = null
  try {
    const response = await store.executeAction(props.device, action, parameters.value[action] || {})
    if (props.compact) result.value = { label, value: response.action_result }
  } catch (error: any) {
    message.value = error?.data?.detail || error.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="mt-3 space-y-2">
    <PluginPanel v-if="device.definition?.panels?.live" :key="device.id"
      :url="device.definition.panels.live" :kind="device.kind" mode="live" :device="device" />
    <form v-for="action in (device.definition?.panels?.live ? [] : device.definition?.actions || [])" :key="action.name"
      :class="compact ? 'space-y-2' : 'space-y-2 rounded-lg border border-white/10 p-2'"
      @submit.prevent="invoke(action.name, action.label)">
      <PluginFields v-if="!compact || action.parameters?.some(field => field.required ?? !Object.hasOwn(field, 'default'))"
        :schema="action.parameters || []" :model-value="parameters[action.name] || {}"
        @update:model-value="parameters[action.name] = $event" />
      <div :class="compact ? 'flex items-start gap-x-4 gap-y-2 flex-wrap' : ''">
        <button class="device-action" :disabled="busy || device.available === false">{{ busy && compact ? $t('running2') : action.label }}</button>
        <details v-if="compact && action.parameters?.length && action.parameters.every(field => !(field.required ?? !Object.hasOwn(field, 'default')))"
          class="min-w-0 max-w-xl rounded-lg px-2 py-1.5 text-xs text-slate-300 open:w-full open:border open:border-white/10">
          <summary class="cursor-pointer hover:text-emerald-200">{{ http ? $t('requestOverrides') : $t('actionOptions') }}</summary>
          <PluginFields class="mt-3" :schema="action.parameters" :model-value="parameters[action.name] || {}"
            @update:model-value="parameters[action.name] = $event" />
        </details>
      </div>
    </form>
    <details v-if="compact && result?.value !== undefined" open class="min-w-0 rounded-lg border border-white/10 p-3">
      <summary class="cursor-pointer text-xs font-semibold text-emerald-200">{{ $t('latestManualResult') }}</summary>
      <ResultValue class="mt-2 max-h-56 wrap-anywhere" :value="result.value" />
    </details>
    <p v-else-if="compact && result" role="status" class="text-xs text-emerald-200">{{ result.label }} {{ $t('completed') }}</p>
    <p v-if="message || device.sensor_error" class="text-xs text-rose-300">{{ message || device.sensor_error }}</p>
  </div>
</template>
