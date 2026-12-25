<script setup lang="ts">
import type { Device, Board, DeviceDefinition } from '~/types/pinpilot';

defineOptions({ name: 'HardwareDeviceCard' });
defineProps<{
  device: Device;
  board: Board | null;
  definition?: DeviceDefinition;
}>();
const emit = defineEmits<{ edit: []; remove: [] }>();
</script>

<template>
  <AppCard variant="plain" as="article" class="device-card">
    <div class="flex items-start justify-between gap-2">
      <div class="min-w-0">
        <AppText variant="plain" class="break-words text-sm font-semibold">
          {{ device.name }}
        </AppText>
        <AppText variant="plain" class="mt-1 text-xs text-slate-400">
          {{ definition?.name || $t('hardware') }}
        </AppText>
      </div>
      <div class="flex shrink-0 gap-2">
        <DeviceFavoriteButton :device-id="device.id" />
        <AppButton
          variant="plain"
          type="button"
          class="device-action"
          @click="emit('edit')"
        >
          {{ $t('edit') }}
        </AppButton>
        <AppButton
          variant="plain"
          type="button"
          class="device-action"
          @click="emit('remove')"
        >
          {{ $t('remove') }}
        </AppButton>
      </div>
    </div>
    <SharedI2cPins
      v-if="
        !device.connection &&
        definition?.interface === 'i2c' &&
        !device.pins?.length
      "
      :device="device"
      class="mt-3"
    />
    <HardwareDeviceControls :board="board" :device="device" />
  </AppCard>
</template>
