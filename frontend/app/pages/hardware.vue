<script setup lang="ts">
import { definitionFor as deviceDefinition, deviceNameTaken, usePinpilot, statusText, usesDataSourcesPage, usesPin, exportedDevicePorts, type Device, type PluginSetupAction, type PluginText } from '~/composables/usePinpilot'

const { locale, t } = useI18n()
const { ask } = useAppConfirm()

function pluginText(text: PluginText) {
  return typeof text === 'string' ? text : text[locale.value] ?? text.en
}

const store = usePinpilot()
const route = useRoute()

const deviceKinds = computed(() => store.board?.devices || [])
function pinButtonLabel(bcm: number) {
  const selectedIndex = selectedPins.value.indexOf(bcm)
  const index = selectedIndex >= 0 ? selectedIndex : selectedPins.value.length
  const label = chosenDevice.value?.pin_ui?.labels?.[index]
  const role = requiredPinRoles.value[index]
  if (label) return `${pinMessage(label)} · GPIO ${bcm}`
  if (!role) return `GPIO ${bcm}`
  const signal = role === 'software_pwm' ? 'PWM' : role.replace(/^(i2c|spi)_/, '').toUpperCase()
  return `${signal} · GPIO ${bcm}`
}
const devices = computed(() => store.devices.filter(device => !usesDataSourcesPage(device, store.board)))
function pinUsers(bcm: number | null) {
  return bcm === null ? [] : devices.value.filter(device => usesPin(device, bcm))
}
function usedBy(bcm: number | null) { return pinUsers(bcm)[0] }
const error = toRef(store, 'error')
const kind = ref('')
const name = ref('')
const interfaceId = ref('')
const terminalMap = ref<Record<string, string>>({})
const addingInterface = ref(false)
const interfaces = computed(() => devices.value.filter(device => definitionFor(device)?.hardware_interface))
const parentInterface = computed(() => interfaces.value.find(device => device.id === interfaceId.value))
const connectedTerminals = computed(() => chosenDevice.value?.terminals || [])
function canUseParent(device: Device) {
  const visited = new Set([editingDeviceId.value])
  let parent: Device | undefined = device
  while (parent) {
    if (visited.has(parent.id)) return false
    visited.add(parent.id)
    const upstreamId: string | undefined = parent.connection?.interface_id
    parent = upstreamId ? interfaces.value.find(item => item.id === upstreamId) : undefined
  }
  return true
}
function freeEndpoints(device: Device) {
  const hardware = definitionFor(device)?.hardware_interface
  if (!hardware) return []
  const taken = new Set(devices.value.filter(child => child.id !== editingDeviceId.value
    && child.connection?.interface_id === device.id).flatMap(child => Object.values(child.connection!.terminals)))
  const takenPins = new Set(hardware.endpoints.filter(endpoint => taken.has(endpoint.id)).map(endpoint => endpoint.pin))
  return hardware.endpoints.filter(endpoint => !takenPins.has(endpoint.pin))
}
function hasCompatiblePins(device: Device) {
  const endpoints = freeEndpoints(device)
  const assignment = new Map<string, string>()
  function assign(capability: string, visited: Set<string>) {
    for (const endpoint of endpoints) {
      if (!endpoint.capabilities.includes(capability) || visited.has(endpoint.pin)) continue
      visited.add(endpoint.pin)
      const current = assignment.get(endpoint.pin)
      if (!current || assign(current, visited)) {
        assignment.set(endpoint.pin, capability)
        return true
      }
    }
    return false
  }
  return connectedTerminals.value.length > 0
    && connectedTerminals.value.every(terminal => assign(terminal.capability, new Set()))
}
const compatibleInterfaces = computed(() => interfaces.value.filter(device => canUseParent(device)
  && (device.available !== false || device.id === interfaceId.value) && hasCompatiblePins(device)))
const supportsDirectConnection = computed(() => !connectedTerminals.value.length
  || !!chosenDevice.value?.pins || !!chosenDevice.value?.hardware_interface || chosenDevice.value?.interface === 'i2c')
