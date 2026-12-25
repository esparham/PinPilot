<script setup lang="ts">
import type {
  HardwareInterface,
  HardwarePinConnection,
  HardwarePinState,
} from '~/types/pinpilot';

defineOptions({ name: 'HardwarePin' });
const props = defineProps<{
  pin: HardwareInterface['pins'][number] & { row: number };
  control?: {
    label: string;
    title: string;
    disabled: boolean;
    pressed?: boolean;
  };
  attached?: HardwarePinConnection;
  wire?: HardwarePinConnection;
  active: boolean;
  connectedRole?: string;
  reading?: HardwarePinState;
  monitoring?: boolean;
  monitorable?: boolean;
}>();
const emit = defineEmits<{ activate: [] }>();
const { t } = useI18n();
const liveLabel = computed(() => {
  if (!props.monitoring) return undefined;
  const reading = props.reading;
  if (reading?.mode === 'addressable_led_output') {
    return [
      t('pinAddressableLed'),
      reading.frequency_hz ? `${reading.frequency_hz / 1000} kHz` : undefined,
    ]
      .filter(Boolean)
      .join(' · ');
  }
  if (reading?.high_impedance) return t('pinHighImpedance');
  if (typeof reading?.active === 'boolean')
    return t(reading.active ? 'pinActive' : 'pinInactive');
  if (typeof reading?.voltage === 'number')
    return `${reading.voltage.toFixed(2)} V`;
  if (typeof reading?.normalized_value === 'number')
    return t('pinAnalogReference', [
      (reading.normalized_value * 100).toFixed(1),
    ]);
  if (typeof reading?.duty_cycle === 'number')
    return `${Math.round(reading.duty_cycle * 100)}% PWM`;
  if (typeof reading?.level === 'boolean')
    return reading.level ? 'HIGH' : 'LOW';
  if (
    props.monitorable ||
    [
      'gpio',
      'adc',
      'pwm',
      'digital_write',
      'pwm_write',
      'analog_read',
    ].includes(props.pin.role)
  )
    return '—';
});
const readingSource = computed(() =>
  props.monitoring && props.reading?.source
    ? t(`pinReadingSource.${props.reading.source}`)
    : undefined,
);
function signalRole(signal: string) {
  if (signal === 'AGND' || signal.startsWith('ADC')) return 'adc';
  if (/^(SDA|SCL)$/.test(signal)) return 'i2c';
  if (/^(MOSI|MISO|SCLK|CE\d)$/.test(signal)) return 'spi';
  if (/^[TR]XD\d*$/.test(signal)) return 'uart';
  if (signal.startsWith('PWM')) return 'pwm';
  return signal.match(/^(I2C|SPI|UART)\d/)?.[1]?.toLowerCase();
}
</script>

<template>
  <li :style="{ gridRow: pin.row }">
    <component
      :is="control ? 'button' : 'div'"
      class="chip-pin"
      :data-pin-role="pin.role"
      :data-signal-role="connectedRole"
      :class="{
        'chip-pin-wired': wire || active || control?.pressed,
        'chip-pin-used': attached,
      }"
      :type="control ? 'button' : undefined"
      :disabled="control?.disabled"
      :aria-label="
        control?.label && liveLabel
          ? [control.label, liveLabel, readingSource]
              .filter(Boolean)
              .join(' · ')
          : control?.label
      "
      :aria-pressed="control?.pressed"
      :title="
        attached?.label ||
        wire?.label ||
        control?.title ||
        ($te(`hardwarePinRoles.${pin.role}`)
          ? $t(`hardwarePinRoles.${pin.role}`)
          : pin.role)
      "
      @click="control && emit('activate')"
    >
      <span class="chip-pad" aria-hidden="true" />
      <span class="pin-position">{{ pin.position }}</span>
      <span class="pin-labels">
        <span class="pin-name">{{ pin.label }}</span>
        <span
          v-if="liveLabel"
          class="rounded px-1 text-[10px] font-semibold"
          :class="
            reading?.level === true || reading?.active === true
              ? 'bg-emerald-500/25 text-emerald-300'
              : reading?.level === false || reading?.active === false
                ? 'bg-slate-500/20 text-slate-300'
                : 'text-slate-400'
          "
        >
          {{ liveLabel }}
          <span v-if="readingSource" class="ml-1 font-normal text-slate-400">
            {{ readingSource }}
          </span>
        </span>
        <span
          v-for="signal in pin.functions"
          :key="signal"
          class="pin-signal"
          :data-signal-role="signalRole(signal)"
          :class="{
            'pin-signal-used':
              connectedRole && connectedRole === signalRole(signal),
          }"
        >
          {{ signal }}
        </span>
      </span>
      <span v-if="wire" class="pin-peer">↔ {{ wire.label }}</span>
      <span v-if="attached" class="sr-only">↔ {{ attached.label }}</span>
    </component>
  </li>
</template>
