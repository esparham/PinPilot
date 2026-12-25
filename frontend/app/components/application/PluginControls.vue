<script setup lang="ts">
import type { Device } from '~/composables/usePinpilot';

const props = defineProps<{ device: Device }>();
const headingId = useId();
const runner = ref<{ busy: boolean } | null>(null);
const open = ref(false);
const hasActions = computed(() =>
  props.device.definition?.actions?.some((action) => !action.hidden),
);
</script>

<template>
  <div class="mt-3 space-y-2">
    <PluginPanel
      v-if="device.definition?.panels?.live"
      :key="device.id"
      :url="device.definition.panels.live"
      :kind="device.kind"
      mode="live"
      :device="device"
    />
    <AppButton
      variant="plain"
      v-if="hasActions"
      type="button"
      class="device-action"
      :disabled="device.available === false"
      @click="open = true"
    >
      {{ $t('openPluginRunner') }}
    </AppButton>
    <AppText
      variant="plain"
      v-if="device.last_read_at != null"
      class="text-xs text-slate-400"
    >
      {{
        $t('latestReadingAt', [
          new Date(device.last_read_at * 1000).toLocaleString($i18n.locale),
        ])
      }}
    </AppText>
    <AppText
      variant="plain"
      v-if="device.sensor_error"
      class="text-xs text-rose-300"
    >
      {{ device.sensor_error }}
    </AppText>
    <AppModalTransition>
      <AppModal
        v-if="open"
        class="max-h-[90vh] w-full max-w-2xl space-y-4 overflow-auto rounded-xl border border-white/10 bg-dialog p-5"
        :aria-labelledby="headingId"
        @dismiss="!runner?.busy && (open = false)"
      >
        <AppText
          variant="plain"
          as="h2"
          :id="headingId"
          class="text-lg font-semibold"
        >
          {{ device.name }}
        </AppText>
        <PluginActionRunner ref="runner" :device="device">
          <template #actions="{ busy }">
            <AppButton
              variant="plain"
              type="button"
              class="device-action"
              :disabled="busy"
              @click="open = false"
            >
              {{ $t('close') }}
            </AppButton>
          </template>
        </PluginActionRunner>
      </AppModal>
    </AppModalTransition>
  </div>
</template>
