<script setup lang="ts">
import type {
  Board,
  HardwareInterface,
  HardwarePinConnection,
} from '~/composables/usePinpilot';

const props = defineProps<{
  board: Board;
  activePins?: string[];
  attachedPins?: Record<string, HardwarePinConnection>;
  selectablePins?: number[];
  selectedPins?: number[];
  wires?: Record<string, HardwarePinConnection>;
  readOnly?: boolean;
  monitor?: boolean;
}>();
const emit = defineEmits<{ pin: [bcm: number] }>();
const { t } = useI18n();

const header = computed<HardwareInterface>(() => ({
  layout: 'dual_inline',
  endpoints: [],
  pins: props.board.pins.map((pin) => ({
    id: pin.bcm === null ? `physical-${pin.physical}` : String(pin.bcm),
    position: pin.physical,
    label:
      pin.bcm === null
        ? pin.kind === 'ground'
          ? t('hardwarePinRoles.ground')
          : t('hardwarePowerPin', [pin.label])
        : `GPIO ${pin.bcm}`,
    role: pin.bcm !== null && pin.reserved ? 'reserved' : pin.kind,
    functions: pin.signal ? [pin.signal] : undefined,
  })),
}));

const controls = computed(() =>
  Object.fromEntries(
    props.board.pins.flatMap((pin) => {
      if (pin.bcm === null) return [];
      const gpio = `GPIO ${pin.bcm}`;
      return [
        [
          String(pin.bcm),
          {
            disabled:
              pin.reserved ||
              (props.selectablePins !== undefined &&
                !props.selectablePins.includes(pin.bcm)),
            pressed: props.selectedPins?.includes(pin.bcm),
            title: pin.reserved
              ? t('physicalHeaderPins27And28Are')
              : pin.functions.join(' · '),
            label: t('hardwareBoardPin', [
              pin.signal ? `${gpio} (${pin.signal})` : gpio,
              pin.physical,
            ]),
          },
        ] as const,
      ];
    }),
  ),
);
</script>

<template>
  <HardwarePinout
    :name="`${board.name} · ${$t('gpioHeader')}`"
    :hardware="header"
    odd-even
    :monitor-url="monitor ? '/api/board/pin-state' : undefined"
    :pin-controls="readOnly ? undefined : controls"
    :active-pins="activePins"
    :attached-pins="attachedPins"
    :wires="wires"
    @pin="emit('pin', Number($event))"
  />
</template>
