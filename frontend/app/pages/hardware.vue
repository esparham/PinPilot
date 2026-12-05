<script setup lang="ts">
import { deviceNameTaken, usePinpilot, statusText, rgbHex, usesDataSourcesPage, exportedDevicePorts, type Device } from '~/composables/usePinpilot'

const { t } = useI18n()

const store = usePinpilot()
const route = useRoute()

const deviceKinds = computed(() => store.board?.devices || [])
const rgbPinChannels = ['red', 'green', 'blue'] as const
function pinButtonLabel(bcm: number) {
  const index = selectedPins.value.indexOf(bcm)
  if (kind.value === 'rgb_led') {
    const channel = rgbPinChannels[index]
    return channel ? `${t(channel)} · GPIO ${bcm}` : `GPIO ${bcm}`
  }
  const role = requiredPinRoles.value[index >= 0 ? index : selectedPins.value.length]
  if (!role) return `GPIO ${bcm}`
  const label = role === 'software_pwm' ? 'PWM' : role.replace(/^(i2c|spi)_/, '').toUpperCase()
  return `${label} · GPIO ${bcm}`
}
function usedBy(bcm: number | null) { return devices.value.find((device: Device) => bcm !== null && (device.pins || [device.pin]).includes(bcm)) }
const devices = computed(() => store.devices.filter(device => !usesDataSourcesPage(device, store.board)))
const connected = toRef(store, 'connected')
const gpioMode = toRef(store, 'gpioMode')
const error = toRef(store, 'error')
const kind = ref('led')
const name = ref('')
const pinText = ref('')
const optionsText = ref('{}')
const pluginOptions = ref<Record<string, any>>({})
const deviceModalOpen = ref(false)
const editingDeviceId = ref<string | null>(null)
const transactionRegister = ref(0)
const transactionValue = ref(0)
const transactionOutput = ref<Record<string, string>>({})
const pendingRgb = ref<Record<string, string>>({})
const busy = ref(false)
const flash = ref('')
const pluginFile = ref<File | null>(null)
const validPanel = ref(true)
const pluginDrafts = ref<Record<string, { schema: string; constraints: string; events: string; actions: string; outputs: string; pollInterval: string }>>({})
const deviceActionValues = ref<Record<string, any>>({})
const pluginSearch = ref('')
const filteredPlugins = computed(() => {
  const query = pluginSearch.value.trim().toLowerCase()
  if (!query) return store.plugins
  return store.plugins.filter((plugin: any) => [plugin.name, plugin.plugin_id, plugin.file, plugin.version, ...(plugin.devices || []).flatMap((device: any) => [device.name, device.kind, device.description, device.interface, device.direction, ...(device.pin_roles || [])])].some(value => String(value || '').toLowerCase().includes(query)))
})
// Panels below the board are selected by declared actions, not by device kind,
// so a third-party motor or display plugin gets them without a frontend edit.
const DIRECTIONAL_ACTIONS = ['forward', 'backward', 'reverse']
const directionalDevices = computed(() => devices.value.filter(device =>
  (device.definition?.protocol !== 2 || device.definition?.bundled) && DIRECTIONAL_ACTIONS.every(name => (definitionFor(device)?.actions || []).some((spec: any) => spec.name === name))))
function definitionFor(device: Device | undefined) { return device ? device.definition || deviceKinds.value.find((item: any) => item.kind === device.kind) : undefined }
const directionOptions = computed(() => [{ value: 'outbound', label: t('outboundSendEvents') }, { value: 'inbound', label: t('inboundControlOutput') }])
const boardModelOptions = computed(() => store.board?.models.map(model => ({ value: model.model, label: model.name })) || [])
const componentTypes = computed(() => deviceKinds.value.filter(device => !usesDataSourcesPage(device)))
const { search: deviceSearch, matches: matchingDevices } = usePluginSearch(componentTypes)
const deviceTypeOptions = computed(() => componentTypes.value.map(device => ({ value: device.kind, label: device.name })))
const matchingDeviceOptions = computed(() => matchingDevices.value.map(device => ({ value: device.kind, label: device.name })))
const gpioDevices = computed(() => devices.value.filter(device => (device.pins || []).length > 0))
const headerPins = computed(() => store.board?.pins || [])
const wireColors = ['#ff6b6b', '#ffd166', '#06d6a0', '#4cc9f0', '#b197fc', '#f78c6b', '#a3e635', '#f472b6']
const boardRows = computed(() => Math.ceil(headerPins.value.length / 2))
const chosenDevice = computed(() => store.board?.devices.find(device => device.kind === kind.value))
const selectedPins = computed(() => pinText.value.split(',').map(value => value.trim()).filter(Boolean).map(Number).filter(Number.isInteger))
const pinsCount = computed(() => selectedPins.value.length)
const editingDevice = computed(() => devices.value.find(device => device.id === editingDeviceId.value))
const requiredPinRoles = computed(() => chosenDevice.value?.pin_roles || [])
const softwarePwmUnavailable = computed(() => requiredPinRoles.value.includes('software_pwm')
  && !headerPins.value.some(pin => pin.functions.includes('software_pwm')))
const pinSelectionHint = computed(() => {
  if (softwarePwmUnavailable.value) return t('softwarePwmUnavailable')
  if (kind.value === 'led' && selectedPins.value.some(pin => pin === 2 || pin === 3)) return t('ledFixedPullUp')
  if (kind.value === 'rgb_led') return t('selectRgbPinsInOrder')
  return requiredPinRoles.value.length ? t('pinsAreFilteredBySignalRoleAnd') : t('chooseAvailablePins', chosenDevice.value?.pins ?? 1)
})
function pinAvailable(bcm: number) {
  const owners = store.devices.filter(device => device.id !== editingDeviceId.value && device.pins?.includes(bcm))
  if (owners.length === 0) return true
  const selected = chosenDevice.value
  return selected?.bundled && selected.interface === 'i2c'
    && owners.every(device => definitionFor(device)?.bundled && definitionFor(device)?.interface === 'i2c')
}
const selectablePins = computed(() => headerPins.value.filter(pin => {
  if (pin.kind !== 'gpio' || pin.reserved || pin.bcm === null) return false
  if (selectedPins.value.includes(pin.bcm)) return true
  if (!pinAvailable(pin.bcm)) return false
  const role = requiredPinRoles.value[selectedPins.value.length]
  const fixed = chosenDevice.value?.pin_constraints?.fixed_bcm
  if (fixed && pin.bcm !== fixed[selectedPins.value.length]) return false
  return requiredPinRoles.value.length ? Boolean(role && (role === 'digital' || pin.functions.includes(role))) : true
}))

