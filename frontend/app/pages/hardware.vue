<script setup lang="ts">
import { definitionFor as deviceDefinition, deviceNameTaken, hardwarePinCapability, usePinpilot, usesDataSourcesPage, usesPin, type Device, type DeviceDefinition, type HardwarePinConnection, type PluginSetupAction, type PluginText } from '~/composables/usePinpilot'

const { locale, t } = useI18n()
const { ask } = useAppConfirm()

function pluginText(text: PluginText) {
  return typeof text === 'string' ? text : text[locale.value] ?? text.en
}

const store = usePinpilot()
const route = useRoute()

const deviceKinds = computed(() => store.board?.devices || [])
function gpioSignalLabel(index: number) {
  const label = chosenDevice.value?.pin_ui?.labels?.[index]
  const role = requiredPinRoles.value[index]
  if (label) return pinMessage(label)
  return role === 'software_pwm' ? 'PWM' : role?.replace(/^(i2c|spi)_/, '').toUpperCase()
}
const devices = computed(() => store.devices.filter(device => !usesDataSourcesPage(device, store.board)))
function occupiesGpio(device: Device, bcm: number) {
  return usesPin(device, bcm) || !!device.upstream_pins?.includes(bcm)
}
function usedBy(bcm: number) { return devices.value.find(device => occupiesGpio(device, bcm)) }
const error = toRef(store, 'error')
const kind = ref('')
const name = ref('')
const interfaceId = ref('')
const interfacePin = ref('')
const terminalMap = ref<Record<string, string>>({})
const addingInterface = ref(false)
const interfaces = computed(() => devices.value.filter(device => definitionFor(device)?.hardware_interface))
const attachedDevices = computed(() => devices.value.filter(device => !definitionFor(device)?.hardware_interface))
const parentInterface = computed(() => interfaces.value.find(device => device.id === interfaceId.value))
const parentPinout = computed(() => parentInterface.value && definitionFor(parentInterface.value)?.hardware_interface)
const interfacePinLabel = computed(() => {
  const parent = parentInterface.value
  if (!parent || !interfacePin.value) return ''
  if (kind.value) return parent.name
  const pin = parentPinout.value?.pins.find(pin => pin.id === interfacePin.value)
  return `${parent.name} · ${pin?.label ?? interfacePin.value}`
})
const connectedTerminals = computed(() => chosenDevice.value?.terminals || [])
const activeTerminalId = ref('')
const activeTerminal = computed(() => connectedTerminals.value.find(terminal => terminal.id === activeTerminalId.value)
  ?? connectedTerminals.value.find(terminal => !terminalMap.value[terminal.id]) ?? connectedTerminals.value[0])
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
function hasCompatiblePins(endpoints: ReturnType<typeof freeEndpoints>, terminals: NonNullable<DeviceDefinition['terminals']>) {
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
  return terminals.every(terminal => assign(terminal.capability, new Set()))
}
const compatibleInterfaces = computed(() => interfaces.value.filter(device => canUseParent(device)
  && (device.available !== false || device.id === interfaceId.value) && connectedTerminals.value.length > 0
  && hasCompatiblePins(freeEndpoints(device), connectedTerminals.value)))
const supportsDirectConnection = computed(() => !connectedTerminals.value.length
  || !!chosenDevice.value?.pins || !!chosenDevice.value?.hardware_interface || chosenDevice.value?.interface === 'i2c')
const interfaceOptions = computed(() => [
  { value: '', label: t(supportsDirectConnection.value ? 'raspberryPiHeader' : 'chooseHardwareInterface') },
  ...compatibleInterfaces.value.map(parent => ({ value: parent.id, label: parent.name })),
])
const connectionComplete = computed(() => interfaceId.value
  ? connectedTerminals.value.length > 0 && connectedTerminals.value.every(terminal =>
    endpointsFor(terminal).some(endpoint => endpoint.id === terminalMap.value[terminal.id]))
  : supportsDirectConnection.value && (usesI2cPinPicker.value ? !!selectedI2cRoute.value : pinsCount.value === chosenDevice.value?.pins))
