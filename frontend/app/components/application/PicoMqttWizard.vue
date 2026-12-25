<script setup lang="ts">
import { apiErrorMessage } from '~/utils/errorHelp'

type Discovery = {
  os: string
  adapter: string
  ports: string[]
  host: string
  mock: boolean
  bootsel: boolean
  firewall?: boolean
  native?: string
  helper?: boolean
  canInstall?: boolean
}

const { t } = useI18n()
const { ask } = useAppConfirm()
const installing = ref(false)
const installed = ref(false)
const { pluginOptions: options, busy, canSave, editingDeviceId, addDevice, checkFirmware } = useHardwareEditorContext()
const info = ref<Discovery>()
const manage = ref(true)
const syncEnv = ref(false)
const scanning = ref(false)
const events = ref<string[]>([])
const error = ref('')
const loopback = computed(() => /^(localhost|127\.|::1|0\.0\.0\.0)/i.test(options.value.broker || ''))
const steps = ['preflight', 'install', 'broker', 'sync', 'verify']
const diagnostics = ref(false)
const stages = computed(() => diagnostics.value ? ['preflight', 'verify'] : steps)

async function scan() {
  scanning.value = true
  error.value = ''
  try {
    const data = await $fetch<Discovery>('/api/pico-mqtt')
    info.value = data
    if (!options.value.firmware_usb_path && data.ports.length === 1)
      options.value.firmware_usb_path = data.ports[0]
    if ((!options.value.broker || loopback.value) && data.host)
      options.value.broker = data.host
    if (data.adapter === 'external') manage.value = false
  } catch (e) {
    error.value = apiErrorMessage(e, t('actionFailed'))
  } finally {
    scanning.value = false
  }
}

async function installBroker() {
  const title = t('picoWizard.installBroker')
  if (!await ask({ title, action: title, description: t('picoWizard.confirmInstall') })) return
  busy.value = installing.value = true
  installed.value = false
  error.value = ''
  try {
    const result = await $fetch<{ ready: boolean }>('/api/pico-mqtt/install-broker', { method: 'POST' })
    await scan()
    installed.value = result.ready && !!info.value?.helper
    if (!installed.value) error.value = t('picoWizard.installFailed')
  } catch {
    error.value = t('picoWizard.installFailed')
  } finally {
    busy.value = installing.value = false
  }
}

async function stream(id: string) {
  const params = new URLSearchParams({
    diagnostics: String(diagnostics.value),
    manage: String(manage.value),
    env: String(syncEnv.value),
  })
  const response = await fetch(`/api/devices/${encodeURIComponent(id)}/pico-mqtt?${params}`, { method: 'POST' })
  if (!response.ok || !response.body) {
    error.value = (await response.json()).detail || t('actionFailed')
    return
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
  let pending = ''
  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    const lines = (pending + value).split('\n')
    pending = lines.pop() || ''
    for (const code of lines) {
      if (code.startsWith('error:')) {
        const key = code.slice(6)
        error.value = key + ' — ' + t('picoWizard.errors.' + key)
      } else events.value.push(code)
    }
  }
  if (!error.value && !events.value.includes('done')) error.value = t('actionFailed')
}

async function run(check: boolean) {
  diagnostics.value = check
  events.value = []
  error.value = ''
  if (!check) return addDevice(undefined, stream)
  busy.value = true
  try {
    await stream(editingDeviceId.value!)
    await checkFirmware()
  } catch (e) {
    error.value = apiErrorMessage(e, t('actionFailed'))
  } finally {
    busy.value = false
  }
}

onMounted(scan)
</script>

<template>
  <section class="space-y-3 rounded-xl border border-emerald-300/30 p-4 text-sm text-slate-200">
    <h3 class="font-bold text-emerald-200">{{ t('picoWizard.title') }}</h3>
    <div class="flex flex-wrap items-center gap-2">
      <span>{{ info?.os }} · {{ info?.adapter }} · {{ info?.host }}</span>
      <select v-model="options.firmware_usb_path" class="max-w-full rounded-lg bg-dialog p-2" :disabled="busy" :aria-label="t('picoWizard.port')">
        <option value="">{{ t('picoWizard.port') }}</option>
        <option v-for="port in info?.ports" :key="port">{{ port }}</option>
      </select>
      <button type="button" class="underline" :disabled="busy || scanning" @click="scan">{{ t('picoWizard.scan') }}</button>
    </div>
    <p>{{ t('picoWizard.hint') }}</p>
    <p v-if="info?.mock" class="text-amber-200">{{ t('picoWizard.mock') }}</p>
    <p v-if="info?.bootsel" class="text-amber-200">{{ t('picoWizard.errors.uf2') }}</p>
    <p v-if="info?.firewall === false" class="text-amber-200">{{ t('picoWizard.firewall') }}</p>
    <p v-if="info?.native">{{ info.native }}</p>
    <p v-if="loopback || !options.broker" class="text-amber-200">{{ t('picoWizard.errors.lan') }}</p>
    <p v-if="/5[ _-]?g/i.test(options.wifi_ssid)" class="text-amber-200">{{ t('picoWizard.errors.ssid') }}</p>
    <p v-if="info?.adapter === 'external'">{{ t('picoWizard.container') }}</p>
    <label v-else class="block"><input v-model="manage" type="checkbox" :disabled="busy"> {{ t('picoWizard.manage') }}</label>
    <button v-if="manage && info?.canInstall" type="button"
      class="rounded-lg border border-emerald-300/50 px-3 py-2 font-semibold text-emerald-200 disabled:opacity-40"
      :disabled="busy || scanning || info.mock" @click="installBroker">
      {{ t(installing ? 'picoWizard.installing' : 'picoWizard.installBroker') }}
    </button>
    <p v-else-if="installed" role="status" class="text-emerald-200">{{ t('picoWizard.installed') }}</p>
    <p v-else-if="manage && info?.helper === false" class="text-amber-200">{{ t('picoWizard.errors.helper') }}</p>
    <label class="block"><input v-model="syncEnv" type="checkbox" :disabled="busy"> {{ t('picoWizard.env') }}</label>
    <p>{{ t('picoWizard.notice') }}</p>
    <div class="flex flex-wrap gap-3">
      <button type="button" class="rounded-lg bg-emerald-300 px-3 py-2 font-bold text-slate-950 disabled:opacity-40"
        :disabled="!canSave || !info || info.mock || scanning || loopback || (manage && info.helper === false)" @click="run(false)">
        {{ t('picoWizard.start') }}
      </button>
      <button type="button" class="underline disabled:opacity-40" :disabled="busy || !editingDeviceId || !info || info.mock" @click="run(true)">
        {{ t('picoWizard.check') }}
      </button>
    </div>
    <progress v-if="events.length" class="w-full" :max="stages.length" :value="stages.filter(s => events.includes(s)).length" />
    <ol role="log">
      <li v-for="code in events" :key="code">{{ t('picoWizard.events.' + code) }}</li>
    </ol>
    <p v-if="error" role="alert" class="text-rose-200">{{ error }}</p>
  </section>
</template>