watch(() => store.plugins, (plugins: any[]) => {
  const next: Record<string, { schema: string; constraints: string }> = {}
  for (const plugin of plugins || []) for (const device of plugin.devices || []) {
    const key = `${plugin.plugin_id}:${device.kind}`
    next[key] = pluginDrafts.value[key] || { schema: JSON.stringify(device.options_schema || [], null, 2), constraints: JSON.stringify(device.pin_constraints || {}, null, 2), events: JSON.stringify(device.events || [], null, 2), actions: JSON.stringify(device.actions || [], null, 2), outputs: JSON.stringify(device.outputs || [], null, 2), pollInterval: String(device.poll_interval_ms || 2000) }
  }
  pluginDrafts.value = next
}, { immediate: true, deep: true })

function pluginDraft(plugin: any, device: any) { return pluginDrafts.value[`${plugin.plugin_id}:${device.kind}`] }
async function savePluginMetadata(plugin: any, device: any) {
  const draft = pluginDraft(plugin, device)
  await run(async () => {
    let options_schema: any, pin_constraints: any, events: any, actions: any, outputs: any
    try { options_schema = JSON.parse(draft.schema); pin_constraints = JSON.parse(draft.constraints); events = JSON.parse(draft.events); actions = JSON.parse(draft.actions); outputs = JSON.parse(draft.outputs) }
    catch { throw new Error(t('metadataFieldsMustContainValidJson')) }
    await store.updatePluginMetadata(plugin.plugin_id, device.kind, { options_schema, pin_constraints, events, actions, outputs, poll_interval_ms: Number(draft.pollInterval) })
    flash.value = t('deviceMetadataSaved'); setTimeout(() => flash.value = '', 3000)
  })
}
async function resetPluginMetadata(plugin: any, device: any) {
  await run(async () => { await store.resetPluginMetadata(plugin.plugin_id, device.kind); flash.value = t('metadataRestoredToThePluginDefaults'); setTimeout(() => flash.value = '', 3000) })
}

watch(kind, () => { validPanel.value = true })

const duplicateName = computed(() => deviceNameTaken(store.devices, name.value, editingDeviceId.value))

async function addDevice() {
  if (!validPanel.value || duplicateName.value || !name.value.trim() || pinsCount.value !== chosenDevice.value?.pins) return
  await run(async () => {
    let options: object
    try { options = { ...JSON.parse(optionsText.value), ...pluginOptions.value } } catch { throw new Error(t('advancedOptionsMustBeValidJson')) }
    const payload = { name: name.value.trim(), kind: kind.value, ...(chosenDevice.value?.pins === 0 ? {} : pinsCount.value === 1 ? { pin: selectedPins.value[0] } : { pins: selectedPins.value }), options }
    if (editingDeviceId.value) await store.updateDevice(editingDeviceId.value, payload)
    else await store.createDevice(payload)
    closeDeviceModal()
  })
}
function deviceActions(device: Device) { return definitionFor(device)?.actions || [] }
function rgbHueActions(device: Device) {
  return deviceActions(device).filter(action => action.name === 'hue_up' || action.name === 'hue_down')
}
/**
 * Which control a device gets, decided by the actions it declares.
 *
 * This used to be two hardcoded lists of device kinds, so a third-party GPIO
 * plugin got no control at all and a new built-in needed a frontend edit. A
 * plugin that declares on/off/toggle gets a toggle, one that declares
 * set_brightness gets a slider, one that declares set_color gets a colour picker,
 * and anything else falls through to the generic parameter form.
 */