const interfaceOptions = computed(() => [
  { value: '', label: t(supportsDirectConnection.value ? 'raspberryPiHeader' : 'chooseHardwareInterface') },
  ...compatibleInterfaces.value.map(parent => ({ value: parent.id, label: parent.name })),
])
const connectionComplete = computed(() => interfaceId.value
  ? connectedTerminals.value.length > 0 && connectedTerminals.value.every(terminal =>
    endpointsFor(terminal).some(endpoint => endpoint.id === terminalMap.value[terminal.id]))
  : supportsDirectConnection.value && pinsCount.value === chosenDevice.value?.pins)
function endpointsFor(terminal: (typeof connectedTerminals.value)[number]) {
  const parent = parentInterface.value
  if (!parent) return []
  const endpoints = freeEndpoints(parent)
  const mapped = new Set(Object.entries(terminalMap.value).filter(([id]) => id !== terminal.id).map(([, endpoint]) => endpoint))
  const mappedPins = new Set(endpoints.filter(endpoint => mapped.has(endpoint.id)).map(endpoint => endpoint.pin))
  return endpoints.filter(endpoint => endpoint.capabilities.includes(terminal.capability) && !mappedPins.has(endpoint.pin))
}
function endpointOptions(terminal: (typeof connectedTerminals.value)[number], parent: Device) {
  const pins = definitionFor(parent)?.hardware_interface?.pins
  return [
    { value: '', label: t('chooseInterfaceEndpoint') },
    ...endpointsFor(terminal).map(endpoint => ({
      value: endpoint.id,
      label: pins?.find(pin => pin.id === endpoint.pin)?.label || endpoint.id,
    })),
  ]
}
function changeInterface(next: string) {
  if (next === interfaceId.value) return
  interfaceId.value = next
  terminalMap.value = {}
  pinText.value = ''
}
function upstreamWires(spec: ReturnType<typeof definitionFor>, parent: Device | undefined, mapping: Record<string, string>) {
  const hardware = parent && definitionFor(parent)?.hardware_interface
  return Object.fromEntries((spec?.terminals || []).flatMap(terminal => {
    const endpoint = hardware?.endpoints.find(item => item.id === mapping[terminal.id])
    const pin = endpoint && hardware?.pins.find(item => item.id === endpoint.pin)
    return terminal.pin && pin && parent ? [[terminal.pin, `${parent.name} · ${pin.label}`]] : []
  }))
}
function wiresFor(parent: Device, draft = false) {
  const hardware = definitionFor(parent)?.hardware_interface
  if (!hardware) return {}
  const upstream = interfaces.value.find(item => item.id === parent.connection?.interface_id)
  const wires = upstreamWires(definitionFor(parent), upstream, parent.connection?.terminals || {})
  hardware.upstream?.forEach((pin, index) => {
    const gpio = (parent.upstream_pins || parent.pins)?.[index]
    if (gpio !== undefined) wires[pin] = `GPIO ${gpio}`
  })
  function add(label: string, spec: ReturnType<typeof definitionFor>, map: Record<string, string>) {
    for (const [terminal, id] of Object.entries(map)) {
      const pin = hardware?.endpoints.find(endpoint => endpoint.id === id)?.pin
      if (pin) wires[pin] = `${label} · ${spec?.terminals?.find(item => item.id === terminal)?.label || terminal}`
    }
  }
  for (const child of devices.value) {
    if (child.connection?.interface_id === parent.id && (!draft || editingDeviceId.value !== child.id)) {
      add(child.name, definitionFor(child), child.connection.terminals)
    }
  }
  if (draft) add(name.value || chosenDevice.value?.name || '', chosenDevice.value, terminalMap.value)
  return wires
}
const pinText = ref('')
const optionsText = ref('{}')
const pluginOptions = ref<Record<string, any>>({})
const deviceModalOpen = ref(false)
const editingDeviceId = ref<string | null>(null)
const busy = ref(false)
const runningSetupAction = ref('')
const flash = ref('')
const saveError = ref('')
const setupComplete = ref(false)
const validPanel = ref(true)
function definitionFor(device: Device) { return deviceDefinition(store.board, device) }
const componentTypes = computed(() => deviceKinds.value.filter(device => !usesDataSourcesPage(device)
  && !!device.hardware_interface === addingInterface.value))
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
function pinMessage(label: string) { return t(label, [], { missingWarn: false, fallbackWarn: false }) }
const pinSelectionHint = computed(() => {
  if (softwarePwmUnavailable.value) return t('softwarePwmUnavailable')
  const hint = chosenDevice.value?.pin_ui?.hint
  return hint ? pinMessage(hint) : requiredPinRoles.value.length
    ? t('pinsAreFilteredBySignalRoleAnd') : t('chooseAvailablePins', chosenDevice.value?.pins ?? 1)
})
const pinWarnings = computed(() => [...new Set(selectedPins.value.flatMap(bcm => {
  const warning = chosenDevice.value?.pin_ui?.warnings?.[bcm]
  return warning ? [pinMessage(warning)] : []
}))])
function pinAvailable(pin: (typeof headerPins.value)[number], spec = chosenDevice.value, index = selectedPins.value.length) {
  const { bcm } = pin
  if (pin.kind !== 'gpio' || pin.reserved || bcm === null || !spec || index >= spec.pins) return false
  const role = spec.pin_roles?.[index]
  if (role && role !== 'digital' && !pin.functions.includes(role)) return false
  const fixed = spec.pin_constraints?.fixed_bcm
  if (fixed && bcm !== fixed[index]) return false
  const owners = store.devices.filter(device => device.id !== editingDeviceId.value && usesPin(device, bcm))
  return owners.every(device => fixed && role?.startsWith('i2c_') && device.shared_i2c_pins?.includes(bcm))
}
const selectablePins = computed(() => headerPins.value.filter(pin =>
  (pin.bcm !== null && selectedPins.value.includes(pin.bcm)) || pinAvailable(pin)
))

