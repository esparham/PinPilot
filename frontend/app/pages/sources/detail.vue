<script setup lang="ts">
import {
  definitionFor,
  exportedDevicePorts,
  publishedSourcePorts,
  statusText,
  usePinpilot,
  usesDataSourcesPage,
} from '~/composables/usePinpilot';

const { t } = useI18n();
const store = usePinpilot();
const route = useRoute();
const editing = ref(false);
const device = computed(() =>
  store.devices.find(
    (item) =>
      item.id === route.query.id &&
      !item.workflow_only &&
      usesDataSourcesPage(item, store.board),
  ),
);
const definition = computed(() => definitionFor(store.board, device.value));
const sourcePanel = computed(() => device.value?.definition?.panels?.source);
const outputs = computed(() =>
  device.value ? publishedSourcePorts(device.value) : [],
);

watch(
  () => route.query.id,
  () => {
    editing.value = false;
  },
);
useHead({
  title: () => `${device.value?.name || t('dataSources')} · PinPilot`,
});
</script>

<template>
  <div class="space-y-4">
    <NuxtLink
      to="/sources"
      class="inline-flex items-center gap-2 rounded-md text-sm font-medium text-emerald-300 hover:text-emerald-200"
    >
      <span aria-hidden="true">←</span>
      {{ $t('backToSources') }}
    </NuxtLink>

    <template v-if="device">
      <header class="panel flex flex-wrap items-start justify-between gap-4">
        <div class="flex min-w-0 items-start gap-3">
          <div class="device-icon device-icon-on shrink-0" aria-hidden="true">
            {{ definition?.icon || '⌁' }}
          </div>
          <div class="min-w-0 space-y-1">
            <AppText
              variant="plain"
              as="h2"
              class="wrap-anywhere text-2xl font-semibold tracking-tight"
            >
              {{ device.name }}
            </AppText>
            <AppText variant="plain" class="text-sm text-slate-400">
              {{ definition?.name || device.kind }}
            </AppText>
            <AppText
              variant="plain"
              v-if="device.available === false"
              class="text-sm text-rose-300"
            >
              {{ $t('offline') }}
            </AppText>
            <AppText
              variant="plain"
              v-else-if="!device.error"
              class="wrap-anywhere text-sm text-slate-300"
            >
              {{
                definition?.setup_editor === 'http' && device.status_code
                  ? `HTTP ${device.status_code}`
                  : statusText($t, device, store.board, $i18n.locale)
              }}
            </AppText>
          </div>
        </div>
        <div class="flex flex-wrap gap-2">
          <DeviceFavoriteButton :device-id="device.id" />
          <NuxtLink
            v-if="exportedDevicePorts(store.board, device).length"
            :to="{ path: '/history', query: { device: device.id } }"
            class="device-action"
          >
            {{ $t('outputHistory') }}
          </NuxtLink>
          <AppButton
            variant="plain"
            type="button"
            class="device-action"
            aria-haspopup="dialog"
            @click="editing = true"
          >
            {{ $t('edit') }}
          </AppButton>
        </div>
        <ErrorNotice
          v-if="device.error || device.sensor_error"
          :message="device.error || device.sensor_error || ''"
          class="w-full rounded-lg border border-rose-400/20 bg-rose-400/5 px-3 py-2"
        />
      </header>

      <PluginPanel
        v-if="sourcePanel"
        :key="device.id + JSON.stringify(device.options ?? {})"
        :url="sourcePanel"
        :kind="device.kind"
        mode="source"
        :device="device"
      />
      <PluginActionRunner v-else :key="device.id" :device="device" standalone />

      <AppCard
        variant="plain"
        as="section"
        v-if="!sourcePanel || outputs.length"
        class="panel space-y-4"
      >
        <div class="flex flex-wrap items-baseline justify-between gap-2">
          <AppText variant="plain" as="h3" class="section-title">
            {{ $t('sourcePublishedOutputs') }}
          </AppText>
          <AppText
            variant="plain"
            v-if="device.last_read_at != null"
            class="text-xs text-slate-400"
          >
            {{
              $t('latestReadingAt', [
                new Date(device.last_read_at * 1000).toLocaleString(
                  $i18n.locale,
                ),
              ])
            }}
          </AppText>
        </div>
        <dl
          v-if="outputs.length"
          class="grid gap-3 md:grid-cols-2 xl:grid-cols-3"
        >
          <div
            v-for="[name, value] in outputs"
            :key="name"
            class="min-w-0 space-y-2 rounded-lg bg-inset/20 p-3"
          >
            <dt
              class="wrap-anywhere font-mono text-xs font-semibold text-emerald-200"
            >
              {{ name }}
            </dt>
            <dd><ResultValue :value="value" /></dd>
          </div>
        </dl>
        <AppText variant="plain" v-else class="text-sm text-slate-400">
          {{ $t('sourceNoPublishedOutputs') }}
        </AppText>
      </AppCard>

      <AppModalTransition>
        <SourceBuilder
          v-if="editing"
          :key="device.id"
          :device="device"
          :kind="device.kind"
          :kind-name="definition?.name || device.kind"
          :kind-description="definition?.description || ''"
          :definition="definition"
          @close="editing = false"
          @saved="editing = false"
        />
      </AppModalTransition>
    </template>

    <AppText
      variant="plain"
      v-else-if="!store.error"
      role="status"
      class="panel text-sm text-slate-400"
    >
      {{ $t('sourceNotAvailable') }}
    </AppText>
  </div>
</template>
