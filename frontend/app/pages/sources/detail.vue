<script setup lang="ts">
import { definitionFor, exportedDevicePorts, publishedSourcePorts, statusText, usePinpilot, usesDataSourcesPage } from '~/composables/usePinpilot'

const { t } = useI18n()
const store = usePinpilot()
const route = useRoute()
const editing = ref(false)
const device = computed(() => store.devices.find(item =>
  item.id === route.query.id && !item.workflow_only && usesDataSourcesPage(item, store.board),
))
const definition = computed(() => definitionFor(store.board, device.value))
const sourcePanel = computed(() => device.value?.definition?.panels?.source)
const outputs = computed(() => device.value ? publishedSourcePorts(device.value) : [])

watch(() => route.query.id, () => { editing.value = false })
useHead({ title: () => `${device.value?.name || t('dataSources')} · PinPilot` })
</script>

<template>
  <div class="space-y-4">
    <NuxtLink to="/sources" class="inline-flex items-center gap-2 rounded-md text-sm font-medium text-emerald-300 hover:text-emerald-200">
      <span aria-hidden="true">←</span> {{ $t('backToSources') }}
    </NuxtLink>

    <template v-if="device">
      <header class="panel flex flex-wrap items-start justify-between gap-4">
        <div class="flex min-w-0 items-start gap-3">
          <div class="device-icon device-icon-on shrink-0" aria-hidden="true">{{ definition?.icon || '⌁' }}</div>
          <div class="min-w-0 space-y-1">
            <h2 class="wrap-anywhere text-2xl font-semibold tracking-tight">{{ device.name }}</h2>
            <p class="text-sm text-slate-400">{{ definition?.name || device.kind }}</p>
            <p v-if="device.available === false" class="text-sm text-rose-300">{{ $t('offline') }}</p>
            <p v-else-if="!device.error" class="wrap-anywhere text-sm text-slate-300">
              {{ definition?.setup_editor === 'http' && device.status_code ? `HTTP ${device.status_code}` : statusText($t, device, store.board) }}
            </p>
          </div>
        </div>
        <div class="flex flex-wrap gap-2">
          <NuxtLink v-if="exportedDevicePorts(store.board, device).length"
            :to="{ path: '/history', query: { device: device.id } }" class="device-action">
            {{ $t('outputHistory') }}
          </NuxtLink>
          <button type="button" class="device-action" aria-haspopup="dialog" @click="editing = true">{{ $t('edit') }}</button>
        </div>
        <p v-if="device.error" class="w-full wrap-anywhere rounded-lg border border-rose-400/20 bg-rose-400/5 px-3 py-2 text-sm text-rose-200">
          {{ device.error }}
        </p>
      </header>

      <PluginPanel v-if="sourcePanel" :key="device.id + JSON.stringify(device.options ?? {})"
        :url="sourcePanel" :kind="device.kind" mode="source" :device="device" />
      <PluginActionRunner v-else :key="device.id" :device="device" standalone />

      <section v-if="!sourcePanel && device.definition?.panels?.live" class="panel space-y-3">
        <h3 class="section-title">{{ $t('sourceLiveView') }}</h3>
        <PluginPanel :key="device.id" :url="device.definition.panels.live"
          :kind="device.kind" mode="live" :device="device" />
      </section>

      <section v-if="!sourcePanel || outputs.length" class="panel space-y-4">
        <div class="flex flex-wrap items-baseline justify-between gap-2">
          <h3 class="section-title">{{ $t('sourcePublishedOutputs') }}</h3>
          <p v-if="device.last_read_at != null" class="text-xs text-slate-400">
            {{ $t('latestReadingAt', [new Date(device.last_read_at * 1000).toLocaleString($i18n.locale)]) }}
          </p>
        </div>
        <p v-if="device.sensor_error" class="wrap-anywhere text-sm text-rose-300">{{ device.sensor_error }}</p>
        <dl v-if="outputs.length" class="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          <div v-for="[name, value] in outputs" :key="name" class="min-w-0 space-y-2 rounded-lg bg-inset/20 p-3">
            <dt class="wrap-anywhere font-mono text-xs font-semibold text-emerald-200">{{ name }}</dt>
            <dd><ResultValue :value="value" /></dd>
          </div>
        </dl>
        <p v-else class="text-sm text-slate-400">{{ $t('sourceNoPublishedOutputs') }}</p>
      </section>

      <AppModalTransition>
        <SourceBuilder v-if="editing" :key="device.id" :device="device" :kind="device.kind"
          :kind-name="definition?.name || device.kind" :kind-description="definition?.description || ''"
          :definition="definition" @close="editing = false" @saved="editing = false" />
      </AppModalTransition>
    </template>

    <p v-else-if="!store.error" role="status" class="panel text-sm text-slate-400">{{ $t('sourceNotAvailable') }}</p>
  </div>
</template>
