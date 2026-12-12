<script setup lang="ts">
import { definitionFor, hardwarePinCapability, type Board, type Device, type HardwareInterface, type HardwarePinConnection } from '~/composables/usePinpilot'

const props = defineProps<{ board: Board; devices: Device[] }>()
const emit = defineEmits<{ pin: [bcm: number]; interfacePin: [device: Device, pin: string] }>()
const { t } = useI18n()
const traceColors = ['#2dd4bf', '#60a5fa', '#f59e0b', '#a78bfa', '#fb7185', '#84cc16']
function traceColor(index: number) { return traceColors[index % traceColors.length] }

function spec(device?: Device) { return definitionFor(props.board, device) }
function chip(device?: Device) { return spec(device)?.hardware_interface }
function configuredPins(device: Device) {
  return device.pins?.length ? device.pins : device.pin == null ? [] : [device.pin]
}

function upstreamPins(device: Device) {
  return [...new Set([...(device.upstream_pins ?? []), ...configuredPins(device), ...(device.shared_i2c_pins ?? [])])]
}

const childrenByParent = computed(() => {
  const groups = new Map<string | undefined, Device[]>()
  for (const device of props.devices) {
    if (!device.connection && !chip(device) && !upstreamPins(device).length) continue
    const parent = device.connection?.interface_id
    const children = groups.get(parent) ?? []
    children.push(device)
    groups.set(parent, children)
  }
  return groups
})
const tree = computed(() => {
  const rows: { device: Device; rails: boolean[]; last: boolean }[] = []
  function add(parent?: string, rails: boolean[] = []) {
    const children = childrenByParent.value.get(parent) ?? []
    children.forEach((device, index) => {
      const last = index === children.length - 1
      rows.push({ device, rails, last })
      add(device.id, [...rails, !last])
    })
  }
  add()
  return rows
})
const selection = ref<string | null>()
const selected = computed(() => selection.value === null ? undefined
  : tree.value.find(row => row.device.id === selection.value)?.device
    ?? tree.value.find(row => chip(row.device))?.device ?? tree.value[0]?.device)
const source = computed(() => props.devices.find(device => device.id === selected.value?.connection?.interface_id))
const sourceName = computed(() => source.value?.name ?? props.board.name)
const targetChip = computed(() => chip(selected.value))
const sourceChip = computed(() => chip(source.value))

function transport(device: Device) {
  if (device.connection) return t('hardwarePinLink')
  if (device.kind === 'pico_interface') {
    const mode = device.options?.transport
    return mode === 'mqtt' ? 'MQTT' : mode === 'uart' ? 'GPIO UART' : 'USB serial'
  }
  const bus = spec(device)?.interface
  return bus && bus !== 'virtual' ? bus.toUpperCase() : t('hardwarePinLink')
}

function wiresFor(device: Device) {
  const definition = spec(device)
  const hardware = definition?.hardware_interface
  const chipPin = (id?: string) => hardware?.pins.find(pin => pin.id === id)
  const binding = device.connection
  if (binding) {
    const parent = props.devices.find(item => item.id === binding.interface_id)
    const parentChip = chip(parent)
    return Object.entries(binding.terminals).map(([id, endpointId]) => {
      const terminal = definition?.terminals?.find(item => item.id === id)
      const endpoint = parentChip?.endpoints.find(item => item.id === endpointId)
      const parentPin = parentChip?.pins.find(pin => pin.id === endpoint?.pin)
      const target = chipPin(terminal?.pin)
      return {
        from: parentPin?.label ?? endpointId, to: target?.label ?? terminal?.label ?? id,
        fromPin: parentPin?.id, toPin: target?.id, capability: terminal?.capability,
      }
    })
  }
  const gpioPins = configuredPins(device)
  return upstreamPins(device).map((gpio, index) => {
    const pin = chipPin(hardware?.upstream?.[index])
    const configuredIndex = gpioPins.indexOf(gpio)
    const label = definition?.pin_ui?.labels?.[configuredIndex]
    const role = definition?.pin_roles?.[configuredIndex]
    const i2c = device.shared_i2c_pins?.includes(gpio)
      && props.board.pins.find(item => item.bcm === gpio)?.functions.find(item => item.startsWith('i2c_'))
    const signal = role && role !== 'digital' ? role.replace(/^(i2c|spi|uart)_/, '').toUpperCase()
      : i2c ? i2c.replace('i2c_', '').toUpperCase() : undefined
    return {
      from: `GPIO ${gpio}`, to: pin?.label ?? (label ? t(label, [], { missingWarn: false, fallbackWarn: false })
        : definition?.terminals?.[index]?.label ?? signal ?? `GPIO ${gpio}`),
      fromPin: String(gpio), toPin: pin?.id, capability: hardwarePinCapability(device, definition, gpio, !!pin),
    }
  })
}
const wiring = computed(() => new Map(props.devices.map(device => [device.id, wiresFor(device)])))
const wires = computed(() => selected.value ? wiring.value.get(selected.value.id) ?? [] : [])
const sourcePins = computed(() => wires.value.flatMap(wire => wire.fromPin ? [wire.fromPin] : []))
const targetPins = computed(() => wires.value.flatMap(wire => wire.toPin ? [wire.toPin] : []))