function hasAction(device: Device, ...names: string[]) {
  const declared = deviceActions(device).map((spec: any) => spec.name)
  return names.some(name => declared.includes(name))
}
function controlFor(device: Device): 'toggle' | 'brightness' | 'color' | 'range' | 'button' | 'generic' {
  if (device.definition?.protocol === 2 && !device.definition?.bundled) return 'generic'
  if (hasAction(device, 'on', 'off', 'toggle')) return 'toggle'
  if (hasAction(device, 'set_brightness')) return 'brightness'
  if (hasAction(device, 'set_color')) return 'color'
  if (hasAction(device, 'set_position') || hasAction(device, 'set_value')) return 'range'
  // A device with no actions but a value is a read-only input: a button, a
  // motion sensor. It gets a press-to-simulate control in mock mode.
  if (!deviceActions(device).length && definitionFor(device)?.direction === 'input') return 'button'
  return 'generic'
}
/** The action and parameter a range control drives, using the plugin's own bounds. */
function rangeSpec(device: Device) {
  const name = hasAction(device, 'set_position') ? 'set_position' : 'set_value'
  const parameter = actionParameter(device, name, name === 'set_position' ? 'position' : 'value')
  return {
    action: name,
    parameter: parameter?.name ?? 'value',
    min: parameter?.min ?? -1,
    max: parameter?.max ?? 1,
    step: parameter?.step ?? 0.1,
  }
}
function setRange(device: Device, value: number) {
  const spec = rangeSpec(device)
  void run(() => store.executeAction(device, spec.action, { [spec.parameter]: value }))
}
/** The declared parameter of an action, so a slider uses the plugin's own bounds. */
function actionParameter(device: Device, actionName: string, parameterName: string) {
  const spec = deviceActions(device).find((item: any) => item.name === actionName)
  return (spec?.parameters || []).find((item: any) => item.name === parameterName)
}
function brightnessBounds(device: Device) {
  const parameter = actionParameter(device, 'set_brightness', 'brightness')
  return { min: parameter?.min ?? 0, max: parameter?.max ?? 1, step: parameter?.step ?? 0.05 }
}
function setBrightness(device: Device, value: number) {
  void run(() => store.executeAction(device, 'set_brightness', { brightness: value }))
}
function deviceFormActions(device: Device) {
  if (device.definition?.protocol === 2 && !device.definition?.bundled) return []
  const actions = deviceActions(device)
  return controlFor(device) === 'generic' ? actions : actions.filter(action => action.name === 'write_text')
}
/** The directional commands a plugin actually declares, in declaration order. */
function directionalCommandNames(device: Device) {
  const declared = deviceActions(device).map((spec: any) => spec.name)
  const ordered = ['forward', 'backward', 'reverse', 'left', 'right', 'stop']
  return ordered.filter(name => declared.includes(name))
}
function actionValueKey(device: Device, actionSpec: any, parameter: any) { return `${device.id}:${actionSpec.name}:${parameter.name}` }
function invokeDeviceAction(device: Device, actionSpec: any) {
  const parameters = Object.fromEntries((actionSpec.parameters || []).map((parameter: any) => [parameter.name, deviceActionValues.value[actionValueKey(device, actionSpec, parameter)] ?? parameter.default]))
  void run(() => store.executeAction(device, actionSpec.name, parameters))
}
function choosePluginFile(event: Event) {
  pluginFile.value = (event.target as HTMLInputElement).files?.[0] || null
}
async function installPlugin() {
  const selected = pluginFile.value
  if (!selected) return
  await run(async () => {
    await store.installPlugin(selected.name, await selected.text())
    pluginFile.value = null
  })
}
function uninstallPlugin(plugin: any) {
  void run(() => store.removePlugin(plugin.plugin_id))
}
async function run(task: () => Promise<unknown>) {
  busy.value = true; flash.value = ''
  try { await task(); flash.value = t('saved') }
  catch (e: any) { flash.value = e?.data?.detail || e?.message || t('actionFailed') }
  finally { busy.value = false; setTimeout(() => flash.value = '', 3500) }
}
function selectPin(bcm: number) {
  if (!pinAvailable(bcm)) return
  const selected = [...selectedPins.value]
  if (selected.includes(bcm)) { pinText.value = selected.slice(0, selected.indexOf(bcm)).join(', '); return }
  const required = chosenDevice.value?.pins || 1
  if (selected.length >= required) return
  const role = requiredPinRoles.value[selected.length]
  const pinInfo = headerPins.value.find(pin => pin.bcm === bcm)
  if (role && role !== 'digital' && !pinInfo?.functions.includes(role)) return
  selected.push(bcm)
  pinText.value = selected.join(', ')
}
function openPin(bcm: number) {
  const assigned = usedBy(bcm)
  if (assigned) { openEdit(assigned); return }
  editingDeviceId.value = null
  if (!chosenDevice.value?.pins || usesDataSourcesPage(chosenDevice.value)) {
    kind.value = componentTypes.value.find(component => component.pins > 0)?.kind || 'led'
  }
  name.value = ''; optionsText.value = '{}'
  pluginOptions.value = defaultsFor(kind.value)
  const info = headerPins.value.find(pin => pin.bcm === bcm)
  const role = requiredPinRoles.value[0]
  pinText.value = !role || info?.functions.includes(role) ? String(bcm) : ''
  deviceModalOpen.value = true
}
function openEdit(device: Device) {
  editingDeviceId.value = device.id; kind.value = device.kind; name.value = device.name
  pinText.value = (device.pins || [device.pin]).join(', ')
  const details = (device as any).options || {}
  pluginOptions.value = defaultsFor(kind.value, details)
  optionsText.value = JSON.stringify(Object.fromEntries(Object.entries(details).filter(([key]) => !(chosenDevice.value?.options_schema || []).some(field => field.name === key))), null, 2); deviceModalOpen.value = true
}
function closeDeviceModal() { deviceModalOpen.value = false; deviceSearch.value = ''; editingDeviceId.value = null; name.value = ''; pinText.value = ''; optionsText.value = '{}'; pluginOptions.value = {} }
function defaultsFor(deviceKind: string, current: Record<string, any> = {}) {
  const spec = deviceKinds.value.find(device => device.kind === deviceKind)
  return Object.fromEntries((spec?.options_schema || []).map((field: any) => [field.name, current[field.name] ?? field.default]))
}
function changeDeviceKind(next: string) { kind.value = next; pinText.value = ''; pluginOptions.value = defaultsFor(next) }
watch([() => route.query.add, componentTypes], ([requested, types]) => {
  if (typeof requested !== 'string' || !types.some(item => item.kind === requested)) return
  if (deviceModalOpen.value) return
  closeDeviceModal()
  changeDeviceKind(requested)
  deviceModalOpen.value = true
  void navigateTo({ path: '/hardware', replace: true })
}, { immediate: true })
function pinTitle(pin: { physical: number; bcm: number | null; label: string; functions: string[] }) {
  const assigned = usedBy(pin.bcm)?.name
  const reserved = pin.bcm === 0 || pin.bcm === 1
  return `Physical ${pin.physical} · ${pin.label}${pin.bcm !== null ? ` · BCM GPIO ${pin.bcm}` : ''}${reserved ? t('reservedForHatIdentificationEeprom') : ''}${assigned ? t('assignedToValue', [assigned]) : ''}${pin.functions.length ? ` · ${pin.functions.join(', ')}` : ''}`
}
function pinAt(physical: number) { return headerPins.value.find(pin => pin.physical === physical) }
function pinRowY(row: number) { return 132 + row * (boardRows.value > 13 ? 27 : 40) }
function pinX(physical: number) { return physical % 2 ? 620 : 644 }
function deviceWirePath(device: Device, bcm: number, index: number) {
  const pin = headerPins.value.find(item => item.bcm === bcm)
  if (!pin) return ''
  const count = (device.pins || [device.pin]).length
  const startY = pinRowY(Math.ceil(pin.physical / 2))
  const endY = deviceRow(device) + (index - (count - 1) / 2) * 8
  const laneX = (pin.physical % 2 ? 720 : 730) + index * 5
  if (pin.physical % 2) {
    const topY = pinRowY(1) - 16
    const bottomY = pinRowY(boardRows.value) + 16
    const busY = Math.abs(startY - topY) + Math.abs(endY - topY) <= Math.abs(startY - bottomY) + Math.abs(endY - bottomY) ? topY : bottomY
    return `M${pinX(pin.physical)} ${startY}H595V${busY}H${laneX}V${endY}H785`
  }
  return `M${pinX(pin.physical)} ${startY}H${laneX}V${endY}H785`
}
function wireColor(bcm: number) { return wireColors[Math.abs(bcm) % wireColors.length] }
function deviceRow(device: Device) {
  const rows = (device.pins || [device.pin]).map(bcm => headerPins.value.find(pin => pin.bcm === bcm)).filter(Boolean).map(pin => pinRowY(Math.ceil(pin!.physical / 2)))
  return rows.length ? rows.reduce((sum, row) => sum + row, 0) / rows.length : 132
}
function deviceLabelHeight(device: Device) { return Math.max(22, (device.pins || [device.pin]).length * 8 + 8) }
function pinWirePath(bcm: number) {
  const pin = headerPins.value.find(item => item.bcm === bcm)
  return pin ? `M${pinX(pin.physical)} ${pinRowY(Math.ceil(pin.physical / 2))}H770` : ''
}
function draftRow() { const pin = headerPins.value.find(item => item.bcm === selectedPins.value[0]); return pinRowY(Math.ceil((pin?.physical || 1) / 2)) }
function deviceLabelTop(device: Device) { return Math.max(117, Math.min(726 - deviceLabelHeight(device), deviceRow(device) - deviceLabelHeight(device) / 2)) }
function deviceLabelTextY(device: Device) { return deviceLabelTop(device) + Math.min(deviceLabelHeight(device) - 5, 14) }
function draftLabelTop() { return Math.max(117, Math.min(690, draftRow() - 11)) }
function draftLabelTextY() { return Math.max(131, Math.min(704, draftRow() + 3)) }
function draftWirePath() {
  const pin = headerPins.value.find(item => item.bcm === selectedPins.value[0])
  if (!pin) return ''
  const y = draftRow()
  return `M${pinX(pin.physical)} ${y}H770V${y}H785`
}
function pinFill(pin: NonNullable<ReturnType<typeof pinAt>>) {
  if (pin.reserved) return '#b381aa'
  if (pin.bcm !== null && selectedPins.value.includes(pin.bcm)) return 'var(--brand)'
  if (pin.bcm !== null && usedBy(pin.bcm)) return '#f6bd55'
  if (pin.kind === 'ground') return '#8591a0'
  if (pin.kind === 'power') return '#ffc969'
  return pin.reserved ? '#b381aa' : '#d5e0e2'
}
function pinCaption(pin: NonNullable<ReturnType<typeof pinAt>>) {
  if (pin.reserved) return pin.label.replace(/^GPIO[01]_/, '')
  return pin.bcm === null ? pin.label : `GPIO ${pin.bcm}`
}
function outputActive(device: Device) {
  if (Array.isArray(device.value)) return device.value.some(Boolean)
  if (device.value && typeof device.value === 'object') return Boolean(device.value.active)
  return Boolean(device.value)
}
function toggle(device: Device) { void run(() => store.setOutput(device, !outputActive(device))) }
function commandOutput(device: Device, command: string) { void run(() => store.setOutput(device, command)) }
function simulate(device: Device, value: boolean) { void store.simulate(device, value).catch((e: any) => { flash.value = e?.data?.detail || t('simulationFailed') }) }
function removeDevice(device: Device) { void run(() => store.deleteDevice(device.id)) }
function transaction(device: Device, operation: string) { void run(async () => { const result = await store.transact(device, { operation, register: transactionRegister.value, value: operation === 'write' || operation === 'transfer' ? transactionValue.value : undefined }); transactionOutput.value[device.id] = JSON.stringify(result) }) }
function setRgb(device: Device, color: string) {
  const id = device.id
  const sending = pendingRgb.value[id] !== undefined
  pendingRgb.value[id] = color
  if (sending) return

  void run(async () => {
    try {
      let requested: string
      do {
        requested = pendingRgb.value[id]!
        try {
          await store.executeAction(device, 'set_color', { color: requested })
        } catch (error) {
          if (requested === pendingRgb.value[id]) throw error
        }
      } while (requested !== pendingRgb.value[id])
    } finally {
      delete pendingRgb.value[id]
    }
  })
}
</script>

