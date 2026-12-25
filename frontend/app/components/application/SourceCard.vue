<script setup lang="ts">
import {
  exportedDevicePorts,
  publishedSourcePorts,
  statusText,
} from '~/composables/usePinpilot';
import type { Board, Device, DeviceDefinition } from '~/types/pinpilot';

defineProps<{
  device: Device;
  definition?: DeviceDefinition;
  board: Board | null;
  tag: string;
  summary: string;
  workflowCount: number;
}>();
defineEmits<{ edit: [device: Device]; remove: [device: Device] }>();
</script>

<template>
  <AppCard
    variant="plain"
    as="article"
    class="group relative rounded-2xl border border-white/[.08] bg-white/[.025] p-4 transition hover:border-emerald-300/25 hover:bg-emerald-300/[.025] focus-within:border-emerald-300/25"
  >
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div class="flex min-w-0 items-start gap-3">
        <div
          class="device-icon"
          :class="
            device.error ? 'border-rose-400/30 text-rose-300' : 'device-icon-on'
          "
        >
          {{ definition?.icon || '⌁' }}
        </div>
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <NuxtLink
              :to="{ path: '/sources/detail', query: { id: device.id } }"
              class="wrap-anywhere font-semibold after:absolute after:inset-0 after:rounded-2xl group-hover:text-emerald-200 focus-visible:text-emerald-200"
            >
              {{ device.name }}
              <span aria-hidden="true" class="ml-1 text-emerald-300">→</span>
            </NuxtLink>
            <AppBadge
              variant="plain"
              class="rounded bg-violet-200/[.08] px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-violet-100"
            >
              {{ tag }}
            </AppBadge>
            <AppBadge
              variant="plain"
              v-if="device.available === false"
              class="rounded bg-rose-400/10 px-1.5 py-0.5 text-[9px] uppercase tracking-wider text-rose-300"
            >
              {{ $t('offline') }}
            </AppBadge>
          </div>
          <AppText
            variant="plain"
            v-if="summary"
            class="mt-1 max-w-xl wrap-anywhere font-mono text-xs text-slate-300"
          >
            <span v-if="tag === 'HTTP'" class="mr-1 text-emerald-200">
              {{ device.options?.method || 'GET' }}
            </span>
            {{ summary }}
          </AppText>
          <AppText
            variant="plain"
            v-if="!device.error"
            class="mt-1 break-words text-xs text-slate-400"
          >
            {{
              tag === 'HTTP' && device.status_code
                ? `HTTP ${device.status_code}`
                : statusText($t, device, board, $i18n.locale)
            }}
          </AppText>
          <AppText
            variant="plain"
            v-if="publishedSourcePorts(device).length"
            class="mt-1 text-xs text-slate-400"
          >
            {{
              $t('publishedOutputCount', publishedSourcePorts(device).length)
            }}
          </AppText>
        </div>
      </div>
      <div
        class="flex flex-wrap items-center gap-2 [&_.device-action]:relative"
      >
        <AppBadge
          variant="plain"
          v-if="workflowCount"
          class="rounded-lg bg-emerald-300/[.08] px-2 py-1 text-[10px] text-emerald-200"
        >
          {{ $t('automationCount', workflowCount) }}
        </AppBadge>
        <DeviceFavoriteButton :device-id="device.id" class="relative z-10" />
        <AppButton
          variant="plain"
          class="device-action"
          @click="$emit('edit', device)"
        >
          {{ $t('edit') }}
        </AppButton>
        <NuxtLink
          v-if="exportedDevicePorts(board, device).length"
          :to="{ path: '/history', query: { device: device.id } }"
          class="device-action"
        >
          {{ $t('outputHistory') }}
        </NuxtLink>
        <AppButton
          variant="plain"
          class="device-action hover:text-rose-300"
          @click="$emit('remove', device)"
        >
          {{ $t('remove') }}
        </AppButton>
      </div>
    </div>

    <AppText
      variant="plain"
      v-if="device.error"
      class="mt-3 rounded-lg border border-rose-400/20 bg-rose-400/[.05] px-3 py-2 text-[11px] text-rose-200"
    >
      {{ device.error }}
    </AppText>
  </AppCard>
</template>
