<script setup lang="ts">
import { usePinpilot, usesPin, type Device } from '~/composables/usePinpilot'

const props = defineProps<{ device?: Device }>()
const store = usePinpilot()

const pins = computed(() => {
  const header = store.board?.pins || []
  const claimed = props.device?.shared_i2c_pins
  const lines = claimed?.length
    ? claimed.map(bcm => header.find(pin => pin.bcm === bcm))
    : ['i2c_sda', 'i2c_scl'].map(role => header.find(pin => pin.functions.includes(role)))
  return lines.flatMap((pin, index) => {
    if (!pin || pin.bcm === null) return []
    const bcm = pin.bcm
    const signal = pin.functions.includes('i2c_sda') ? 'SDA'
      : pin.functions.includes('i2c_scl') ? 'SCL' : ['SDA', 'SCL'][index] ?? pin.label
    const users = store.devices.filter(device => device.id !== props.device?.id && usesPin(device, bcm))
    return [{ ...pin, signal, users }]
  })
})
</script>

<template>
  <div class="space-y-1 text-xs text-slate-400">
    <p class="font-medium text-slate-200">{{ $t(device?.shared_i2c_pins?.length ? 'sharedI2cPins' : 'sharedI2cHeaderPins') }}</p>
    <ul class="space-y-1">
      <li v-for="pin in pins" :key="pin.physical">
        <span>{{ $t('sharedI2cPin', [pin.signal, pin.physical, pin.bcm]) }}</span>
        <span v-if="pin.users.length" class="text-amber-200">
          · {{ $t('sharedI2cPinUsers', [pin.users.map(device => device.name).join(', ')]) }}
        </span>
      </li>
    </ul>
  </div>
</template>