<template>
  <div>
          <div class="mb-6 flex flex-wrap items-end justify-between gap-4"><div><p class="eyebrow">{{ $t('hardwareWorkspace') }}</p><h2 class="mt-1 text-2xl font-semibold">{{ $t('pinStudio') }}</h2><p class="mt-2 text-sm text-slate-400">{{ $t('clickAnyAvailableGpioToAddA') }}</p></div><div class="flex flex-wrap items-center justify-end gap-3"><div class="rounded-xl border border-white/[.08] bg-white/[.025] px-4 py-2.5 text-right"><p class="text-[10px] uppercase tracking-wider text-slate-500">{{ $t('selectedBoard') }}</p><p class="mt-1 text-sm font-semibold">{{ store.board?.name || (error ? $t('boardUnavailable') : $t('loading2')) }}</p></div></div></div>
          <section class="panel mb-6 p-4 md:p-7 xl:p-9">
            <div class="mb-6 flex flex-wrap items-center justify-between gap-3"><div><p class="eyebrow">{{ $t('pinHeaderMap', [store.board?.header_size]) }}</p><h3 class="section-title mt-1">{{ $t('clickASocketToAssignItsPin') }}</h3></div><div class="flex flex-wrap gap-3 text-[10px] text-slate-400"><span class="legend"><i class="bg-(--brand)"/>{{ $t('selected') }}</span><span class="legend"><i class="bg-[#60a5fa]"/>{{ $t('availableGpio') }}</span><span class="legend"><i class="bg-[#f6bd55]"/>{{ $t('inUse') }}</span><span class="legend"><i class="bg-[#8591a0]"/>{{ $t('powerGround') }}</span><span class="legend"><i class="bg-[#d879c4]"/>{{ $t('physical2728ReservedHatId') }}</span><span class="legend"><i style="background:linear-gradient(90deg,#ff6b6b,#ffd166,#06d6a0,#4cc9f0,#b197fc)"/>{{ $t('colorCodedSignalWires') }}</span></div></div>
            <div class="pi-board-shell">
              <svg class="pi-board-svg" viewBox="0 0 990 760" role="img" :aria-label="$t('interactiveBoardMap', [store.board?.name || $t('selectedBoard2')])">
                <defs>
                  <linearGradient id="pinpilot-pcb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b8b65"/><stop offset="1" stop-color="#1b5d43"/></linearGradient>
                  <linearGradient id="pinpilot-metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3f3ec"/><stop offset="1" stop-color="#aeb6b0"/></linearGradient>
                  <filter id="pinpilot-shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="12" stdDeviation="12" flood-color="#000" flood-opacity=".35"/></filter>
                </defs>
                <rect x="51" y="29" width="700" height="708" rx="28" fill="url(#pinpilot-pcb)" stroke="#91c6a5" stroke-opacity=".65" stroke-width="2" filter="url(#pinpilot-shadow)"/>
                <g v-for="[x,y] in [[78,58],[725,58],[78,705],[725,705]]" :key="`${x}-${y}`"><circle :cx="x" :cy="y" r="21" fill="#f0bb43"/><circle :cx="x" :cy="y" r="10" fill="#11171a"/></g>
                <!-- Ribbon connectors -->
                <g><rect x="192" y="44" width="148" height="28" rx="4" fill="#33383a" stroke="#aab1aa"/><rect x="201" y="51" width="130" height="13" fill="url(#pinpilot-metal)"/><path v-for="x in 17" :key="x" :d="`M${199+x*8} 44v-8`" stroke="#dedfd2" stroke-width="3"/></g>
                <!-- USB, Ethernet, power and display connectors -->
                <g><rect x="18" y="152" width="86" height="75" rx="4" fill="#d7d9d7" stroke="#393e40" stroke-width="2"/><rect x="27" y="161" width="64" height="56" fill="#aeb5b4"/><path d="M90 164h14v51H90" fill="#777f7e"/></g>
                <g v-for="y in [282,356]" :key="y"><rect x="17" :y="y" width="94" height="48" rx="3" fill="#d5d7d5" stroke="#393e40" stroke-width="2"/><rect x="25" :y="y+7" width="77" height="34" fill="#adb4b1"/><path :d="`M29 ${y+15}h26v18H29m50-20h17v23H79`" fill="none" stroke="#646d6c" stroke-width="4"/></g>
                <g><rect x="17" y="462" width="106" height="55" rx="8" fill="#363b3f" stroke="#161b1d" stroke-width="3"/><rect x="35" y="468" width="87" height="43" rx="4" fill="#cbd0cd"/><path d="m51 475 35 12v5l-35 12h55v-29z" fill="#747c79"/></g>
                <g><rect x="111" y="599" width="119" height="127" fill="#e1e2df" stroke="#3c4243" stroke-width="2"/><rect x="270" y="599" width="119" height="127" fill="#e1e2df" stroke="#3c4243" stroke-width="2"/><rect x="386" y="599" width="102" height="127" fill="#e1e2df" stroke="#3c4243" stroke-width="2"/><path d="m133 680 8 36q6 5 12 0l10-36m22 0 8 36q6 5 12 0l10-36m24 0 8 36q6 5 12 0l10-36m20 0 8 36q6 5 12 0l10-36" fill="none" stroke="#888e8c" stroke-width="6" stroke-linecap="round"/></g>
                <!-- Processor and onboard controllers -->
                <g><rect x="248" y="302" width="147" height="138" rx="8" fill="#d9dcda" stroke="#393f40" stroke-width="2"/><rect x="265" y="319" width="113" height="106" rx="5" fill="#272d31" stroke="#888e8e" stroke-width="2"/><circle cx="366" cy="331" r="3" fill="#cfd5d1"/></g>
                <rect x="258" y="477" width="132" height="91" fill="#464c4e" stroke="#191e20" stroke-width="2"/><rect x="174" y="490" width="74" height="78" fill="#454b4d" stroke="#191e20" stroke-width="2"/><rect x="390" y="478" width="65" height="65" fill="#414749" stroke="#191e20" stroke-width="2"/><rect x="390" y="567" width="84" height="29" fill="#414749" stroke="#191e20" stroke-width="2"/>
                <path d="M205 303h42v-21h50m98 108h38v-36h48m-244 178h-42v29h-39m236-27h39v32h26" fill="none" stroke="#a8dfb8" stroke-opacity=".4" stroke-width="2"/>
                <g fill="#e7f4e8" opacity=".86"><text x="144" y="112" font-size="21" font-weight="700">π</text><text x="170" y="108" font-size="12" font-weight="700" letter-spacing="1.5">PINPILOT</text><text x="170" y="123" font-size="7" letter-spacing="1">{{ store.board?.name || $t('gpioControlBoard') }}</text></g>
                <text x="590" y="73" fill="#e0f0e3" opacity=".72" font-size="8" letter-spacing="1">{{ $t('gpioHeaderPhysicalBcm') }}</text>
                <rect x="603" y="122" width="54" :height="pinRowY(boardRows) - 122 + 10" rx="13" fill="#20282a" stroke="#111719" stroke-width="3"/>
                <g v-for="device in gpioDevices" :key="`wire-${device.id}`"><rect x="785" :y="deviceLabelTop(device)" width="190" :height="deviceLabelHeight(device)" rx="7" fill="#13261f" stroke="#55d8a3" stroke-opacity=".6"/><g v-for="(bcm, index) in (device.pins || [device.pin])" :key="`wire-${device.id}-${bcm}`"><path :d="deviceWirePath(device, bcm, index)" fill="none" stroke="#0b241b" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path :d="deviceWirePath(device, bcm, index)" fill="none" :stroke="wireColor(bcm)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="785" :cy="deviceRow(device) + (index - ((device.pins || [device.pin]).length - 1) / 2) * 8" r="3" :fill="wireColor(bcm)" stroke="#13261f" stroke-width="1"/></g><text x="795" :y="deviceLabelTextY(device)" fill="#c7f7db" font-size="9" font-weight="650">{{ device.name }}</text></g>
                <g v-if="deviceModalOpen && selectedPins.length" class="draft-connection"><path v-for="bcm in selectedPins" :key="`draft-line-${bcm}`" :d="pinWirePath(bcm)" fill="none" stroke="#b9f6d3" stroke-dasharray="4 3" stroke-width="2"/><path :d="draftWirePath()" fill="none" stroke="#b9f6d3" stroke-dasharray="4 3" stroke-width="2"/><rect x="785" :y="draftLabelTop()" width="190" height="22" rx="7" fill="#233c32" stroke="#b9f6d3"/><text x="795" :y="draftLabelTextY()" fill="#effff5" font-size="9" font-weight="650">{{ name || chosenDevice?.name || $t('newComponent') }}</text></g>
                <g v-for="row in boardRows" :key="row">
                  <template v-for="(pin, column) in [pinAt(row * 2 - 1), pinAt(row * 2)]" :key="column">
                    <g v-if="pin" class="svg-pin" :class="pin.reserved ? 'svg-pin-reserved' : pin.kind === 'gpio' && selectedPins.includes(pin.bcm!) ? 'svg-pin-selected' : pin.kind === 'gpio' && usedBy(pin.bcm) ? 'svg-pin-used' : pin.kind === 'gpio' ? 'svg-pin-free' : ''" :role="pin.kind === 'gpio' && !pin.reserved ? 'button' : undefined" :tabindex="pin.kind === 'gpio' && !pin.reserved ? 0 : undefined" :aria-label="pinTitle(pin)" :title="pinTitle(pin)" @click="pin.kind === 'gpio' && !pin.reserved ? openPin(pin.bcm!) : undefined" @keydown.enter.prevent="pin.kind === 'gpio' && !pin.reserved && openPin(pin.bcm!)" @keydown.space.prevent="pin.kind === 'gpio' && !pin.reserved && openPin(pin.bcm!)">
                      <template v-if="column === 0"><rect x="470" :y="pinRowY(row) - 8" width="115" height="16" rx="3" fill="#286c50" fill-opacity=".98"/><text x="567" :y="pinRowY(row) + 3" text-anchor="end" class="pin-svg-caption">{{ pinCaption(pin) }}</text><text x="582" :y="pinRowY(row) + 3" text-anchor="end" class="pin-svg-number">{{ pin.physical }}</text><circle cx="620" :cy="pinRowY(row)" r="10" class="svg-pin-socket"/><circle cx="620" :cy="pinRowY(row)" r="6" :fill="pinFill(pin)" class="svg-pin-metal"/></template>
                      <template v-else><rect x="657" :y="pinRowY(row) - 8" width="66" height="16" rx="3" fill="#286c50" fill-opacity=".98"/><circle cx="644" :cy="pinRowY(row)" r="10" class="svg-pin-socket"/><circle cx="644" :cy="pinRowY(row)" r="6" :fill="pinFill(pin)" class="svg-pin-metal"/><text x="659" :y="pinRowY(row) + 3" class="pin-svg-number">{{ pin.physical }}</text><text x="669" :y="pinRowY(row) + 3" class="pin-svg-caption">{{ pinCaption(pin) }}</text></template>
                    </g>
                  </template>
                </g>
                <g transform="translate(516 746)"><circle r="4" fill="#86f0a2"/><text x="9" y="3" fill="#d4ebda" opacity=".75" font-size="7" letter-spacing="1">PWR</text></g>
              </svg>
              <div class="pi-board-screw screw-a"/><div class="pi-board-screw screw-b"/><div class="pi-board-screw screw-c"/><div class="pi-board-screw screw-d"/>
              <div class="pi-board-art">
                <div class="pi-board-mark"><span class="pi-logo">π</span><div><p class="text-base font-bold tracking-wide">Raspberry Pi</p><p class="mt-1 text-[9px] uppercase tracking-[.25em] text-emerald-100/50">{{ store.board?.name || $t('singleBoardComputer') }}</p></div></div>
                <div class="board-component processor"><span class="text-[9px] uppercase tracking-wider text-[#fff]/60">BCM</span><strong>GPIO</strong><small>{{ $t('pinController') }}</small></div>
                <div class="board-component ethernet"><span>ETHERNET</span></div><div class="board-component usb">USB</div>
                <div class="board-component sd">micro<br>SD</div><div class="board-component camera">CAM</div>
                <div class="board-trace trace-one"/><div class="board-trace trace-two"/><div class="board-trace trace-three"/>
                <div class="board-part-label">{{ $t('label40PinGpioHeader') }}</div>
              </div>
            </div>
            <div class="mt-4 flex flex-wrap items-center justify-between gap-3 text-[11px] text-slate-500"><span>{{ $t('bcmNumbersAppearOnTheChipSmall') }}</span><span v-if="selectedPins.length" class="font-medium text-emerald-200">{{ $t('selected2') }} {{ selectedPins.map(pin => `GPIO ${pin}`).join(' · ') }}</span><span v-else>{{ $t('selectPinToContinue', chosenDevice?.pins ?? 1) }}</span></div>
          </section>

          <div class="grid items-start gap-6 2xl:grid-cols-[minmax(0,1.4fr)_minmax(350px,.6fr)]">
            <section class="panel"><div class="section-head"><div><p class="eyebrow">{{ $t('attachedHardware') }}</p><h3 class="section-title">{{ $t('deviceLibrary') }} <span class="ml-2 text-sm font-normal text-slate-500">{{ devices.length }}</span></h3></div></div>
              <div v-if="devices.length" class="grid gap-3 md:grid-cols-2 2xl:grid-cols-3"><article v-for="device in devices" :key="device.id" class="device-card"><div class="flex items-start justify-between gap-2"><div class="min-w-0"><p class="truncate text-sm font-semibold">{{ device.name }}</p><p class="mt-1 text-[10px] uppercase tracking-wider text-slate-500">{{ device.kind }} · {{ device.pins?.length ? `BCM ${(device.pins || [device.pin]).join(', ')}` : definitionFor(device)?.interface.toUpperCase() || $t('hardware') }}</p></div><div class="flex gap-3"><button class="text-[10px] text-emerald-200 hover:text-emerald-100" @click="openEdit(device)">{{ $t('edit') }}</button><button class="text-[10px] text-slate-500 hover:text-rose-300" @click="removeDevice(device)">{{ $t('remove') }}</button></div></div><div class="mt-5 flex items-center justify-between gap-2"><span class="min-w-0 text-sm" :class="[
                  device.kind === 'pir' ? 'break-words' : 'truncate',
                  device.error || device.sensor_error ? 'text-rose-300' : (device.ports?.value ?? device.value) ? 'text-emerald-200' : 'text-slate-300',
                ]">{{ statusText($t, device, store.board) }}</span><button v-if="controlFor(device) === 'toggle'" class="device-action" :class="outputActive(device) ? 'device-action-off' : 'device-action-on'" @click="toggle(device)">{{ outputActive(device) ? $t('off') : $t('on') }}</button>
                <input v-if="(device.definition?.protocol !== 2 || device.definition?.bundled) && hasAction(device, 'set_brightness')"
                  type="range" :value="typeof device.value === 'number' ? device.value : brightnessBounds(device).min"
                  :min="brightnessBounds(device).min" :max="brightnessBounds(device).max" :step="brightnessBounds(device).step"
                  class="w-24 accent-emerald-300" :aria-label="$t('valueBrightness', [device.name])"
                  @change="setBrightness(device, Number(($event.target as HTMLInputElement).value))">
                <button v-else-if="device.kind === 'pir' && controlFor(device) === 'button' && gpioMode === 'mock'"
                  type="button" class="device-action shrink-0" @click="simulate(device, !(device.ports?.value ?? device.value))">
                  {{ (device.ports?.value ?? device.value) ? $t('clearSimulatedMotion') : $t('simulateMotion') }}
                </button>
                <button v-else-if="controlFor(device) === 'button' && gpioMode === 'mock'" class="device-action" @mousedown="simulate(device,true)" @mouseup="simulate(device,false)" @mouseleave="simulate(device,false)" @touchstart.prevent="simulate(device,true)" @touchend="simulate(device,false)">{{ $t('test') }}</button><input v-else-if="controlFor(device) === 'range'" type="range" :min="rangeSpec(device).min" :max="rangeSpec(device).max" :step="rangeSpec(device).step" class="w-24 accent-emerald-300" @change="setRange(device, Number(($event.target as HTMLInputElement).value))">
                <input v-if="(device.definition?.protocol !== 2 || device.definition?.bundled) && hasAction(device, 'set_color')"
                  :value="pendingRgb[device.id] ?? rgbHex(device)" type="color" class="size-7 cursor-pointer rounded border-0 bg-transparent"
                  :aria-label="$t('setRgbColor', [device.name])" @input="setRgb(device, ($event.target as HTMLInputElement).value)"></div><PluginControls v-if="device.definition?.protocol === 2 && !device.definition?.bundled" :device="device" />
                  <div v-if="device.kind === 'rgb_led' && rgbHueActions(device).length" class="mt-3 flex flex-wrap gap-2">
                    <button v-for="action in rgbHueActions(device)" :key="action.name" type="button" class="device-action"
                      @click="invokeDeviceAction(device, action)">{{ action.label }}</button>
                  </div>
                  <NuxtLink v-if="exportedDevicePorts(store.board, device).length" :to="{ path: '/history', query: { device: device.id } }" class="mt-3 inline-block text-xs text-emerald-300 hover:underline">
                    {{ $t('outputHistory') }}
                  </NuxtLink>
                  <div v-if="deviceFormActions(device).length" class="mt-3 space-y-2 border-t border-white/[.06] pt-3"><div v-for="actionSpec in deviceFormActions(device)" :key="actionSpec.name" class="flex flex-wrap items-end gap-2"><label v-for="parameter in (actionSpec.parameters || [])" :key="parameter.name" class="text-[10px] text-slate-500">{{ parameter.label || parameter.name }}<input v-if="parameter.type === 'boolean'" v-model="deviceActionValues[actionValueKey(device, actionSpec, parameter)]" type="checkbox" class="mt-2 accent-emerald-300"><input v-else v-model="deviceActionValues[actionValueKey(device, actionSpec, parameter)]" :type="parameter.type === 'integer' || parameter.type === 'number' ? 'number' : 'text'" :min="parameter.min" :max="parameter.max" :step="parameter.type === 'integer' ? 1 : 'any'" class="mt-1 block w-32 rounded border border-white/10 bg-input px-2 py-1 text-xs text-white" :placeholder="parameter.default"></label><button class="device-action" @click="invokeDeviceAction(device, actionSpec)">{{ actionSpec.label || actionSpec.name }}</button></div></div><div v-if="device.kind === 'dht22' && device.value && typeof device.value === 'object'" class="mt-3 flex gap-4 border-t border-white/[.06] pt-3 text-xs"><span class="text-amber-200">{{ device.value.temperature_c ?? '—' }} °C</span><span class="text-sky-200">{{ device.value.humidity_percent ?? '—' }} % RH</span></div><div v-if="(device.definition?.protocol !== 2 || device.definition?.bundled) && device.kind.endsWith('_custom')" class="mt-3 flex flex-wrap items-end gap-2 border-t border-white/[.06] pt-3"><label class="text-[10px] text-slate-500">{{ $t('register') }}<input v-model.number="transactionRegister" type="number" min="0" max="255" class="mt-1 block w-16 rounded border border-white/10 bg-input px-2 py-1 text-xs text-white"></label><label v-if="device.kind === 'spi_custom'" class="text-[10px] text-slate-500">{{ $t('value') }}<input v-model.number="transactionValue" type="number" min="0" max="255" class="mt-1 block w-16 rounded border border-white/10 bg-input px-2 py-1 text-xs text-white"></label><button class="device-action" @click="transaction(device,'read')">{{ $t('read') }}</button><button class="device-action" @click="transaction(device, device.kind === 'spi_custom' ? 'transfer' : 'write')">{{ device.kind === 'spi_custom' ? $t('transfer') : $t('write') }}</button><code v-if="transactionOutput[device.id]" class="w-full break-all text-[10px] text-emerald-200">{{ transactionOutput[device.id] }}</code></div></article></div>
              <div v-else class="empty-state py-8"><p class="font-medium">{{ $t('noDevicesConfigured') }}</p><p class="mt-1 text-xs text-slate-500">{{ $t('useThePinStudioToAddYour') }}</p></div>
              <div v-if="directionalDevices.length" class="mt-5 space-y-3"><div v-for="device in directionalDevices" :key="`motion-${device.id}`" class="rounded-xl border border-white/[.06] bg-white/[.02] p-4"><p class="mb-3 text-xs font-medium text-slate-300">{{ device.name }} {{ $t('controls') }}</p><div class="flex flex-wrap gap-2"><button v-for="command in directionalCommandNames(device)" :key="command" class="device-action" @click="commandOutput(device, command)">{{ command }}</button></div></div></div>
            </section>

            <aside class="panel"><p class="eyebrow">{{ $t('pinMap') }}</p><h3 class="section-title mt-1">{{ $t('boardConnections') }}</h3><p class="mt-3 text-sm leading-relaxed text-slate-400">{{ $t('theSingleLegendAboveTheBoardExplains') }}</p><p class="mt-4 rounded-xl border border-fuchsia-300/10 bg-fuchsia-300/[.04] p-3 text-xs leading-relaxed text-slate-400">{{ $t('physicalHeaderPins27And28Are') }}</p></aside>
          </div>
  </div>

        <div v-if="deviceModalOpen" class="fixed inset-0 z-[80] grid place-items-center bg-black/75 p-4 backdrop-blur-sm" @click.self="closeDeviceModal" @keydown.esc="closeDeviceModal"><section class="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-white/10 bg-dialog p-5 shadow-2xl sm:p-7" role="dialog" aria-modal="true" aria-labelledby="device-dialog-title"><div class="mb-5 flex items-start justify-between"><div><p class="eyebrow">{{ editingDeviceId ? $t('editConnection') : chosenDevice?.pins === 0 ? $t('hardware') : $t('gpioSetup') }}</p><h2 id="device-dialog-title" class="mt-1 text-xl font-semibold">{{ editingDeviceId ? $t('editDevice') : $t('configureComponent') }}</h2></div><button type="button" class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5" :aria-label="$t('closeDialog')" @click="closeDeviceModal">×</button></div><form class="space-y-4" @submit.prevent="addDevice">
          <div v-if="!editingDeviceId" class="field-label" data-select-overlay>
            {{ $t('componentType') }}
            <AppSelect v-model:search="deviceSearch" :model-value="kind" :options="deviceTypeOptions"
              :search-options="matchingDeviceOptions" :label="$t('componentType')" :placeholder="$t('searchPlugins')"
              @change="kind !== $event && changeDeviceKind($event)" />
          </div>
          <div v-else class="rounded-xl border border-white/[.07] bg-white/[.025] px-3 py-2 text-xs uppercase tracking-wider text-slate-400">{{ chosenDevice?.name || kind }}</div><p class="-mt-2 text-xs leading-relaxed text-slate-500">{{ chosenDevice?.description }}</p><label class="field-label">{{ $t('deviceName') }}<input v-model="name" required maxlength="100" :aria-invalid="duplicateName || undefined" class="field-control" :placeholder="chosenDevice?.name || $t('myDevice')"><span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span></label><div v-if="chosenDevice?.pins !== 0" class="rounded-xl border border-white/[.07] bg-inset/20 p-4"><div class="flex items-center justify-between"><span class="text-sm font-medium text-slate-200">{{ $t('selectGpioPins') }}</span><span class="text-xs text-slate-400">{{ pinsCount }} / {{ chosenDevice?.pins ?? 1 }}</span></div><p class="mt-1 text-xs text-slate-500">{{ pinSelectionHint }}</p><div class="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-4"><button v-for="pin in selectablePins" :key="pin.bcm" type="button" class="rounded-lg border px-2 py-2 text-xs transition" :class="selectedPins.includes(pin.bcm!) ? 'border-emerald-300/50 bg-emerald-300/15 text-emerald-100' : 'border-white/10 bg-white/[.025] text-slate-300 hover:border-emerald-300/30'" @click="selectPin(pin.bcm!)">{{ pinButtonLabel(pin.bcm!) }}</button></div><p v-if="!softwarePwmUnavailable && selectablePins.length === 0" class="mt-3 text-xs text-amber-200/70">{{ $t('noCompatibleFreeGpioPinsRemainFor') }}</p></div>