function attachedPins(device?: Device) {
  const pins: Record<string, HardwarePinConnection> = {}
  if (device) {
    const parent = props.devices.find(item => item.id === device.connection?.interface_id)
    for (const wire of wiring.value.get(device.id) ?? []) {
      if (wire.toPin) pins[wire.toPin] = {
        label: `${parent?.name ?? props.board.name} · ${wire.from}`,
        capability: wire.capability,
      }
    }
  }
  for (const child of childrenByParent.value.get(device?.id) ?? []) {
    for (const wire of wiring.value.get(child.id) ?? []) {
      if (!wire.fromPin) continue
      const previous = pins[wire.fromPin]
      const label = `${child.name} · ${wire.to}`
      pins[wire.fromPin] = {
        label: previous ? `${previous.label}, ${label}` : label,
        capability: wire.capability ?? previous?.capability,
      }
    }
  }
  return pins
}
const boardHeader = computed<HardwareInterface>(() => ({
  layout: 'dual_inline',
  endpoints: [],
  pins: props.board.pins.map(pin => ({
    id: pin.bcm === null ? `physical-${pin.physical}` : String(pin.bcm),
    position: pin.physical,
    label: pin.bcm === null
      ? pin.kind === 'ground' ? t('hardwarePinRoles.ground') : t('hardwarePowerPin', [pin.label])
      : `GPIO ${pin.bcm}`,
    role: pin.bcm !== null && pin.reserved ? 'reserved' : pin.kind,
    functions: pin.signal ? [pin.signal] : undefined,
  })),
}))
const boardPinControls = computed(() => Object.fromEntries(props.board.pins.flatMap(pin => {
  if (pin.bcm === null) return []
  const gpio = `GPIO ${pin.bcm}`
  return [[String(pin.bcm), {
    disabled: pin.reserved,
    title: pin.reserved ? t('physicalHeaderPins27And28Are') : pin.functions.join(' · '),
    label: t('hardwareBoardPin', [pin.signal ? `${gpio} (${pin.signal})` : gpio, pin.physical]),
  }] as const]
})))
function interfacePinControls(device: Device, hardware: HardwareInterface) {
  const endpointPins = new Set(hardware.endpoints.map(endpoint => endpoint.pin))
  const connected = attachedPins(device)
  return Object.fromEntries(hardware.pins.filter(pin => endpointPins.has(pin.id)).map(pin => {
    const label = t('hardwareBoardPin', [`${device.name} · ${pin.label}`, pin.position])
    return [pin.id, { disabled: device.available === false && !connected[pin.id], title: label, label }]
  }))
}
</script>

<template>
  <div class="wiring-layout">
    <nav class="min-w-0" :aria-label="$t('hardwareTopology')">
      <h4 class="mb-3 text-xs font-semibold text-slate-400">{{ $t('hardwareTopology') }}</h4>
      <button type="button" class="wiring-node" :aria-pressed="!selected" @click="selection = null">
        <span class="node-symbol node-board" aria-hidden="true">▦</span>
        <span class="min-w-0">
          <span class="block break-words text-sm font-semibold">{{ board.name }}</span>
          <span class="block text-xs text-slate-400">{{ $t('gpioHeader') }}</span>
        </span>
      </button>
      <ul class="topology-list">
        <li v-for="{ device, rails, last } in tree" :key="device.id" class="topology-row">
          <span v-for="(show, index) in rails" :key="index" class="tree-rail" :class="{ 'tree-rail-on': show }" />
          <span class="tree-branch" :class="{ 'tree-branch-last': last }" />
          <button type="button" class="wiring-node" :aria-pressed="selected?.id === device.id" @click="selection = device.id">
            <span class="node-symbol" :class="chip(device) ? 'node-interface' : 'node-device'" aria-hidden="true">{{ chip(device) ? '▤' : '◇' }}</span>
            <span class="min-w-0">
              <span class="block break-words text-sm font-semibold">{{ device.name }}</span>
              <span class="block text-xs text-slate-400">{{ transport(device) }}</span>
            </span>
          </button>
        </li>
      </ul>
    </nav>

    <div class="wiring-detail">
      <template v-if="selected">
        <div class="detail-title">
          <h4 class="break-words text-base font-semibold">{{ selected.name }}</h4>
          <slot name="actions" :device="selected" />
        </div>
        <div class="trace-panel">
          <div class="trace-heading">
            <span>{{ sourceName }}</span>
            <span aria-hidden="true">↔</span>
            <span>{{ selected.name }}</span>
          </div>
          <ul v-if="wires.length" class="grid gap-1.5">
            <li v-for="(wire, index) in wires" :key="index" class="trace-row"
              :style="{ '--wire': traceColor(index) }">
              <span>{{ wire.from }}</span>
              <i aria-hidden="true" />
              <span>{{ wire.to }}</span>
            </li>
          </ul>
          <div v-else class="trace-row transport-row" style="--wire: var(--brand)">
            <i aria-hidden="true" /><span>{{ transport(selected) }}</span><i aria-hidden="true" />
          </div>
        </div>
      </template>

      <div class="pinout-grid" :class="{ 'pinout-grid-pair': targetChip && (!source || sourceChip) }">
        <HardwarePinout v-if="!source" :name="`${board.name} · ${$t('gpioHeader')}`"
          :hardware="boardHeader" odd-even :pin-controls="boardPinControls" :active-pins="sourcePins" :attached-pins="attachedPins()"
          @pin="emit('pin', Number($event))" />
        <HardwarePinout v-if="source && sourceChip" :name="source.name" :hardware="sourceChip"
          :pin-controls="interfacePinControls(source, sourceChip)" :active-pins="sourcePins" :attached-pins="attachedPins(source)"
          @pin="emit('interfacePin', source, $event)" />
        <HardwarePinout v-if="selected && targetChip" :name="selected.name" :hardware="targetChip"
          :pin-controls="interfacePinControls(selected, targetChip)" :active-pins="targetPins" :attached-pins="attachedPins(selected)"
          @pin="emit('interfacePin', selected, $event)" />
      </div>
      <slot v-if="selected" name="details" :device="selected" />
    </div>
  </div>