watch(kind, () => { validPanel.value = true })

const duplicateName = computed(() => deviceNameTaken(store.devices, name.value, editingDeviceId.value))
const canSave = computed(() => !busy.value && validPanel.value && !duplicateName.value
  && !!name.value.trim() && connectionComplete.value)

function submitDevice(event: SubmitEvent) {
  const action = chosenDevice.value?.setup_help?.actions?.find(item =>
    item.name === event.submitter?.getAttribute('data-setup-action'))
  return addDevice(action)
}

async function addDevice(action?: PluginSetupAction) {
  if (!canSave.value) return
  busy.value = true
  saveError.value = ''
  setupComplete.value = false
  try {
    if (action) {
      const label = pluginText(action.label)
      if (!await ask({ title: label, description: pluginText(action.confirm), action: label })) return
      runningSetupAction.value = action.name
    }
    let options: object
    try { options = { ...JSON.parse(optionsText.value), ...pluginOptions.value } } catch { throw new Error(t('advancedOptionsMustBeValidJson')) }
    const payload = { name: name.value.trim(), kind: kind.value, ...(interfaceId.value ? { connection: { interface_id: interfaceId.value, terminals: terminalMap.value } } : { pins: selectedPins.value }), options }
    const device = editingDeviceId.value
      ? await store.updateDevice(editingDeviceId.value, payload)
      : await store.createDevice(payload)
    if (action) {
      const saved = devices.value.find(item => item.id === device.id)
      if (saved) openEdit(saved)
      else editingDeviceId.value = device.id
      await store.executeAction(device, action.name)
      setupComplete.value = true
      return
    }
    closeDeviceModal()
  } catch (error: any) {
    const detail = error?.data?.detail
    saveError.value = typeof detail === 'string' && detail ? detail : error?.message || t('actionFailed')
  } finally {
    runningSetupAction.value = ''
    busy.value = false
  }
}
async function run(task: () => Promise<unknown>) {
  busy.value = true; flash.value = ''
  try { await task(); flash.value = t('saved') }
  catch (e: any) { flash.value = e?.data?.detail || e?.message || t('actionFailed') }
  finally { busy.value = false; setTimeout(() => flash.value = '', 3500) }
}
function selectPin(bcm: number) {
  const index = selectedPins.value.indexOf(bcm)
  if (index >= 0) {
    pinText.value = selectedPins.value.slice(0, index).join(', ')
    return
  }
  const pin = headerPins.value.find(pin => pin.bcm === bcm)
  if (pin && pinAvailable(pin)) pinText.value = [...selectedPins.value, bcm].join(', ')
}
function openPin(bcm: number) {
  const assigned = usedBy(bcm)
  if (assigned) { openEdit(assigned); return }
  closeDeviceModal()
  saveError.value = ''
  const pin = headerPins.value.find(pin => pin.bcm === bcm)
  if (!chosenDevice.value?.pins) {
    kind.value = componentTypes.value.find(component => pin && pinAvailable(pin, component, 0))?.kind
      || componentTypes.value.find(component => component.pins > 0)?.kind || ''
  }
  name.value = ''; optionsText.value = '{}'
  pluginOptions.value = defaultsFor(kind.value)
  pinText.value = pin && pinAvailable(pin, chosenDevice.value, 0) ? String(bcm) : ''
  deviceModalOpen.value = true
}
function openCreate(hardwareInterface = false) {
  closeDeviceModal()
  addingInterface.value = hardwareInterface
  deviceModalOpen.value = true
}
function openEdit(device: Device) {
  saveError.value = ''
  setupComplete.value = false
  addingInterface.value = !!definitionFor(device)?.hardware_interface
  interfaceId.value = device.connection?.interface_id || ''
  terminalMap.value = { ...device.connection?.terminals }
  editingDeviceId.value = device.id; kind.value = device.kind; name.value = device.name
  pinText.value = (device.pins || [device.pin]).join(', ')
  const details = device.options || {}
  pluginOptions.value = defaultsFor(kind.value, details)
  optionsText.value = JSON.stringify(Object.fromEntries(Object.entries(details).filter(([key]) => !(chosenDevice.value?.options_schema || []).some(field => field.name === key))), null, 2); deviceModalOpen.value = true
}
function closeDeviceModal() { addingInterface.value = false; interfaceId.value = ''; terminalMap.value = {}; kind.value = ''; deviceModalOpen.value = false; deviceSearch.value = ''; editingDeviceId.value = null; name.value = ''; pinText.value = ''; optionsText.value = '{}'; pluginOptions.value = {}; saveError.value = ''; setupComplete.value = false }
function defaultsFor(deviceKind: string, current: Record<string, any> = {}) {
  const spec = deviceKinds.value.find(device => device.kind === deviceKind)
  return Object.fromEntries((spec?.options_schema || []).map((field: any) => [field.name, current[field.name] ?? field.default]))
}
function changeDeviceKind(next: string) {
  interfaceId.value = ''; terminalMap.value = {}
  kind.value = next
  const compatiblePins: number[] = []
  for (const bcm of selectedPins.value) {
    const pin = headerPins.value.find(item => item.bcm === bcm)
    if (!pin || !pinAvailable(pin, chosenDevice.value, compatiblePins.length)) break
    compatiblePins.push(bcm)
  }
  pinText.value = compatiblePins.join(', ')
  pluginOptions.value = defaultsFor(next)
}
watch([() => route.query.add, componentTypes], ([requested, types]) => {
  if (typeof requested !== 'string' || !deviceKinds.value.some(item => item.kind === requested)) return
  if (deviceModalOpen.value) return
  closeDeviceModal()
  addingInterface.value = !!deviceKinds.value.find(item => item.kind === requested)?.hardware_interface
  changeDeviceKind(requested)
  deviceModalOpen.value = true
  void navigateTo({ path: '/hardware', replace: true })
}, { immediate: true })
function pinTitle(pin: { physical: number; bcm: number | null; label: string; functions: string[] }) {
  const assigned = pinUsers(pin.bcm).map(device => device.name).join(', ')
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
function removeDevice(device: Device) { void run(() => store.deleteDevice(device.id)) }
</script>

<template>
  <div>
          <div class="mb-6 flex flex-wrap items-end justify-between gap-4"><div><p class="eyebrow">{{ $t('hardwareWorkspace') }}</p><h2 class="mt-1 text-2xl font-semibold">{{ $t('pinStudio') }}</h2><p class="mt-2 text-sm text-slate-400">{{ $t('clickAnyAvailableGpioToAddA') }}</p></div><div class="flex flex-wrap items-center justify-end gap-3"><button type="button" class="btn-secondary" @click="openCreate()">{{ $t('addComponent') }}</button><div class="rounded-xl border border-white/[.08] bg-white/[.025] px-4 py-2.5 text-right"><p class="text-[10px] uppercase tracking-wider text-slate-500">{{ $t('selectedBoard') }}</p><p class="mt-1 text-sm font-semibold">{{ store.board?.name || (error ? $t('boardUnavailable') : $t('loading2')) }}</p></div></div></div>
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
              <div v-if="devices.length" class="grid gap-3 md:grid-cols-2 2xl:grid-cols-3"><article v-for="device in devices" :key="device.id" class="device-card"><div class="flex items-start justify-between gap-2"><div class="min-w-0"><p class="truncate text-sm font-semibold">{{ device.name }}</p><p class="mt-1 text-[10px] uppercase tracking-wider text-slate-500">{{ definitionFor(device)?.name || $t('hardware') }} · {{ device.pins?.length ? `BCM ${(device.pins || [device.pin]).join(', ')}` : definitionFor(device)?.interface.toUpperCase() || $t('hardware') }}</p></div><div class="flex gap-3"><button class="text-[10px] text-emerald-200 hover:text-emerald-100" @click="openEdit(device)">{{ $t('edit') }}</button><button class="text-[10px] text-slate-500 hover:text-rose-300" @click="removeDevice(device)">{{ $t('remove') }}</button></div></div><SharedI2cPins v-if="!device.connection && definitionFor(device)?.interface === 'i2c' && !device.pins?.length" :device="device" class="mt-3" />
                <div class="mt-5 flex items-center justify-between gap-2"><span class="min-w-0 wrap-anywhere text-sm"
                  :class="[
                    'outputs' in (definitionFor(device)?.status ?? {}) && 'whitespace-pre-wrap',
                    device.error || device.sensor_error ? 'text-rose-300' : (device.ports?.value ?? device.value) ? 'text-emerald-200' : 'text-slate-300',
                  ]">{{ statusText($t, device, store.board) }}</span></div>
                <div v-if="definitionFor(device)?.controls?.length" class="mt-3 flex flex-wrap items-start gap-2">
                  <PluginQuickControl v-for="(control, index) in definitionFor(device)?.controls"
                    :key="index" :device="device" :control="control" />
                </div>
                <PluginControls v-if="device.definition" :device="device" />
                  <NuxtLink v-if="exportedDevicePorts(store.board, device).length" :to="{ path: '/history', query: { device: device.id } }" class="mt-3 inline-block text-xs text-emerald-300 hover:underline">
                    {{ $t('outputHistory') }}
                  </NuxtLink>
                </article></div>
              <div v-else class="empty-state py-8"><p class="font-medium">{{ $t('noDevicesConfigured') }}</p><p class="mt-1 text-xs text-slate-500">{{ $t('useThePinStudioToAddYour') }}</p></div>
              <p v-if="flash" role="status" class="mt-3 text-xs text-slate-300">{{ flash }}</p>
            </section>

            <aside class="panel"><p class="eyebrow">{{ $t('pinMap') }}</p><h3 class="section-title mt-1">{{ $t('boardConnections') }}</h3><p class="mt-3 text-sm leading-relaxed text-slate-400">{{ $t('theSingleLegendAboveTheBoardExplains') }}</p><p class="mt-4 rounded-xl border border-fuchsia-300/10 bg-fuchsia-300/[.04] p-3 text-xs leading-relaxed text-slate-400">{{ $t('physicalHeaderPins27And28Are') }}</p></aside>
          </div>
        <section class="panel mt-6 space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="text-lg font-semibold">{{ $t('hardwareInterfaces') }}</h2>
            <button type="button" class="btn-secondary"
              @click="openCreate(true)">{{ $t('addHardwareInterface') }}</button>
          </div>
          <template v-for="parent in interfaces" :key="parent.id">
            <HardwarePinout v-if="definitionFor(parent)?.hardware_interface" :name="parent.name"
              :hardware="definitionFor(parent)!.hardware_interface!" :wires="wiresFor(parent)" />
          </template>
        </section>
  </div>

        <div v-if="deviceModalOpen" class="fixed inset-0 z-[80] grid place-items-center bg-black/75 p-4 backdrop-blur-sm" @click.self="!busy && closeDeviceModal()" @keydown.esc="!busy && closeDeviceModal()"><section class="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-white/10 bg-dialog p-5 shadow-2xl sm:p-7" role="dialog" aria-modal="true" aria-labelledby="device-dialog-title"><div class="mb-5 flex items-start justify-between"><div><p class="eyebrow">{{ editingDeviceId ? $t('editConnection') : chosenDevice?.pins === 0 ? $t('hardware') : $t('gpioSetup') }}</p><h2 id="device-dialog-title" class="mt-1 text-xl font-semibold">{{ editingDeviceId ? $t('editDevice') : $t('configureComponent') }}</h2></div><button type="button" class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5" :aria-label="$t('closeDialog')" :disabled="busy" @click="closeDeviceModal">×</button></div><form class="space-y-4" data-select-overlay :aria-busy="busy" @submit.prevent="submitDevice">
          <div v-if="!editingDeviceId" class="field-label">
            {{ $t('componentType') }}
            <AppSelect v-model:search="deviceSearch" :model-value="kind" :options="deviceTypeOptions"
              :search-options="matchingDeviceOptions" :label="$t('componentType')" :placeholder="$t('searchPlugins')"
              @change="kind !== $event && changeDeviceKind($event)" />
          </div>
          <div v-else class="rounded-xl border border-white/[.07] bg-white/[.025] px-3 py-2 text-xs uppercase tracking-wider text-slate-400">{{ chosenDevice?.name || kind }}</div><p class="-mt-2 text-xs leading-relaxed text-slate-500">{{ chosenDevice?.description }}</p><label class="field-label">{{ $t('deviceName') }}<input v-model="name" required maxlength="100" :aria-invalid="duplicateName || undefined" class="field-control" :placeholder="chosenDevice?.name || $t('myDevice')"><span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span></label>
          <div v-if="connectedTerminals.length" class="field-label">
            {{ $t('connectedThrough') }}
            <AppSelect :model-value="interfaceId" :label="$t('connectedThrough')" :options="interfaceOptions"
              @change="changeInterface" />
            <span v-if="!supportsDirectConnection && !compatibleInterfaces.length" class="text-xs text-amber-200">
              {{ $t('noCompatibleHardwareInterface') }}
            </span>
          </div>
          <template v-if="parentInterface">
            <div v-for="terminal in connectedTerminals" :key="terminal.id" class="field-label">
              {{ terminal.label }}
              <AppSelect :model-value="terminalMap[terminal.id] ?? ''" :label="terminal.label"
                :options="endpointOptions(terminal, parentInterface)" required
                @update:model-value="terminalMap[terminal.id] = $event" />
            </div>
            <HardwarePinout v-if="definitionFor(parentInterface)?.hardware_interface" :name="parentInterface.name"
              :hardware="definitionFor(parentInterface)!.hardware_interface!" :wires="wiresFor(parentInterface, true)" />
          </template>
          <details v-if="chosenDevice?.setup_help" :key="kind" :open="!editingDeviceId" class="rounded-xl border border-white/[.08] p-3">
            <summary class="cursor-pointer text-sm font-medium text-slate-200">{{ pluginText(chosenDevice.setup_help.title) }}</summary>
            <p class="mt-2 text-sm leading-relaxed text-slate-400">{{ pluginText(chosenDevice.setup_help.description) }}</p>
            <div v-if="chosenDevice.setup_help.links.length" class="mt-2 flex flex-wrap gap-x-4 gap-y-2 text-sm text-emerald-200">
              <a v-for="link in chosenDevice.setup_help.links" :key="link.url" :href="link.url" :download="link.download"
                :target="link.download ? undefined : '_blank'" rel="noopener noreferrer" class="hover:underline">{{ pluginText(link.label) }}</a>
            </div>
          </details>
          <HardwarePinout v-if="chosenDevice?.hardware_interface" :name="chosenDevice.name" :hardware="chosenDevice.hardware_interface" :wires="upstreamWires(chosenDevice, parentInterface, terminalMap)" />
          <div v-if="!interfaceId && chosenDevice?.pins !== 0" class="rounded-xl border border-white/[.07] bg-inset/20 p-4"><div class="flex items-center justify-between"><span class="text-sm font-medium text-slate-200">{{ $t('selectGpioPins') }}</span><span class="text-xs text-slate-400">{{ pinsCount }} / {{ chosenDevice?.pins ?? 1 }}</span></div><p class="mt-1 text-xs text-slate-500">{{ pinSelectionHint }}</p><p v-for="warning in pinWarnings" :key="warning" class="mt-1 text-xs text-amber-200">{{ warning }}</p><div class="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-4"><button v-for="pin in selectablePins" :key="pin.bcm" type="button" class="rounded-lg border px-2 py-2 text-xs transition" :class="selectedPins.includes(pin.bcm!) ? 'border-emerald-300/50 bg-emerald-300/15 text-emerald-100' : 'border-white/10 bg-white/[.025] text-slate-300 hover:border-emerald-300/30'" @click="selectPin(pin.bcm!)">{{ pinButtonLabel(pin.bcm!) }}</button></div><p v-if="!softwarePwmUnavailable && selectablePins.length === 0" class="mt-3 text-xs text-amber-200/70">{{ $t('noCompatibleFreeGpioPinsRemainFor') }}</p></div>
