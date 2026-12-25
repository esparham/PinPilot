<script setup lang="ts">
import type {
  HardwareInterface,
  HardwarePinConnection,
  PinStateSnapshot,
} from '~/types/pinpilot';

const props = defineProps<{
  name: string;
  hardware: HardwareInterface;
  oddEven?: boolean;
  pinControls?: Record<
    string,
    { label: string; title: string; disabled: boolean; pressed?: boolean }
  >;
  attachedPins?: Record<string, HardwarePinConnection>;
  wires?: Record<string, HardwarePinConnection>;
  activePins?: string[];
  monitorUrl?: string;
  checkAvailability?: boolean;
  deviceUnavailable?: boolean;
}>();
const emit = defineEmits<{ pin: [id: string] }>();

const pins = computed(() =>
  [...props.hardware.pins].sort((a, b) => a.position - b.position),
);
const endpointPins = computed(
  () => new Set(props.hardware.endpoints.map((endpoint) => endpoint.pin)),
);
const roles = computed(() => [...new Set(pins.value.map((pin) => pin.role))]);
const dual = computed(() => props.hardware.layout === 'dual_inline');
const labelledHeader = computed(
  () =>
    dual.value &&
    (props.oddEven || pins.value.some((pin) => pin.functions?.length)),
);
const occupied = computed(() =>
  Object.keys(props.attachedPins ?? {}).some(
    (pin) => !props.activePins?.includes(pin),
  ),
);
const connectedRoles = computed(() =>
  Object.fromEntries(
    Object.entries({ ...props.attachedPins, ...props.wires }).map(
      ([id, pin]) => [id, capabilityRole(pin.capability)],
    ),
  ),
);
const rowCount = computed(() =>
  Math.max(
    1,
    dual.value ? Math.ceil(pins.value.length / 2) : pins.value.length,
  ),
);
const sides = computed(() => {
  const rails = props.oddEven
    ? [
        pins.value.filter((pin) => pin.position % 2),
        pins.value.filter((pin) => !(pin.position % 2)),
      ]
    : dual.value
      ? [
          pins.value.slice(0, rowCount.value),
          pins.value.slice(rowCount.value).reverse(),
        ]
      : [pins.value];
  return rails.map((side) =>
    side.map((pin, index) => ({ ...pin, row: index + 1 })),
  );
});

const live = ref(false);
const snapshot = ref<PinStateSnapshot>();
const monitorStatus = ref<'loading' | PinStateSnapshot['status']>('loading');
const unavailable = computed(
  () =>
    props.deviceUnavailable ||
    (props.checkAvailability && monitorStatus.value === 'unavailable'),
);
watch(
  [live, () => props.monitorUrl],
  ([enabled, url], _, onCleanup) => {
    snapshot.value = undefined;
    monitorStatus.value = 'loading';
    if (import.meta.server || (!enabled && !props.checkAvailability) || !url)
      return;
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    onCleanup(() => {
      controller.abort();
      clearTimeout(timer);
    });
    async function refresh() {
      try {
        const reading = await $fetch<PinStateSnapshot>(url!, {
          signal: controller.signal,
          timeout: 10000,
          retry: 0,
          cache: 'no-store',
        });
        if (controller.signal.aborted) return;
        if (reading.status !== 'busy' || !unavailable.value) {
          snapshot.value = reading;
          monitorStatus.value = reading.status;
        }
      } catch {
        if (controller.signal.aborted) return;
        snapshot.value = undefined;
        monitorStatus.value = 'unavailable';
      }
      if (!controller.signal.aborted)
        timer = setTimeout(refresh, enabled ? 1000 : 5000);
    }
    void refresh();
  },
  { immediate: true },
);

function capabilityRole(capability?: string) {
  if (capability === 'analog_read') return 'adc';
  if (
    capability === 'servo_write' ||
    capability === 'software_pwm' ||
    capability === 'hardware_pwm'
  )
    return 'pwm';
  return capability?.match(/^(i2c|spi|uart|pwm)_/)?.[1];
}
</script>

