<script setup lang="ts">
import type { Device, Board, DeviceDefinition } from '~/types/pinpilot';
import type { RouteLocationRaw } from 'vue-router';

defineOptions({ name: 'FavoriteDeviceCard' });
defineProps<{
  device: Device;
  board: Board | null;
  definition?: DeviceDefinition;
  to: RouteLocationRaw;
  problem: boolean;
  first: boolean;
  last: boolean;
}>();
const emit = defineEmits<{ move: [offset: number] }>();
</script>

<template>
  <AppCard variant="plain" as="article" class="device-card min-w-0">
    <div class="flex items-start justify-between gap-2">
      <div class="min-w-0">
        <NuxtLink
          :to="to"
          class="text-sm font-semibold break-words hover:text-emerald-300"
        >
          {{ device.name }}
        </NuxtLink>
        <p class="mt-1 text-xs text-slate-400">
          {{ definition?.name || device.kind }}
        </p>
      </div>
      <div class="flex shrink-0 items-center gap-1">
        <span
          class="mr-1 size-2 rounded-full"
          :class="problem ? 'bg-rose-400' : 'bg-emerald-300'"
          :title="problem ? $t('home.deviceProblem') : $t('ready2')"
        />
        <AppButton
          variant="plain"
          class="device-action"
          :title="$t('home.moveEarlier')"
          :aria-label="$t('home.moveEarlier')"
          :disabled="first"
          @click="emit('move', -1)"
        >
          ↑
        </AppButton>
        <AppButton
          variant="plain"
          class="device-action"
          :title="$t('home.moveLater')"
          :aria-label="$t('home.moveLater')"
          :disabled="last"
          @click="emit('move', 1)"
        >
          ↓
        </AppButton>
        <DeviceFavoriteButton :device-id="device.id" />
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
