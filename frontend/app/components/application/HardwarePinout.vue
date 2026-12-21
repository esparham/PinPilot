<script setup lang="ts">
import type { HardwareInterface, HardwarePinConnection } from '~/composables/usePinpilot'

const props = defineProps<{
  name: string
  hardware: HardwareInterface
  oddEven?: boolean
  pinControls?: Record<string, { label: string; title: string; disabled: boolean; pressed?: boolean }>
  attachedPins?: Record<string, HardwarePinConnection>
  wires?: Record<string, HardwarePinConnection>
  activePins?: string[]
}>()
const emit = defineEmits<{ pin: [id: string] }>()

const pins = computed(() => [...props.hardware.pins].sort((a, b) => a.position - b.position))
const roles = computed(() => [...new Set(pins.value.map(pin => pin.role))])
const dual = computed(() => props.hardware.layout === 'dual_inline')
const labelledHeader = computed(() => dual.value && (props.oddEven || pins.value.some(pin => pin.functions?.length)))
const occupied = computed(() => Object.keys(props.attachedPins ?? {}).some(pin => !props.activePins?.includes(pin)))
const connectedRoles = computed(() => Object.fromEntries(Object.entries({ ...props.attachedPins, ...props.wires }).map(([id, pin]) => [
  id, capabilityRole(pin.capability),
])))
const rowCount = computed(() => Math.max(1, dual.value ? Math.ceil(pins.value.length / 2) : pins.value.length))
const sides = computed(() => {
  const rails = props.oddEven
    ? [pins.value.filter(pin => pin.position % 2), pins.value.filter(pin => !(pin.position % 2))]
    : dual.value ? [pins.value.slice(0, rowCount.value), pins.value.slice(rowCount.value).reverse()] : [pins.value]
  return rails.map(side => side.map((pin, index) => ({ ...pin, row: index + 1 })))
})

function capabilityRole(capability?: string) {
  if (capability === 'analog_read') return 'adc'
  if (capability === 'servo_write' || capability === 'software_pwm' || capability === 'hardware_pwm') return 'pwm'
  return capability?.match(/^(i2c|spi|uart|pwm)_/)?.[1]
}
</script>

<template>
  <figure class="pinout">
    <figcaption class="break-words text-sm font-semibold">{{ name }}</figcaption>
    <div class="chip-body" :class="{ 'chip-body-dual': dual, 'chip-body-header': labelledHeader }"
      :style="{ '--pin-rows': rowCount }">
      <ol v-for="(side, index) in sides" :key="index" class="chip-rail">
        <HardwarePin v-for="pin in side" :key="pin.id" :pin="pin" :control="pinControls?.[pin.id]"
          :attached="attachedPins?.[pin.id]" :wire="wires?.[pin.id]" :active="!!activePins?.includes(pin.id)"
          :connected-role="connectedRoles[pin.id]" @activate="emit('pin', pin.id)" />
      </ol>
    </div>
    <div class="mt-3 flex flex-wrap gap-x-3 gap-y-1 text-[10px] text-slate-400">
      <span v-for="role in roles" :key="role" class="pin-role-key" :data-pin-role="role">
        <i aria-hidden="true" />{{ role === 'reserved' && oddEven ? $t('physical2728ReservedHatId')
          : $te(`hardwarePinRoles.${role}`) ? $t(`hardwarePinRoles.${role}`) : role }}
      </span>
      <span v-if="occupied" class="pin-role-key pin-in-use">
        <i aria-hidden="true" />{{ $t('inUse') }}
      </span>
    </div>
  </figure>
</template>

