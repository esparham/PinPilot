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
  helperInstallCommand?: string
}

const { t } = useI18n()
const { ask } = useAppConfirm()
const installing = ref(false)
const installed = ref(false)
const {
  pluginOptions: options, chosenDevice, name, busy, canSave, editingDeviceId, editingDevice,
  addDevice, checkFirmware, runningSetupAction, firmwareRequired, picoSettingsChanged, wirelessFirmware,
} = useHardwareEditorContext()
const info = ref<Discovery>()
const manage = ref(false)
const canManage = computed(() => !!info.value && info.value.adapter !== 'external' && info.value.helper !== false)
const syncEnv = ref(false)
const scanning = ref(false)
const helperCommandField = ref<HTMLTextAreaElement>()
const copyStatus = ref('')
const running = ref(false)
const events = ref<string[]>([])
const error = ref('')
const loopback = computed(() => /^(localhost|127\.|::1|0\.0\.0\.0)/i.test(options.value.broker || ''))
const diagnostics = ref(false)
const wirelessRun = ref(false)
const milestones = computed(() => diagnostics.value
  ? ['verify', 'reconnect', 'done']
  : wirelessRun.value ? ['wireless', 'wirelessDone'] : ['install', 'verify', 'reconnect', 'done'])
const progress = computed(() => {
  const stages = milestones.value
  const reached = Math.max(0, ...events.value.map(code => stages.indexOf(code) + 1))
  return Math.round(100 * reached / stages.length)
})
const lastEvent = computed(() => events.value.at(-1))
const completed = computed(() => lastEvent.value === 'done' || lastEvent.value === 'wirelessDone')
const portAvailable = computed(() => !!options.value.firmware_usb_path || info.value?.ports.length === 1)
const wirelessCandidate = computed(() => editingDevice.value?.options?.transport === 'mqtt' &&
  !picoSettingsChanged.value && !(canManage.value && manage.value) && !syncEnv.value)
const useWireless = computed(() => wirelessCandidate.value && wirelessFirmware.value === true)
const checkingWireless = computed(() => wirelessCandidate.value && wirelessFirmware.value === null && !info.value?.mock)
const setupBlocker = computed(() => {
  if (!name.value.trim()) return 'picoWizard.nameRequired'
  if (info.value?.mock) return 'picoWizard.mock'
  if (checkingWireless.value) return 'picoWizard.wirelessChecking'
  if (useWireless.value) return ''
  if (scanning.value) return 'picoWizard.scanning'
  if (!info.value) return 'picoWizard.scanRequired'
  if (info.value.bootsel && !info.value.ports.length) return 'picoWizard.bootselDetected'
  if (!info.value.ports.length || !portAvailable.value) return editingDeviceId.value ? 'picoWizard.wirelessUsbRequired' : 'picoWizard.usbRequired'
  if (loopback.value || !options.value.broker) return 'picoWizard.errors.lan'
  if (!options.value.wifi_ssid?.trim() || !options.value.username?.trim() || !options.value.board_id?.trim())
    return 'picoWizard.fieldsRequired'
  if (Number(options.value.port) !== 1883 || options.value.tls) return 'picoWizard.errors.transport'
  return ''
})
const fields = computed(() => chosenDevice.value?.options_schema ?? [])
const wifiNames = ['wifi_ssid', 'wifi_password']
const brokerNames = ['broker', 'username', 'password']
const boardFields = computed(() => fields.value.filter(field => field.name === 'board_id'))
const wifiFields = computed(() => fields.value.filter(field => wifiNames.includes(field.name)))
const brokerFields = computed(() => fields.value.filter(field => brokerNames.includes(field.name)))
const advancedFields = computed(() => fields.value.filter(field => !['transport', 'board_id', ...wifiNames, ...brokerNames].includes(field.name)))
async function updateWirelessly(id: string) {
  events.value.push('wireless')
  try {
    await $fetch(`/api/devices/${encodeURIComponent(id)}/actions`, {
      method: 'POST',
      body: { action: 'update_firmware_mqtt', parameters: {} },
      retry: 0,
    })
    events.value.push('wirelessDone')
  } catch (e) {
    error.value = apiErrorMessage(e, t('actionFailed'))
  }
}

const firmwareAction = computed(() => chosenDevice.value?.setup_help?.actions?.find(action => action.name === 'install_firmware'))
const detectedPorts = computed(() => info.value?.ports ?? [])
const usbOptions = computed(() => {
  const saved = options.value.firmware_usb_path
  const ports = saved && !detectedPorts.value.includes(saved) ? [saved, ...detectedPorts.value] : detectedPorts.value
  return [
    { value: '', label: t('picoWizard.port') },
    ...ports.map(port => ({ value: port, label: port })),
  ]
})