<SharedI2cPins v-if="!interfaceId && chosenDevice?.interface === 'i2c' && chosenDevice.pins === 0" :device="editingDevice"
  class="rounded-xl border border-white/[.08] p-3" />
<PluginPanel v-if="chosenDevice?.panels?.setup" :key="kind + (editingDeviceId || '')" :url="chosenDevice.panels.setup"
  :kind="kind" mode="setup" :device="devices.find(device => device.id === editingDeviceId)" :options="pluginOptions"
  @draft="pluginOptions = $event" @valid="validPanel = $event" />
<PluginFields v-else-if="chosenDevice" v-model="pluginOptions" :schema="chosenDevice.options_schema || []"
  :configured-secrets="editingDevice?.configured_secret_options" />
<details v-if="chosenDevice?.bundled" class="rounded-xl border border-white/[.08] p-3">
  <summary class="cursor-pointer text-xs font-medium text-slate-300">{{ $t('advancedDeviceOptions') }}</summary>
  <textarea v-model="optionsText" rows="4" spellcheck="false" class="mt-3 w-full rounded-lg border border-white/[.06] bg-canvas p-2 font-mono text-xs text-slate-200" placeholder="{}" />
  <p class="mt-2 text-[10px] leading-relaxed text-slate-500">{{ $t('advancedDeviceOptionsHelp', { empty: '{}' }) }}</p>