<template>
  <figure class="pinout">
    <figcaption
      class="flex flex-wrap items-center justify-between gap-2 break-words text-sm font-semibold"
    >
      <span>{{ name }}</span>
      <label
        v-if="monitorUrl"
        class="flex items-center gap-1.5 text-xs font-medium cursor-pointer"
      >
        <input
          v-model="live"
          type="checkbox"
          class="accent-emerald-500"
          :aria-label="`${name} · ${$t('livePins')}`"
        />
        {{ $t('livePins') }}
      </label>
    </figcaption>
    <div
      v-if="unavailable"
      class="mt-3 rounded-lg border border-rose-400/25 p-3 text-sm text-rose-300"
      role="status"
    >
      {{ $t('boardUnavailable') }}
    </div>
    <div
      v-else-if="live && monitorUrl"
      class="mt-2 flex items-center gap-1.5 text-xs text-slate-400"
      role="status"
    >
      <div class="size-4 shrink-0">
        <AppLoader
          v-if="monitorStatus === 'busy'"
          inline
          size="sm"
          :aria-label="$t('pinMonitorStatus.busy')"
          :title="$t('pinMonitorStatus.busy')"
        />
      </div>
      <span>
        {{
          $t(
            `pinMonitorStatus.${monitorStatus === 'busy' ? 'ready' : monitorStatus}`,
          )
        }}
        <span v-if="snapshot?.source">
          · {{ $t(`pinMonitorSource.${snapshot.source}`) }}
        </span>
        <span v-if="snapshot?.simulated">
          · {{ $t('pinMonitorSimulated') }}
        </span>
      </span>
    </div>
    <div
      v-if="!unavailable"
      class="chip-body"
      :class="{ 'chip-body-dual': dual, 'chip-body-header': labelledHeader }"
      :style="{ '--pin-rows': rowCount }"
    >
      <ol v-for="(side, index) in sides" :key="index" class="chip-rail">
        <HardwarePin
          v-for="pin in side"
          :key="pin.id"
          :pin="pin"
          :control="pinControls?.[pin.id]"
          :attached="attachedPins?.[pin.id]"
          :wire="wires?.[pin.id]"
          :active="!!activePins?.includes(pin.id)"
          :connected-role="connectedRoles[pin.id]"
          :reading="live ? snapshot?.pins[pin.id] : undefined"
          :monitoring="live && !!monitorUrl"
          :monitorable="endpointPins.has(pin.id)"
          @activate="emit('pin', pin.id)"
        />
      </ol>
    </div>
    <div
      v-if="!unavailable"
      class="mt-3 flex flex-wrap gap-x-3 gap-y-1 text-[10px] text-slate-400"
    >
      <span
        v-for="role in roles"
        :key="role"
        class="pin-role-key"
        :data-pin-role="role"
      >
        <i aria-hidden="true" />
        {{
          role === 'reserved' && oddEven
            ? $t('physical2728ReservedHatId')
            : $te(`hardwarePinRoles.${role}`)
              ? $t(`hardwarePinRoles.${role}`)
              : role
        }}
      </span>
      <span v-if="occupied" class="pin-role-key pin-in-use">
        <i aria-hidden="true" />
        {{ $t('inUse') }}
      </span>
    </div>
  </figure>
</template>

