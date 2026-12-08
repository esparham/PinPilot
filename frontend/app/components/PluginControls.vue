<script setup lang="ts">
import { useId } from 'vue'
import { usePinpilot, type Device } from '~/composables/usePinpilot'

const props = defineProps<{ device: Device }>()
const { t } = useI18n()
const store = usePinpilot()
const headingId = useId()
const open = ref(false)
const operation = ref('')
const inputs = ref<Record<string, any>>({})
const busy = ref(false)
const message = ref('')
const result = ref<{ result: unknown; state: Record<string, unknown> }>()
const operations = computed(() => props.device.definition?.actions?.filter(action => !action.hidden) || [])
const selected = computed(() => operations.value.find(item => item.name === operation.value))
const choices = computed(() => operations.value.map(item => ({
  value: item.name, label: item.name === '__read_state' ? t('readCurrentState') : item.label,
})))

function select(name: string) {
  operation.value = name
  inputs.value = {}
  result.value = undefined
  message.value = ''
}

function show() {
  select(operations.value[0]?.name || '')
  open.value = true
}

async function invoke() {
  if (busy.value || !selected.value) return
  busy.value = true
  message.value = ''
  result.value = undefined
  try {
    const response = await store.executeAction(props.device, operation.value, inputs.value)
    result.value = response.execution_output
  } catch (error: any) {
    message.value = typeof error?.data?.detail === 'string' ? error.data.detail : t('operationFailed')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="mt-3 space-y-2">
    <PluginPanel v-if="device.definition?.panels?.live" :key="device.id"
      :url="device.definition.panels.live" :kind="device.kind" mode="live" :device="device" />
    <button v-if="operations.length" type="button" class="device-action" :disabled="device.available === false" @click="show">{{ $t('openPluginRunner') }}</button>
    <p v-if="device.last_read_at != null" class="text-xs text-slate-400">
      {{ $t('latestReadingAt', [new Date(device.last_read_at * 1000).toLocaleString($i18n.locale)]) }}
    </p>
    <p v-if="device.sensor_error" class="text-xs text-rose-300">{{ device.sensor_error }}</p>
    <AppModal v-if="open" class="max-h-[90vh] w-full max-w-2xl overflow-auto rounded-xl border border-white/10 bg-dialog p-5"
      :aria-labelledby="headingId" @dismiss="!busy && (open = false)">
      <form class="space-y-4" @submit.prevent="invoke">
        <h2 :id="headingId" class="text-lg font-semibold">{{ device.name }}</h2>
        <div class="field-label">{{ $t('action') }}
          <AppSelect :label="$t('action')" :options="choices" :model-value="operation" :disabled="busy" @update:model-value="select" />
        </div>
        <fieldset v-if="selected?.parameters?.length" :disabled="busy">
          <PluginFields v-model="inputs" :schema="selected.parameters" />
        </fieldset>
        <div class="flex flex-wrap gap-2">
          <button type="submit" class="device-action device-action-on" :disabled="busy || !selected">{{ busy ? $t('running2') : $t('run') }}</button>
          <button type="button" class="device-action" :disabled="busy" @click="open = false">{{ $t('close') }}</button>
        </div>
        <p v-if="message" role="alert" class="wrap-anywhere text-sm text-rose-300">{{ message }}</p>
        <section v-if="result" class="space-y-2 rounded-lg border border-white/10 p-3" aria-live="polite">
          <h3 class="text-sm font-semibold">{{ $t('latestManualResult') }}</h3>
          <p v-if="operation === '__read_state' && result.result === null" class="text-sm">{{ $t('noPluginReading') }}</p>
          <ResultValue v-else-if="result.result != null" :value="result.result" />
          <template v-else>
            <p class="text-sm">{{ $t('completed') }}</p>
            <ResultValue v-if="result.state.last_read_at != null" :value="result.state.ports || result.state.value" />
          </template>
        </section>
      </form>
    </AppModal>
  </div>
</template>