<p v-if="chosenDevice?.interface === 'i2c' && chosenDevice.pins === 0" class="text-xs text-slate-400">{{ $t('sharedI2cPinSetup') }}</p>
<PluginPanel v-if="chosenDevice?.panels?.setup" :key="kind + (editingDeviceId || '')" :url="chosenDevice.panels.setup"
  :kind="kind" mode="setup" :device="devices.find(device => device.id === editingDeviceId)" :options="pluginOptions"
  @draft="pluginOptions = $event" @valid="validPanel = $event" />
<PluginFields v-else-if="chosenDevice?.protocol === 2" v-model="pluginOptions" :schema="chosenDevice.options_schema || []" />
<div v-else-if="chosenDevice?.options_schema?.length" class="grid gap-3 rounded-xl border border-white/[.08] p-4 sm:grid-cols-2"><label v-for="field in chosenDevice.options_schema" :key="field.name" class="field-label">{{ field.label }}<input v-if="field.type !== 'boolean'" v-model="pluginOptions[field.name]" :type="field.type === 'number' || field.type === 'integer' ? 'number' : 'text'" :min="field.min" :max="field.max" :step="field.type === 'integer' ? 1 : 'any'" class="field-control"><span v-else class="flex items-center gap-2 text-sm font-normal text-slate-300"><input v-model="pluginOptions[field.name]" type="checkbox"> {{ $t('enabled') }}</span></label></div><details v-if="chosenDevice?.protocol !== 2 || chosenDevice?.bundled" class="rounded-xl border border-white/[.08] p-3"><summary class="cursor-pointer text-xs font-medium text-slate-300">{{ $t('advancedDeviceOptions') }}</summary><textarea v-model="optionsText" rows="4" spellcheck="false" class="mt-3 w-full rounded-lg border border-white/[.06] bg-canvas p-2 font-mono text-xs text-slate-200" placeholder="{}"/><p class="mt-2 text-[10px] leading-relaxed text-slate-500">{{ $t('jsonOptionsPull_upActive_highSpiChannelThreshold') }}</p></details><div class="flex justify-end gap-3"><button type="button" class="rounded-xl border border-white/10 px-4 py-3 text-sm text-slate-300" @click="closeDeviceModal">{{ $t('cancel') }}</button><button :disabled="busy || !validPanel || duplicateName || !name.trim() || pinsCount !== (chosenDevice?.pins ?? 1)" class="rounded-xl bg-emerald-300 px-5 py-3 text-sm font-bold text-slate-950 disabled:cursor-not-allowed disabled:opacity-40">{{ editingDeviceId ? $t('saveChanges') : $t('addComponent') }}</button></div></form></section></div>

</template>