async function scan() {
  scanning.value = true
  error.value = ''
  copyStatus.value = ''
  try {
    const data = await $fetch<Discovery>('/api/pico-mqtt', { timeout: 25000, retry: 0 })
    info.value = data
    if (!options.value.firmware_usb_path && data.ports.length === 1)
      options.value.firmware_usb_path = data.ports[0]
    if ((!options.value.broker || loopback.value) && data.host)
      options.value.broker = data.host
  } catch (e) {
    error.value = apiErrorMessage(e, t('actionFailed'))
  } finally {
    scanning.value = false
  }
}

async function rescan() {
  await Promise.all([scan(), checkFirmware()])
}

async function copyHelperCommand() {
  const field = helperCommandField.value
  if (!field) return
  try {
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(field.value)
      copyStatus.value = t('picoWizard.commandCopied')
      return
    }
  } catch {
    // The local dashboard may run over HTTP or lack clipboard permission.
  }
  field.focus()
  field.select()
  copyStatus.value = document.execCommand?.('copy')
    ? t('picoWizard.commandCopied')
    : t('picoWizard.copyManually')
}

async function installBroker() {
  const title = t('picoWizard.installBroker')
  if (!await ask({ title, action: title, description: t('picoWizard.confirmInstall') })) return
  busy.value = installing.value = true
  installed.value = false
  error.value = ''
  try {
    const result = await $fetch<{ ready: boolean }>('/api/pico-mqtt/install-broker', { method: 'POST', timeout: 905000 })
    await scan()
    installed.value = result.ready && !!info.value?.helper
    if (installed.value) manage.value = true
    else error.value = t('picoWizard.installFailed')
  } catch {
    error.value = t('picoWizard.installFailed')
  } finally {
    busy.value = installing.value = false
  }
}

async function stream(id: string) {
  const params = new URLSearchParams({
    diagnostics: String(diagnostics.value),
    manage: String(canManage.value && manage.value),
    env: String(syncEnv.value),
  })
  const controller = new AbortController()
  let timeout = setTimeout(() => controller.abort(), 45000)
  try {
    const response = await fetch(`/api/devices/${encodeURIComponent(id)}/pico-mqtt?${params}`, {
      method: 'POST',
      signal: controller.signal,
    })
    if (!response.ok || !response.body) {
      const data = await response.json().catch(() => null)
      error.value = typeof data?.detail === 'string' ? data.detail : t('actionFailed')
      return
    }
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let pending = ''
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      clearTimeout(timeout)
      timeout = setTimeout(() => controller.abort(), 45000)
      const lines = (pending + value).split('\n')
      pending = lines.pop() || ''
      for (const code of lines) {
        if (!code) continue
        if (code.startsWith('error:')) {
          error.value = t('picoWizard.errors.' + code.slice(6))
          return
        }
        events.value.push(code)
        if (code === 'done') return
      }
    }
    error.value = t('picoWizard.errors.interrupted')
  } catch {
    error.value = t('picoWizard.errors.interrupted')
  } finally {
    clearTimeout(timeout)
    controller.abort()
  }
}

async function run(check: boolean) {
  if (!check && canManage.value && manage.value) {
    const title = t('picoWizard.createAccount')
    if (!await ask({
      title,
      action: title,
      description: t('picoWizard.confirmManage', { username: options.value.username }),
    })) return
  }
  diagnostics.value = check
  wirelessRun.value = !check && useWireless.value
  events.value = []
  error.value = ''
  running.value = true
  if (!check) {
    try {
      await addDevice(undefined, wirelessRun.value ? updateWirelessly : stream)
    } finally {
      running.value = false
    }
    return
  }
  busy.value = true
  try {
    await stream(editingDeviceId.value!)
    await checkFirmware()
  } catch (e) {
    error.value = apiErrorMessage(e, t('actionFailed'))
  } finally {
    busy.value = false
    running.value = false
  }
}

onMounted(scan)
</script>

