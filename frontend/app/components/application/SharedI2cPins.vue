<script setup lang="ts">
import { usePinpilot, usesPin, type Device } from '~/composables/usePinpilot';

const props = defineProps<{
  device?: Device;
  showPinout?: boolean;
  hideUsers?: boolean;
}>();
const store = usePinpilot();
const signals = ['SDA', 'SCL'] as const;

const lines = computed(() => {
  const header = store.board?.pins || [];
  const claimed = props.device?.shared_i2c_pins;
  return claimed?.length
    ? claimed.map((bcm) => header.find((pin) => pin.bcm === bcm))
    : ['i2c_sda', 'i2c_scl'].map((role) =>
        header.find((pin) => pin.functions.includes(role)),
      );
});
const pins = computed(() =>
  lines.value.flatMap((pin, index) => {
    if (!pin || pin.bcm === null) return [];
    const bcm = pin.bcm;
    const signal = signals[index] ?? pin.signal ?? pin.label;
    const users = store.devices.filter(
      (device) => device.id !== props.device?.id && usesPin(device, bcm),
    );
    return [{ ...pin, signal, users }];
  }),
);
const wires = computed(() =>
  Object.fromEntries(
    pins.value.map((pin) => [
      String(pin.bcm),
      { label: pin.signal, capability: 'i2c_transfer' },
    ]),
  ),
);
</script>

<template>
  <div class="space-y-1 text-xs text-slate-400">
    <AppText
      variant="plain"
      v-if="!showPinout"
      class="font-medium text-slate-200"
    >
      {{
        $t(
          device?.shared_i2c_pins?.length
            ? 'sharedI2cPins'
            : 'sharedI2cHeaderPins',
        )
      }}
    </AppText>
    <ul v-if="!showPinout" class="space-y-1">
      <li v-for="pin in pins" :key="pin.physical">
        <span>
          {{ $t('sharedI2cPin', [pin.signal, pin.physical, pin.bcm]) }}
        </span>
        <span v-if="!hideUsers && pin.users.length" class="text-amber-200">
          ·
          {{
            $t('sharedI2cPinUsers', [
              pin.users.map((device) => device.name).join(', '),
            ])
          }}
        </span>
      </li>
    </ul>
    <BoardPinout
      v-if="showPinout && store.board"
      :board="store.board"
      :wires="wires"
      read-only
      class="mt-3"
    />
  </div>
</template>
