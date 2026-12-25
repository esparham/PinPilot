<script setup lang="ts">
import {
  definitionFor,
  exportedDevicePorts,
  statusText,
  type Board,
  type Device,
} from '~/composables/usePinpilot';

const props = defineProps<{ board: Board | null; device: Device }>();
const definition = computed(() => definitionFor(props.board, props.device));
const { t, locale } = useI18n();
const status = computed(() =>
  definition.value?.hardware_interface
    ? props.device.error ||
      (props.device.available === false
        ? t('unavailableOnThisHost')
        : definition.value.status
          ? statusText(t, props.device, props.board, locale.value)
          : '')
    : statusText(t, props.device, props.board, locale.value),
);
</script>

<template>
  <div class="mt-3">
    <ErrorNotice
      v-if="device.sensor_error || device.error"
      :message="device.sensor_error || device.error || ''"
    />
    <AppText
      variant="plain"
      v-else-if="status"
      class="wrap-anywhere text-sm"
      :class="[
        'outputs' in (definition?.status ?? {}) && 'whitespace-pre-wrap',
        device.error || device.sensor_error
          ? 'text-rose-300'
          : (device.ports?.value ?? device.value)
            ? 'text-emerald-200'
            : 'text-slate-300',
      ]"
    >
      {{ status }}
    </AppText>
    <div
      v-if="definition?.controls?.length"
      class="mt-3 flex flex-wrap items-start gap-2"
    >
      <PluginQuickControl
        v-for="(control, index) in definition?.controls"
        :key="index"
        :device="device"
        :control="control"
      />
    </div>
    <PluginControls v-if="device.definition" :device="device" />
    <NuxtLink
      v-if="exportedDevicePorts(board, device).length"
      :to="{ path: '/history', query: { device: device.id } }"
      class="mt-3 inline-block text-xs text-emerald-300 hover:underline"
    >
      {{ $t('outputHistory') }}
    </NuxtLink>
  </div>
</template>