<style scoped>
.pinout {
  min-width: 0;
  border: 1px solid rgb(var(--overlay-rgb) / 0.1);
  border-radius: 0.8rem;
  background: var(--color-inset);
  padding: 0.8rem;
}
.chip-body {
  display: grid;
  grid-template-rows: repeat(var(--pin-rows), minmax(1.55rem, auto));
  gap: 0.25rem 0.8rem;
  margin-top: 0.75rem;
}
.chip-rail {
  display: grid;
  grid-row: 1 / -1;
  grid-template-rows: subgrid;
}
.chip-body-dual {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}
:deep(.chip-pin) {
  --pin-color: var(
    --signal-color,
    var(--pin-role-color, var(--color-slate-500))
  );
  display: grid;
  width: 100%;
  height: 100%;
  text-align: left;
  grid-template-columns: 0.45rem minmax(1.05rem, auto) minmax(0, 1fr);
  align-items: baseline;
  gap: 0.2rem 0.35rem;
  border: 1px solid rgb(var(--overlay-rgb) / 0.06);
  border-radius: 0.35rem;
  background: color-mix(
    in srgb,
    var(--pin-role-color, transparent) 6%,
    transparent
  );
  padding: 0.25rem;
  color: var(--color-slate-300);
  font:
    600 0.68rem/1.35 ui-monospace,
    monospace;
}
:deep(.chip-body-dual ol:nth-child(2) .chip-pin) {
  grid-template-columns: minmax(0, 1fr) minmax(1.05rem, auto) 0.45rem;
  text-align: right;
}
:deep(.chip-body-dual ol:nth-child(2) .chip-pad) {
  grid-column: 3;
  grid-row: 1;
}
:deep(.chip-body-dual ol:nth-child(2) .pin-position) {
  grid-column: 2;
  grid-row: 1;
}
:deep(.chip-body-dual ol:nth-child(2) .pin-labels) {
  grid-column: 1;
  grid-row: 1;
}
:deep(.chip-pad) {
  align-self: center;
  height: 0.42rem;
  border-radius: 0.12rem;
  background: var(--pin-color);
}
:deep(.pin-position) {
  color: var(--color-slate-400);
  font-weight: 400;
}
:deep(.pin-labels) {
  display: flex;
  flex-wrap: wrap;
  gap: 0.2rem 0.3rem;
  min-width: 0;
  overflow-wrap: anywhere;
}
:deep(.pin-signal) {
  color: var(--color-slate-400);
  font-weight: 400;
}
:deep(.chip-body-dual ol:nth-child(2) .pin-labels) {
  justify-content: flex-end;
}
.chip-body-header {
  grid-template-columns: repeat(2, minmax(max-content, 1fr));
  column-gap: 0.25rem;
  overflow-x: auto;
}
:deep(.chip-body-header .chip-pin) {
  align-items: center;
  grid-template-columns: minmax(max-content, 1fr) 0.85rem 0.35rem;
  gap: 0.15rem;
  padding: 0.15rem 0.2rem;
  font-size: 0.625rem;
}
:deep(.chip-body-header .chip-pad) {
  grid-column: 3;
  grid-row: 1;
}
:deep(.chip-body-header .pin-position) {
  grid-column: 2;
  grid-row: 1;
  text-align: center;
}
:deep(.chip-body-header .pin-labels) {
  grid-column: 1;
  grid-row: 1;
  flex-flow: row-reverse nowrap;
  gap: 0.15rem;
  white-space: nowrap;
  text-align: right;
}
:deep(.chip-body-header ol:nth-child(2) .chip-pin) {
  grid-template-columns: 0.35rem 0.85rem minmax(max-content, 1fr);
}
:deep(.chip-body-header ol:nth-child(2) .chip-pad) {
  grid-column: 1;
}
:deep(.chip-body-header ol:nth-child(2) .pin-labels) {
  grid-column: 3;
  flex-direction: row;
  justify-content: flex-start;
  text-align: left;
}
:deep(.pin-name),
:deep(.pin-signal) {
  --signal-color: initial;
}
:deep(.chip-body-header .pin-name),
:deep(.chip-body-header .pin-signal) {
  --signal-strength: 25%;
  border-radius: 0.2rem;
  padding: 0.08rem 0.14rem;
  background: color-mix(
    in srgb,
    var(--signal-color, var(--pin-role-color, var(--color-slate-500)))
      var(--signal-strength),
    var(--color-inset)
  );
  color: var(--color-slate-100);
}
:deep([data-signal-role='adc']) {
  --signal-color: var(--color-green-600);
}
:deep([data-signal-role='i2c']) {
  --signal-color: var(--color-sky-500);
}
:deep([data-signal-role='spi']) {
  --signal-color: var(--color-pink-500);
}
:deep([data-signal-role='uart']) {
  --signal-color: var(--color-violet-500);
}
:deep([data-signal-role='pwm']) {
  --signal-color: var(--color-amber-400);
}
:deep(.chip-body-header .pin-signal-used) {
  --signal-strength: 42%;
}
:deep(.chip-body-header .chip-pin-wired .pin-signal-used) {
  --signal-strength: 56%;
}
:deep(.chip-pin-used) {
  border-color: color-mix(in srgb, var(--pin-color) 45%, transparent);
  background: color-mix(in srgb, var(--pin-color) 12%, var(--color-inset));
}
:deep(.chip-pin-used .chip-pad) {
  background: color-mix(in srgb, var(--pin-color) 80%, var(--page-ink));
}
:deep(.chip-pin-wired) {
  border-color: color-mix(in srgb, var(--pin-color) 75%, transparent);
  background: color-mix(in srgb, var(--pin-color) 20%, var(--color-inset));
}
:deep(.chip-pin-wired .chip-pad) {
  background: color-mix(in srgb, var(--pin-color) 65%, var(--page-ink));
}
.pin-in-use i {
  background: transparent;
  border: 1px solid currentColor;
}
:deep(button.chip-pin:not(:disabled)) {
  cursor: pointer;
}
:deep(button.chip-pin:not(:disabled):is(:hover, :focus-visible)) {
  border-color: var(--pin-color);
}
:deep(
  button.chip-pin:disabled:not(
      .chip-pin-wired,
      .chip-pin-used,
      [data-pin-role='reserved']
    )
) {
  opacity: 0.5;
}
:deep(button.chip-pin[aria-pressed='true']) {
  box-shadow: inset 0 0 0 1px var(--pin-color);
}
:deep(.pin-peer) {
  grid-column: 1 / -1;
  overflow-wrap: anywhere;
  font:
    400 0.65rem/1.35 Inter,
    sans-serif;
}
</style>