<template>
  <section class="@container space-y-4 rounded-xl border border-emerald-300/30 p-4 text-sm text-slate-200" aria-labelledby="pico-mqtt-title">
    <h3 id="pico-mqtt-title" class="text-base font-bold text-emerald-200">{{ t('picoWizard.title') }}</h3>
    <ol class="list-decimal space-y-5 pl-5 marker:font-bold marker:text-emerald-200">
      <li class="space-y-3 pl-1">
        <h4 class="font-semibold">{{ t('picoWizard.connectStep') }}</h4>
        <p>{{ t(useWireless ? 'picoWizard.wirelessConnectHint' : 'picoWizard.connectHint') }}</p>
        <div class="flex flex-wrap items-center gap-3">
          <AppSelect
            v-model="options.firmware_usb_path"
            class="pico-usb-select min-w-0 flex-1 basis-44"
            :label="t('picoWizard.port')"
            :options="usbOptions"
            :disabled="busy || scanning"
          />
          <button type="button" class="rounded-md border border-white/20 px-3 py-2 font-semibold disabled:opacity-40"
            :disabled="busy || scanning" @click="rescan">{{ t(scanning ? 'picoWizard.scanning' : 'picoWizard.scan') }}</button>
        </div>
        <p v-if="info && !detectedPorts.length && !info.mock && !scanning && !info.bootsel && !useWireless && !checkingWireless" class="text-amber-200">
          {{ t('picoWizard.noUsb') }}
        </p>
        <p v-if="info?.bootsel" class="text-amber-200">{{ t('picoWizard.bootselDetected') }}</p>
        <details :open="info?.bootsel || undefined" class="rounded-lg border border-white/10 p-3">
          <summary class="cursor-pointer font-semibold">{{ t('picoWizard.microPython') }}</summary>
          <p class="mt-2">{{ t('picoWizard.microPythonHint') }}</p>
          <div class="mt-2 flex flex-wrap gap-3 text-emerald-200">
            <a class="underline" href="https://micropython.org/download/RPI_PICO_W/" target="_blank" rel="noopener noreferrer">Pico W</a>
            <a class="underline" href="https://micropython.org/download/RPI_PICO2_W/" target="_blank" rel="noopener noreferrer">Pico 2 W</a>
          </div>
        </details>
        <fieldset :disabled="busy">
          <PluginFields v-model="options" :schema="boardFields" />
        </fieldset>
      </li>

      <li class="space-y-3 border-t border-white/10 pl-1 pt-4">
        <h4 class="font-semibold">{{ t('picoWizard.networkStep') }}</h4>
        <div class="grid gap-3 @xl:grid-cols-2">
          <div class="min-w-0 space-y-3 rounded-lg bg-inset/60 p-3">
            <h5 class="font-semibold">{{ t('picoWizard.wifiSettings') }}</h5>
            <p class="text-slate-300">{{ t('picoWizard.wifiHint') }}</p>
            <fieldset :disabled="busy">
              <PluginFields v-model="options" :schema="wifiFields" :configured-secrets="editingDevice?.configured_secret_options" />
            </fieldset>
          </div>
          <div class="min-w-0 space-y-3 rounded-lg bg-inset/60 p-3">
            <h5 class="font-semibold">{{ t('picoWizard.brokerSettings') }}</h5>
            <p class="text-slate-300">{{ t('picoWizard.credentialsHint') }}</p>
            <fieldset :disabled="busy">
              <PluginFields v-model="options" :schema="brokerFields" :configured-secrets="editingDevice?.configured_secret_options" />
            </fieldset>
          </div>
        </div>
        <label v-if="canManage" class="flex items-start gap-2">
          <input v-model="manage" class="mt-1" type="checkbox" :disabled="busy || scanning">
          <span>{{ t('picoWizard.manage') }}</span>
        </label>
        <details v-if="info && (!canManage || installed || info.firewall === false || info.native)" class="rounded-lg border border-white/10 p-3">
          <summary class="cursor-pointer font-semibold">{{ t('picoWizard.brokerHelp') }}</summary>
          <div class="mt-3 space-y-3">
            <p v-if="!canManage">{{ t('picoWizard.existingBroker') }}</p>
            <p v-if="info.adapter === 'external'">{{ t('picoWizard.container') }}</p>
            <p v-if="info.firewall === false">{{ t('picoWizard.firewall') }}</p>
            <p v-if="info.native">{{ info.native }}</p>
            <button v-if="info.canInstall" type="button"
              class="rounded-lg border border-emerald-300/50 px-3 py-2 font-semibold text-emerald-200 disabled:opacity-40"
              :disabled="busy || scanning || info.mock" @click="installBroker">
              {{ t(installing ? 'picoWizard.installing' : 'picoWizard.installBroker') }}
            </button>
            <p v-else-if="installed" role="status" class="text-emerald-200">{{ t('picoWizard.installed') }}</p>
            <div v-if="info.helperInstallCommand && !info.mock && !canManage" class="space-y-2">
              <label for="pico-helper-command" class="block font-semibold">{{ t('picoWizard.enableHelper') }}</label>
              <p>{{ t('picoWizard.enableHelperHint') }}</p>
              <textarea id="pico-helper-command" ref="helperCommandField" :value="info.helperInstallCommand" readonly rows="2"
                spellcheck="false" class="block w-full resize-y rounded-md bg-dialog p-2 font-mono text-xs leading-5" />
              <div class="flex flex-wrap items-center gap-3">
                <button type="button" class="rounded-md border border-white/20 px-3 py-1.5 font-semibold" @click="copyHelperCommand">
                  {{ t('picoWizard.copyCommand') }}
                </button>
                <span role="status">{{ copyStatus }}</span>
              </div>
            </div>
          </div>
        </details>
      </li>

      <li class="space-y-3 border-t border-white/10 pl-1 pt-4">
        <h4 class="font-semibold">{{ t('picoWizard.setupStep') }}</h4>
        <p v-if="!checkingWireless">{{ t((running ? wirelessRun : useWireless) ? 'picoWizard.wirelessNotice' : 'picoWizard.notice') }}</p>
        <div>
          <button v-if="info?.mock" type="button" class="rounded-lg bg-emerald-300 px-4 py-2 font-bold text-slate-950 disabled:opacity-40"
            :disabled="!canSave" @click="addDevice()">
            {{ t(editingDeviceId ? 'saveChanges' : 'addComponent') }}
          </button>
          <button v-else type="button" class="rounded-lg bg-emerald-300 px-4 py-2 font-bold text-slate-950 disabled:opacity-40"
            :disabled="!canSave || !!setupBlocker" @click="run(false)">
            {{ t(running && !diagnostics ? 'picoWizard.settingUp' : 'picoWizard.start') }}
          </button>
        </div>
        <p v-if="setupBlocker && !running" class="text-amber-200">{{ t(setupBlocker) }}</p>
        <div v-if="running || events.length" class="space-y-2 rounded-lg border p-3"
          :class="completed ? 'border-emerald-300/40 bg-emerald-300/10' : 'border-white/10 bg-inset/60'">
          <div class="flex items-center justify-between gap-3">
            <p id="pico-progress-label" role="status" class="font-semibold" :class="{ 'text-emerald-200': completed }">
              {{ lastEvent ? t('picoWizard.events.' + lastEvent) : t(diagnostics ? 'picoWizard.checking' : 'picoWizard.saving') }}
            </p>
            <span class="tabular-nums text-slate-300">{{ progress }}%</span>
          </div>
          <AppProgress aria-labelledby="pico-progress-label" :value="progress" />
          <p v-if="events.includes('restart')">{{ t('picoWizard.events.restart') }}</p>
          <details v-if="events.length > 1">
            <summary class="cursor-pointer text-slate-300">{{ t('picoWizard.activity') }}</summary>
            <ul class="mt-2 list-disc space-y-1 pl-5 text-slate-300">
              <li v-for="(code, index) in events" :key="index">{{ t('picoWizard.events.' + code) }}</li>
            </ul>
          </details>
        </div>
        <p v-if="error" role="alert" class="rounded-lg border border-rose-400/30 bg-rose-400/10 p-3 text-rose-200">{{ error }}</p>
      </li>
    </ol>

    <details class="rounded-lg border border-white/10 p-3">
      <summary class="cursor-pointer font-semibold">{{ t('picoWizard.advanced') }}</summary>
      <div class="mt-3 space-y-3">
        <fieldset :disabled="busy">
          <PluginFields v-model="options" :schema="advancedFields" :configured-secrets="editingDevice?.configured_secret_options" />
        </fieldset>
        <label class="flex items-start gap-2">
          <input v-model="syncEnv" type="checkbox" class="mt-1" :disabled="busy">
          <span>{{ t('picoWizard.env') }}</span>
        </label>
        <div class="flex flex-wrap gap-3">
          <button v-if="editingDeviceId && !firmwareRequired && !info?.mock" type="button" class="underline disabled:opacity-40"
            :disabled="!canSave" @click="addDevice()">
            {{ t('picoWizard.saveOnly') }}
          </button>
          <button v-if="editingDeviceId" type="button" class="underline disabled:opacity-40"
            :disabled="busy || scanning || !info || info.mock || !portAvailable" @click="run(true)">
            {{ t('picoWizard.check') }}
          </button>
          <button v-if="firmwareAction" type="button" class="underline disabled:opacity-40"
            :disabled="!canSave" @click="addDevice(firmwareAction)">
            {{ t(runningSetupAction ? 'running2' : 'picoWizard.manualFirmware') }}
          </button>
        </div>
        <p v-if="editingDeviceId" class="text-slate-300">{{ t('picoWizard.diagnosticsHint') }}</p>
      </div>
    </details>
  </section>
</template>

<style scoped>
.pico-usb-select :deep(.app-select-value) {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pico-usb-select :deep(.app-select-option > span:first-child) {
  min-width: 0;
  overflow-wrap: anywhere;
}

.pico-usb-select :deep(.app-select-check) {
  flex-shrink: 0;
}
</style>