function endpointsFor(terminal: (typeof connectedTerminals.value)[number]) {
  const parent = parentInterface.value
  if (!parent) return []
  const endpoints = freeEndpoints(parent)
  const mapped = new Set(Object.entries(terminalMap.value).filter(([id]) => id !== terminal.id).map(([, endpoint]) => endpoint))
  const mappedPins = new Set(endpoints.filter(endpoint => mapped.has(endpoint.id)).map(endpoint => endpoint.pin))
  return endpoints.filter(endpoint => endpoint.capabilities.includes(terminal.capability) && !mappedPins.has(endpoint.pin))
}
const activeEndpoints = computed(() => activeTerminal.value ? endpointsFor(activeTerminal.value) : [])
const interfacePinControls = computed(() => {
  const endpointPins = new Set(parentPinout.value?.endpoints.map(endpoint => endpoint.pin))
  const availablePins = new Set(activeEndpoints.value.map(endpoint => endpoint.pin))
  const selected = terminalPin(activeTerminal.value?.id)
  return Object.fromEntries((parentPinout.value?.pins ?? []).filter(pin => endpointPins.has(pin.id)).map(pin => {
    const label = t('hardwareBoardPin', [pin.label, pin.position])
    return [pin.id, { disabled: !availablePins.has(pin.id), pressed: selected?.id === pin.id, title: label, label }]
  }))
})
function terminalPin(terminalId?: string) {
  const pinout = parentPinout.value
  const endpoint = terminalId && pinout?.endpoints.find(item => item.id === terminalMap.value[terminalId])
  return endpoint ? pinout?.pins.find(pin => pin.id === endpoint.pin) : undefined
}
function selectInterfacePin(pin: string) {
  const terminal = activeTerminal.value
  const endpoint = activeEndpoints.value.find(item => item.pin === pin)
  if (!terminal || !endpoint) return
  if (terminalPin(terminal.id)?.id === pin) {
    delete terminalMap.value[terminal.id]
    activeTerminalId.value = terminal.id
    return
  }
  terminalMap.value[terminal.id] = endpoint.id
  activeTerminalId.value = connectedTerminals.value.find(item => !terminalMap.value[item.id])?.id ?? terminal.id
}
function changeInterface(next: string) {
  if (next === interfaceId.value) return
  interfaceId.value = next
  terminalMap.value = {}
  pinText.value = ''
}
function upstreamWires(spec: ReturnType<typeof definitionFor>, parent: Device | undefined, mapping: Record<string, string>): Record<string, HardwarePinConnection> {
  const hardware = parent && definitionFor(parent)?.hardware_interface
  return Object.fromEntries((spec?.terminals || []).flatMap(terminal => {
    const endpoint = hardware?.endpoints.find(item => item.id === mapping[terminal.id])
    const pin = endpoint && hardware?.pins.find(item => item.id === endpoint.pin)
    return terminal.pin && pin && parent
      ? [[terminal.pin, { label: `${parent.name} · ${pin.label}`, capability: terminal.capability }]]
      : []
  }))
}
function wiresFor(parent: Device, draft = false) {
  const definition = definitionFor(parent)
  const hardware = definition?.hardware_interface
  if (!hardware) return {}
  const upstream = interfaces.value.find(item => item.id === parent.connection?.interface_id)
  const wires = upstreamWires(definition, upstream, parent.connection?.terminals || {})
  hardware.upstream?.forEach((pin, index) => {
    const gpio = (parent.upstream_pins || parent.pins)?.[index]
    if (gpio !== undefined) wires[pin] = { label: `GPIO ${gpio}`, capability: hardwarePinCapability(parent, definition, gpio, true) }
  })
  function add(label: string, spec: ReturnType<typeof definitionFor>, map: Record<string, string>) {
    for (const [terminalId, id] of Object.entries(map)) {
      const pin = hardware?.endpoints.find(endpoint => endpoint.id === id)?.pin
      const terminal = spec?.terminals?.find(item => item.id === terminalId)
      if (pin) wires[pin] = { label: `${label} · ${terminal?.label ?? terminalId}`, capability: terminal?.capability }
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
const componentTypeField = ref<HTMLElement | null>(null)
const editingDeviceId = ref<string | null>(null)
const busy = ref(false)
const runningSetupAction = ref('')
const flash = ref('')
const saveError = ref('')
const setupComplete = ref(false)
const validPanel = ref(true)
function definitionFor(device: Device) { return deviceDefinition(store.board, device) }
const pinBindings = computed(() => {
  const bindings = new Map<string, Record<string, string>>()
  const parent = parentInterface.value
  if (!interfacePin.value || !parent || parent.available === false) return bindings
  const endpoints = freeEndpoints(parent)
  const clicked = endpoints.filter(endpoint => endpoint.pin === interfacePin.value)
  const remaining = endpoints.filter(endpoint => endpoint.pin !== interfacePin.value)
  for (const component of deviceKinds.value) {
    if (usesDataSourcesPage(component) || !component.terminals?.length) continue
    for (const terminal of component.terminals) {
      const endpoint = clicked.find(item => item.capabilities.includes(terminal.capability))
      if (endpoint && hasCompatiblePins(remaining, component.terminals.filter(item => item !== terminal))) {
        bindings.set(component.kind, { [terminal.id]: endpoint.id })
        break
      }
    }
  }
  return bindings
})
const componentTypes = computed(() => deviceKinds.value.filter(device => !usesDataSourcesPage(device)
  && (interfacePin.value ? pinBindings.value.has(device.kind) : !!device.hardware_interface === addingInterface.value)))
const { search: deviceSearch, matches: matchingDevices } = usePluginSearch(componentTypes)
const deviceTypeOptions = computed(() => componentTypes.value.map(device => ({ value: device.kind, label: device.name })))
const matchingDeviceOptions = computed(() => matchingDevices.value.map(device => ({ value: device.kind, label: device.name })))
const headerPins = computed(() => store.board?.pins || [])
const chosenDevice = computed(() => store.board?.devices.find(device => device.kind === kind.value))
const selectedPins = computed(() => pinText.value.split(',').map(value => value.trim()).filter(Boolean).map(Number).filter(Number.isInteger))
const pinsCount = computed(() => selectedPins.value.length)
const editingDevice = computed(() => devices.value.find(device => device.id === editingDeviceId.value))
const usesI2cPinPicker = computed(() => kind.value === 'lcd1602_pcf8574' && !interfaceId.value)
const gpioPinCount = computed(() => usesI2cPinPicker.value ? 2 : chosenDevice.value?.pins ?? 0)
const requiredPinRoles = computed(() => usesI2cPinPicker.value ? ['i2c_sda', 'i2c_scl'] : chosenDevice.value?.pin_roles || [])
const showBoardPinout = computed(() => !interfaceId.value && supportsDirectConnection.value && gpioPinCount.value > 0)
const showSharedI2cPins = computed(() => !interfaceId.value && chosenDevice.value?.interface === 'i2c' && gpioPinCount.value === 0)
const i2cRoutes = computed(() => {
  const routes = [...(store.board?.i2c_routes ?? [])]
  const saved = editingDevice.value
  const [sda, scl] = saved?.shared_i2c_pins ?? []
  const bus = saved?.options?.bus ?? 1
  if (sda !== undefined && scl !== undefined && !routes.some(route => route.bus === bus)) {
    routes.push({ bus, pins: [sda, scl] })
  }
  return routes.filter(route => route.pins.every(bcm => store.devices.every(device =>
    device.id === editingDeviceId.value || !occupiesGpio(device, bcm) ||
    ((device.options?.bus ?? 1) === route.bus && route.pins.every((pin, index) => device.shared_i2c_pins?.[index] === pin))
  )))
})
const selectedI2cRoute = computed(() => i2cRoutes.value.find(route =>
  route.pins.length === pinsCount.value && route.pins.every((pin, index) => pin === selectedPins.value[index])))
const hasPinout = computed(() => showBoardPinout.value || showSharedI2cPins.value
  || !!chosenDevice.value?.hardware_interface || !!(parentPinout.value && activeTerminal.value))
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
  if (pin.kind !== 'gpio' || pin.reserved || bcm === null || !spec) return false
  if (spec.kind === 'lcd1602_pcf8574') {
    return i2cRoutes.value.some(route => route.pins[index] === bcm
      && selectedPins.value.slice(0, index).every((selected, slot) => route.pins[slot] === selected))
  }
  if (index >= spec.pins) return false
  const role = spec.pin_roles?.[index]
  if (role && role !== 'digital' && !pin.functions.includes(role)) return false
  const fixed = spec.pin_constraints?.fixed_bcm
  if (fixed && bcm !== fixed[index]) return false
  const owners = store.devices.filter(device => device.id !== editingDeviceId.value && occupiesGpio(device, bcm))
  return owners.every(device => fixed && role?.startsWith('i2c_') && device.shared_i2c_pins?.includes(bcm))
}
const selectablePins = computed(() => headerPins.value.flatMap(pin =>
  pin.bcm !== null && (selectedPins.value.includes(pin.bcm) || pinAvailable(pin)) ? [pin.bcm] : []
))
const draftGpioWires = computed(() => Object.fromEntries(selectedPins.value.flatMap((bcm, index) => {
  const label = gpioSignalLabel(index)
  return label ? [[String(bcm), { label, capability: requiredPinRoles.value[index] }]] : []
})))

watch(kind, () => { validPanel.value = true })
watch([kind, interfaceId], () => { activeTerminalId.value = '' })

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
    const route = usesI2cPinPicker.value ? selectedI2cRoute.value : undefined
    if (route) options = { ...options, bus: route.bus, sda_gpio: route.pins[0], scl_gpio: route.pins[1] }
    const payload = { name: name.value.trim(), kind: kind.value, ...(interfaceId.value ? { connection: { interface_id: interfaceId.value, terminals: terminalMap.value } } : { pins: route ? [] : selectedPins.value }), options }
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
  pinText.value = !usesI2cPinPicker.value && pin && pinAvailable(pin, chosenDevice.value, 0) ? String(bcm) : ''
  deviceModalOpen.value = true
}
async function openInterfacePin(parent: Device, pin: string) {
  const endpoints = definitionFor(parent)?.hardware_interface?.endpoints
  const ids = new Set(endpoints?.filter(endpoint => endpoint.pin === pin).map(endpoint => endpoint.id))
  const child = devices.value.find(device => device.connection?.interface_id === parent.id
    && Object.values(device.connection.terminals).some(endpoint => ids.has(endpoint)))
  if (child) { openEdit(child); return }
  if (!ids.size || parent.available === false) return
  closeDeviceModal()
  interfaceId.value = parent.id
  interfacePin.value = pin
  deviceModalOpen.value = true
  await nextTick()
  componentTypeField.value?.querySelector('input')?.focus()
}
function openCreate(hardwareInterface = false) {
  closeDeviceModal()
  addingInterface.value = hardwareInterface
  deviceModalOpen.value = true
}
function openEdit(device: Device) {
  saveError.value = ''
  setupComplete.value = false
  interfacePin.value = ''
  addingInterface.value = !!definitionFor(device)?.hardware_interface
  interfaceId.value = device.connection?.interface_id || ''
  terminalMap.value = { ...device.connection?.terminals }
  editingDeviceId.value = device.id; kind.value = device.kind; name.value = device.name
  const pins = usesI2cPinPicker.value ? device.shared_i2c_pins : device.pins || [device.pin]
  pinText.value = pins?.join(', ') ?? ''
  const details = device.options || {}
  pluginOptions.value = defaultsFor(kind.value, details)
  optionsText.value = JSON.stringify(Object.fromEntries(Object.entries(details).filter(([key]) => !(chosenDevice.value?.options_schema || []).some(field => field.name === key))), null, 2); deviceModalOpen.value = true
}
function closeDeviceModal() { addingInterface.value = false; interfacePin.value = ''; interfaceId.value = ''; terminalMap.value = {}; kind.value = ''; deviceModalOpen.value = false; deviceSearch.value = ''; editingDeviceId.value = null; name.value = ''; pinText.value = ''; optionsText.value = '{}'; pluginOptions.value = {}; saveError.value = ''; setupComplete.value = false }
function defaultsFor(deviceKind: string, current: Record<string, any> = {}) {
  const spec = deviceKinds.value.find(device => device.kind === deviceKind)
  return Object.fromEntries((spec?.options_schema || []).map((field: any) => [field.name, current[field.name] ?? field.default]))
}
function changeDeviceKind(next: string) {
  if (interfacePin.value) {
    const binding = pinBindings.value.get(next)
    if (!binding) return
    kind.value = next
    terminalMap.value = { ...binding }
    pluginOptions.value = defaultsFor(next)
    return
  }
  interfaceId.value = ''; terminalMap.value = {}
  kind.value = next
  const compatiblePins: number[] = []
  for (const bcm of usesI2cPinPicker.value ? [] : selectedPins.value) {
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
function removeDevice(device: Device) { void run(() => store.deleteDevice(device.id)) }
</script>

<template>
  <div>
    <header class="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div>
        <p class="eyebrow">{{ $t('hardwareWorkspace') }}</p>
        <h2 class="mt-1 text-2xl font-semibold">{{ $t('pinStudio') }}</h2>
      </div>
      <div class="flex flex-wrap gap-2">
        <button type="button" class="rounded-xl border border-white/10 bg-inset px-4 py-2.5 text-sm font-medium hover:border-emerald-300/40" @click="openCreate(true)">{{ $t('addHardwareInterface') }}</button>
        <button type="button" class="rounded-xl bg-emerald-300 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-200" @click="openCreate()">{{ $t('addComponent') }}</button>
      </div>
    </header>

    <section class="panel mb-6">
      <div class="section-head">
        <div>
          <h3 class="section-title">{{ $t('hardwareWiring') }}</h3>
          <p class="mt-1 text-sm text-slate-400">{{ $t('hardwareWiringHint') }}</p>
        </div>
      </div>
      <HardwareWiring v-if="store.board" :board="store.board" :devices="devices" @pin="openPin" @interface-pin="openInterfacePin">
        <template #actions="{ device }">
          <div class="flex shrink-0 gap-2">
            <button type="button" class="device-action" @click="openEdit(device)">{{ $t('edit') }}</button>
            <button type="button" class="device-action" @click="removeDevice(device)">{{ $t('remove') }}</button>
          </div>
        </template>
        <template #details="{ device }">
          <HardwareDeviceControls v-if="definitionFor(device)?.hardware_interface" :board="store.board" :device="device" />
        </template>
      </HardwareWiring>
      <p v-else class="text-sm text-slate-400">{{ error ? $t('boardUnavailable') : $t('loading2') }}</p>
      <p v-if="flash" role="status" class="mt-3 text-xs text-slate-300">{{ flash }}</p>
    </section>

    <section class="panel">
      <div class="section-head">
        <div>
          <p class="eyebrow">{{ $t('attachedHardware') }}</p>
          <h3 class="section-title">{{ $t('deviceLibrary') }} <span class="ml-2 text-sm font-normal text-slate-500">{{ attachedDevices.length }}</span></h3>
        </div>
      </div>
      <div v-if="attachedDevices.length" class="grid gap-3 md:grid-cols-2 2xl:grid-cols-3">
        <article v-for="device in attachedDevices" :key="device.id" class="device-card">
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="break-words text-sm font-semibold">{{ device.name }}</p>
              <p class="mt-1 text-xs text-slate-400">{{ definitionFor(device)?.name || $t('hardware') }}</p>
            </div>
            <div class="flex shrink-0 gap-2">
              <button type="button" class="device-action" @click="openEdit(device)">{{ $t('edit') }}</button>
              <button type="button" class="device-action" @click="removeDevice(device)">{{ $t('remove') }}</button>
            </div>
          </div>
          <SharedI2cPins v-if="!device.connection && definitionFor(device)?.interface === 'i2c' && !device.pins?.length"
            :device="device" class="mt-3" />
          <HardwareDeviceControls :board="store.board" :device="device" />
        </article>
      </div>
      <div v-else class="empty-state py-8">
        <p class="font-medium">{{ $t('noDevicesConfigured') }}</p>
        <p class="mt-1 text-xs text-slate-500">{{ $t('useThePinStudioToAddYour') }}</p>
      </div>
    </section>
  </div>

  <div v-if="deviceModalOpen" class="fixed inset-0 z-[80] grid place-items-center bg-black/75 p-4 backdrop-blur-sm"
    @click.self="!busy && closeDeviceModal()" @keydown.esc="!busy && closeDeviceModal()">
    <section class="flex max-h-[92dvh] w-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl"
      :class="hasPinout ? 'max-w-6xl' : 'max-w-2xl'" role="dialog" aria-modal="true" aria-labelledby="device-dialog-title">
      <header class="flex shrink-0 items-start justify-between gap-4 border-b border-white/10 px-5 py-4 sm:px-7">
        <div>
          <p class="eyebrow">{{ editingDeviceId ? $t('editConnection') : interfacePinLabel || $t(chosenDevice?.pins === 0 ? 'hardware' : 'gpioSetup') }}</p>
          <h2 id="device-dialog-title" class="mt-1 text-xl font-semibold">{{ editingDeviceId ? $t('editDevice') : $t('configureComponent') }}</h2>
        </div>
        <button type="button" class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5"
          :aria-label="$t('closeDialog')" :disabled="busy" @click="closeDeviceModal">×</button>
      </header>
      <form class="flex min-h-0 flex-col" data-select-overlay :aria-busy="busy" @submit.prevent="submitDevice">
        <div class="min-h-0 overflow-y-auto"
          :class="hasPinout && 'lg:grid lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] lg:overflow-hidden'">
          <div class="min-w-0 space-y-4 px-5 py-4 sm:px-7" :class="hasPinout && 'lg:overflow-y-auto'">
            <div v-if="!editingDeviceId" ref="componentTypeField" class="field-label">
              {{ $t('componentType') }}
              <AppSelect v-model:search="deviceSearch" :model-value="kind" :options="deviceTypeOptions"
                :search-options="matchingDeviceOptions" :label="$t('componentType')" :placeholder="$t('searchPlugins')"
                :empty-search-label="interfacePin && !componentTypes.length ? $t('noCompatibleDevicesForPin') : undefined"
                @change="kind !== $event && changeDeviceKind($event)" />
            </div>
            <div v-else class="rounded-xl border border-white/[.07] bg-white/[.025] px-3 py-2 text-xs uppercase tracking-wider text-slate-400">{{ chosenDevice?.name || kind }}</div>
            <p v-if="chosenDevice?.description" class="-mt-2 text-xs leading-relaxed text-slate-500">{{ chosenDevice.description }}</p>
            <label v-if="!interfacePin || chosenDevice" class="field-label">
              {{ $t('deviceName') }}
              <input v-model="name" required maxlength="100" :aria-invalid="duplicateName || undefined"
                class="field-control" :placeholder="chosenDevice?.name || $t('myDevice')">
              <span v-if="duplicateName" class="text-xs text-rose-300">{{ $t('deviceNameTaken') }}</span>
            </label>
            <div v-if="connectedTerminals.length && !interfacePin" class="field-label">
              {{ $t('connectedThrough') }}
              <AppSelect :model-value="interfaceId" :label="$t('connectedThrough')" :options="interfaceOptions"
                @change="changeInterface" />
              <span v-if="!supportsDirectConnection && !compatibleInterfaces.length" class="text-xs text-amber-200">
                {{ $t('noCompatibleHardwareInterface') }}
              </span>
            </div>
            <details v-if="chosenDevice?.setup_help" :key="kind" :open="!editingDeviceId" class="rounded-xl border border-white/[.08] p-3">
              <summary class="cursor-pointer text-sm font-medium text-slate-200">{{ pluginText(chosenDevice.setup_help.title) }}</summary>
              <p class="mt-2 text-sm leading-relaxed text-slate-400">{{ pluginText(chosenDevice.setup_help.description) }}</p>
              <div v-if="chosenDevice.setup_help.links.length" class="mt-2 flex flex-wrap gap-x-4 gap-y-2 text-sm text-emerald-200">
                <a v-for="link in chosenDevice.setup_help.links" :key="link.url" :href="link.url" :download="link.download"
                  :target="link.download ? undefined : '_blank'" rel="noopener noreferrer" class="hover:underline">{{ pluginText(link.label) }}</a>
              </div>
            </details>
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
          </div>
          <div v-if="hasPinout" class="min-w-0 space-y-4 border-t border-white/10 px-5 py-4 sm:px-7 lg:overflow-y-auto lg:border-l lg:border-t-0">
            <div v-if="parentInterface && parentPinout && activeTerminal" class="space-y-2">
              <div v-if="connectedTerminals.length > 1" class="flex flex-wrap gap-2">
                <button v-for="terminal in connectedTerminals" :key="terminal.id" type="button" class="device-action"
                  :class="{ 'device-action-on': terminal.id === activeTerminal.id }"
                  :aria-pressed="terminal.id === activeTerminal.id" @click="activeTerminalId = terminal.id">
                  {{ terminal.label }}<span v-if="terminalMap[terminal.id]"> · {{ terminalPin(terminal.id)?.label }}</span>
                </button>
              </div>
              <p class="text-sm text-slate-400" aria-live="polite">{{ $t('hardwareAssignPinTo', [activeTerminal.label]) }}</p>
              <HardwarePinout :name="parentInterface.name" :hardware="parentPinout" :wires="wiresFor(parentInterface, true)"
                :pin-controls="interfacePinControls" @pin="selectInterfacePin" />
            </div>
            <div v-if="store.board && chosenDevice && showBoardPinout" class="space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-sm font-medium text-slate-200">{{ $t('selectGpioPins') }}</span>
                <span class="text-xs text-slate-400">{{ pinsCount }} / {{ gpioPinCount }}</span>
              </div>
              <p class="text-xs text-slate-400">{{ pinSelectionHint }}</p>
              <p v-if="!softwarePwmUnavailable && pinsCount < gpioPinCount && gpioSignalLabel(pinsCount)" class="text-sm text-slate-400">
                {{ $t('hardwareAssignPinTo', [gpioSignalLabel(pinsCount)]) }}
              </p>
              <BoardPinout :board="store.board" :selectable-pins="selectablePins" :selected-pins="selectedPins"
                :wires="draftGpioWires" @pin="selectPin" />
              <p v-for="warning in pinWarnings" :key="warning" class="text-xs text-amber-200">{{ warning }}</p>
              <p v-if="!softwarePwmUnavailable && pinsCount < gpioPinCount && selectablePins.length === pinsCount" class="text-xs text-amber-200/70">
                {{ $t(usesI2cPinPicker ? 'hardwareNoI2cRoute' : 'noCompatibleFreeGpioPinsRemainFor') }}
              </p>
            </div>
            <HardwarePinout v-if="chosenDevice?.hardware_interface" :name="chosenDevice.name" :hardware="chosenDevice.hardware_interface" :wires="upstreamWires(chosenDevice, parentInterface, terminalMap)" />
            <SharedI2cPins v-if="showSharedI2cPins" :device="editingDevice" show-pinout
              class="rounded-xl border border-white/[.08] p-3" />
          </div>
        </div>
        <footer class="shrink-0 space-y-3 border-t border-white/10 px-5 py-4 sm:px-7">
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
          </div>
        </footer>
      </form>
    </section>
  </div>

</template>