<style scoped>
.pinout {
  min-width: 0;
  border: 1px solid rgb(var(--overlay-rgb) / .1);
  border-radius: .8rem;
  background: var(--color-inset);
  padding: .8rem;
}
.chip-body {
  display: grid;
  grid-template-rows: repeat(var(--pin-rows), minmax(1.55rem, auto));
  gap: .25rem .8rem;
  margin-top: .75rem;
}
.chip-rail { display: grid; grid-row: 1 / -1; grid-template-rows: subgrid; }
.chip-body-dual { grid-template-columns: repeat(2, minmax(0, 1fr)); }
:deep(.chip-pin) {
  --pin-color: var(--signal-color, var(--pin-role-color, var(--color-slate-500)));
  display: grid;
  width: 100%;
  height: 100%;
  text-align: left;
  grid-template-columns: .45rem minmax(1.05rem, auto) minmax(0, 1fr);
  align-items: baseline;
  gap: .2rem .35rem;
  border: 1px solid rgb(var(--overlay-rgb) / .06);
  border-radius: .35rem;
  background: color-mix(in srgb, var(--pin-role-color, transparent) 6%, transparent);
  padding: .25rem;
  color: var(--color-slate-300);
  font: 600 .68rem/1.35 ui-monospace, monospace;
}
:deep(.chip-body-dual ol:nth-child(2) .chip-pin) {
  grid-template-columns: minmax(0, 1fr) minmax(1.05rem, auto) .45rem;
  text-align: right;
}
:deep(.chip-body-dual ol:nth-child(2) .chip-pad) { grid-column: 3; grid-row: 1; }
:deep(.chip-body-dual ol:nth-child(2) .pin-position) { grid-column: 2; grid-row: 1; }
:deep(.chip-body-dual ol:nth-child(2) .pin-labels) { grid-column: 1; grid-row: 1; }
:deep(.chip-pad) { align-self: center; height: .42rem; border-radius: .12rem; background: var(--pin-color); }
:deep(.pin-position) { color: var(--color-slate-400); font-weight: 400; }
:deep(.pin-labels) { display: flex; flex-wrap: wrap; gap: .2rem .3rem; min-width: 0; overflow-wrap: anywhere; }
:deep(.pin-signal) { color: var(--color-slate-400); font-weight: 400; }
:deep(.chip-body-dual ol:nth-child(2) .pin-labels) { justify-content: flex-end; }
.chip-body-header {
  grid-template-columns: repeat(2, minmax(max-content, 1fr));
  column-gap: .25rem;
  overflow-x: auto;
}
:deep(.chip-body-header .chip-pin) {
  align-items: center;
  grid-template-columns: minmax(max-content, 1fr) .85rem .35rem;
  gap: .15rem;
  padding: .15rem .2rem;
  font-size: .625rem;
}
:deep(.chip-body-header .chip-pad) { grid-column: 3; grid-row: 1; }
:deep(.chip-body-header .pin-position) { grid-column: 2; grid-row: 1; text-align: center; }
:deep(.chip-body-header .pin-labels) {
  grid-column: 1; grid-row: 1;
  flex-flow: row-reverse nowrap;
  gap: .15rem;
  white-space: nowrap;
  text-align: right;
}
:deep(.chip-body-header ol:nth-child(2) .chip-pin) { grid-template-columns: .35rem .85rem minmax(max-content, 1fr); }
:deep(.chip-body-header ol:nth-child(2) .chip-pad) { grid-column: 1; }
:deep(.chip-body-header ol:nth-child(2) .pin-labels) { grid-column: 3; flex-direction: row; justify-content: flex-start; text-align: left; }
:deep(.pin-name), :deep(.pin-signal) { --signal-color: initial; }
:deep(.chip-body-header .pin-name), :deep(.chip-body-header .pin-signal) {
  --signal-strength: 25%;
  border-radius: .2rem;
  padding: .08rem .14rem;
  background: color-mix(in srgb, var(--signal-color, var(--pin-role-color, var(--color-slate-500))) var(--signal-strength), var(--color-inset));
  color: var(--color-slate-100);
}
:deep([data-signal-role="adc"]) { --signal-color: var(--color-green-600); }
:deep([data-signal-role="i2c"]) { --signal-color: var(--color-sky-500); }
:deep([data-signal-role="spi"]) { --signal-color: var(--color-pink-500); }
:deep([data-signal-role="uart"]) { --signal-color: var(--color-violet-500); }
:deep([data-signal-role="pwm"]) { --signal-color: var(--color-amber-400); }
:deep(.chip-body-header .pin-signal-used) { --signal-strength: 42%; }
:deep(.chip-body-header .chip-pin-wired .pin-signal-used) { --signal-strength: 56%; }
:deep(.chip-pin-used) {
  border-color: color-mix(in srgb, var(--pin-color) 45%, transparent);
  background: color-mix(in srgb, var(--pin-color) 12%, var(--color-inset));
}
:deep(.chip-pin-used .chip-pad) { background: color-mix(in srgb, var(--pin-color) 80%, var(--page-ink)); }
:deep(.chip-pin-wired) {
  border-color: color-mix(in srgb, var(--pin-color) 75%, transparent);
  background: color-mix(in srgb, var(--pin-color) 20%, var(--color-inset));
}
:deep(.chip-pin-wired .chip-pad) { background: color-mix(in srgb, var(--pin-color) 65%, var(--page-ink)); }
.pin-in-use i { background: transparent; border: 1px solid currentColor; }
:deep(button.chip-pin:not(:disabled)) { cursor: pointer; }
:deep(button.chip-pin:not(:disabled):is(:hover, :focus-visible)) { border-color: var(--pin-color); }
:deep(button.chip-pin:disabled:not(.chip-pin-wired, .chip-pin-used, [data-pin-role="reserved"])) { opacity: .5; }
:deep(button.chip-pin[aria-pressed="true"]) { box-shadow: inset 0 0 0 1px var(--pin-color); }
:deep(.pin-peer) { grid-column: 1 / -1; overflow-wrap: anywhere; font: 400 .65rem/1.35 Inter, sans-serif; }
</style>