</details>
<p v-if="saveError" role="alert" class="wrap-anywhere rounded-xl border border-rose-400/25 bg-rose-400/[.07] px-4 py-3 text-sm text-rose-200">{{ saveError }}</p>
<p v-if="setupComplete" role="status" class="text-sm text-emerald-200">{{ $t('hardwareSetupCompleted') }}</p>
<div class="flex flex-wrap justify-end gap-3">
  <button type="button" class="rounded-xl border border-white/10 px-4 py-3 text-sm text-slate-300" :disabled="busy" @click="closeDeviceModal">{{ $t('cancel') }}</button>
  <button type="submit" :disabled="!canSave" class="rounded-xl bg-emerald-300 px-5 py-3 text-sm font-bold text-slate-950 disabled:cursor-not-allowed disabled:opacity-40">{{ editingDeviceId ? $t('saveChanges') : $t('addComponent') }}</button>
  <button v-for="action in chosenDevice?.setup_help?.actions" :key="action.name" type="submit"
    :data-setup-action="action.name" :disabled="!canSave"
    class="rounded-xl border border-emerald-300/40 px-4 py-3 text-sm font-semibold text-emerald-200 disabled:opacity-40">
    {{ runningSetupAction === action.name ? $t('running2') : pluginText(action.label) }}
  </button>
</div></form></section></div>

</template>