</template>

<style scoped>
.wiring-layout { display: grid; align-items: start; gap: 1.25rem; }
@media (min-width: 1050px) {
  .wiring-layout { grid-template-columns: minmax(12rem, 1fr) minmax(0, 2.5fr); }
}
.wiring-node {
  display: flex;
  align-items: center;
  gap: .55rem;
  width: 100%;
  min-width: 8rem;
  min-height: 3rem;
  border: 1px solid rgb(var(--overlay-rgb) / .09);
  border-radius: .6rem;
  background: var(--color-panel);
  padding: .45rem .55rem;
  text-align: start;
}
.wiring-node:is(:hover, :focus-visible, [aria-pressed="true"]) {
  border-color: rgb(var(--brand-rgb) / .5);
  background: color-mix(in srgb, var(--brand) 9%, var(--color-panel));
}
.node-symbol { display: grid; place-items: center; flex: none; width: 1.55rem; height: 1.55rem; border-radius: .35rem; background: rgb(var(--overlay-rgb) / .06); }
.node-board { color: var(--color-emerald-300); }
.node-interface { color: var(--color-sky-300); }
.node-device { color: var(--color-amber-300); }
.topology-list { overflow: auto; max-height: 26rem; padding: 0 2px 2px; }
.topology-row { display: flex; align-items: stretch; min-width: min-content; padding-left: .72rem; }
.topology-row .wiring-node { margin-top: .4rem; }
.tree-rail, .tree-branch { flex: 0 0 .7rem; }
.tree-rail-on { border-left: 1px solid rgb(var(--brand-rgb) / .33); }
.tree-branch { position: relative; }
.tree-branch::before, .tree-branch::after { position: absolute; inset: 0; content: ''; }
.tree-branch::before { border-left: 1px solid rgb(var(--brand-rgb) / .33); }
.tree-branch-last::before { bottom: calc(50% - .2rem); }
.tree-branch::after { top: calc(50% + .2rem); border-top: 1px solid rgb(var(--brand-rgb) / .33); }
.wiring-detail {
  display: grid;
  container-type: inline-size;
  gap: .8rem;
  min-width: 0;
  border: 1px solid rgb(var(--overlay-rgb) / .08);
  border-radius: .9rem;
  background: radial-gradient(circle, rgb(var(--overlay-rgb) / .09) 1px, transparent 1px) var(--color-control);
  background-size: 15px 15px;
  padding: .85rem;
}
.detail-title { display: flex; align-items: start; justify-content: space-between; gap: .8rem; }
.trace-panel { border: 1px solid rgb(var(--overlay-rgb) / .09); border-radius: .65rem; background: var(--color-inset); padding: .65rem; }
.trace-heading, .trace-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(1.75rem, .8fr) minmax(0, 1fr); align-items: center; }
.trace-heading { margin-bottom: .5rem; color: var(--color-slate-400); text-align: center; font-size: .73rem; overflow-wrap: anywhere; }
.trace-row { font: 600 .72rem/1.35 ui-monospace, monospace; }
.trace-row span { border: 1px solid color-mix(in srgb, var(--wire) 45%, transparent); border-radius: .32rem; background: color-mix(in srgb, var(--wire) 9%, var(--color-inset)); padding: .28rem .3rem; text-align: center; overflow-wrap: anywhere; }
.trace-row i { height: 2px; background: var(--wire); }
.transport-row { grid-template-columns: 1fr minmax(0, max-content) 1fr; }
.pinout-grid { display: grid; align-items: start; gap: .65rem; }
@container (min-width: 32rem) {
  .pinout-grid-pair { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
