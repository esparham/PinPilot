<script setup lang="ts">
import type { HardwareInterface, HardwarePinConnection } from '~/types/pinpilot'

defineOptions({ name: 'HardwarePin' })
defineProps<{
  pin: HardwareInterface['pins'][number] & { row: number }
  control?: { label: string; title: string; disabled: boolean; pressed?: boolean }
  attached?: HardwarePinConnection
  wire?: HardwarePinConnection
  active: boolean
  connectedRole?: string
}>()
const emit = defineEmits<{ activate: [] }>()
function signalRole(signal: string) {
  if (signal === 'AGND' || signal.startsWith('ADC')) return 'adc'
  if (/^(SDA|SCL)$/.test(signal)) return 'i2c'
  if (/^(MOSI|MISO|SCLK|CE\d)$/.test(signal)) return 'spi'
  if (/^[TR]XD\d*$/.test(signal)) return 'uart'
  if (signal.startsWith('PWM')) return 'pwm'
  return signal.match(/^(I2C|SPI|UART)\d/)?.[1]?.toLowerCase()
}
</script>

<template>
  <li :style="{ gridRow: pin.row }">
    <component :is="control ? 'button' : 'div'" class="chip-pin" :data-pin-role="pin.role"
      :data-signal-role="connectedRole"
      :class="{
        'chip-pin-wired': wire || active || control?.pressed,
        'chip-pin-used': attached,
      }"
      :type="control ? 'button' : undefined"
      :disabled="control?.disabled"
      :aria-label="control?.label"
      :aria-pressed="control?.pressed"
      :title="attached?.label || wire?.label || control?.title
        || ($te(`hardwarePinRoles.${pin.role}`) ? $t(`hardwarePinRoles.${pin.role}`) : pin.role)"
      @click="control && emit('activate')">
      <span class="chip-pad" aria-hidden="true" />
      <span class="pin-position">{{ pin.position }}</span>
      <span class="pin-labels">
        <span class="pin-name">{{ pin.label }}</span>
        <span v-for="signal in pin.functions" :key="signal" class="pin-signal" :data-signal-role="signalRole(signal)"
          :class="{ 'pin-signal-used': connectedRole && connectedRole === signalRole(signal) }">
          {{ signal }}
        </span>
      </span>
      <span v-if="wire" class="pin-peer">↔ {{ wire.label }}</span>
      <span v-if="attached" class="sr-only">↔ {{ attached.label }}</span>
    </component>
  </li>
</template>
