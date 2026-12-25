<script setup lang="ts">
const {
  store,
  busy,
  flash,
  selectedPlugin,
  pluginSearch,
  searchQuery,
  activeCategory,
  activeOrigin,
  filteredPlugins,
  groupedPlugins,
  uploadRevision,
  installPlugin,
  uninstallPlugin,
} = usePluginCatalog();
const view = ref('installed')
</script>

<template>
  <div>
    <AppText
      v-if="flash"
      role="status"
      class="mb-4 rounded-xl border border-emerald-300/20 bg-emerald-300/[.05] px-4 py-3 text-sm text-emerald-200"
    >
      {{ flash }}
    </AppText>
    <div class="mb-6 flex flex-wrap items-end justify-between gap-3">
      <div>
        <AppText class="eyebrow">{{ $t('extendPinpilot') }}</AppText>
        <AppText as="h2" variant="heading" class="mt-1 text-2xl font-semibold">
          {{ $t('devicePlugins') }}
          <span v-if="view === 'installed'" class="ml-2 text-base font-normal text-slate-500">
            {{ filteredPlugins.length }}
            <span class="text-slate-600">/ {{ store.plugins.length }}</span>
          </span>
        </AppText>
        <AppText class="mt-2 max-w-2xl text-sm text-slate-400">
          {{ $t('browseDeviceIntegrationsConfigureTheirSetupFields') }}
        </AppText>
      </div>
    </div>
    <AppTabs
      v-model="view"
      :label="$t('devicePlugins')"
      :tabs="[
        { value: 'installed', label: $t('market.installed') },
        { value: 'catalog', label: $t('market.catalog') },
        { value: 'updates', label: $t('market.updates') },
      ]"
    >
      <template #installed>
        <div class="mt-4 grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
          <AppCard class="panel border-white/[.12] bg-popover/90">
            <AppText as="label" class="relative mb-4 block">
              <span
                aria-hidden="true"
                class="pointer-events-none absolute start-3 top-1/2 -translate-y-1/2 text-slate-500"
              >
                ⌕
              </span>
              <AppInput
                v-model="pluginSearch"
                type="search"
                class="field-control mt-0! ps-9!"
                :placeholder="$t('searchPluginsDevicesInterfaces')"
                :aria-label="$t('searchPlugins')"
              />
            </AppText>
            <AppTabs
              v-model="activeCategory"
              :label="$t('pluginCategory')"
              :tabs="
                groupedPlugins.map((category) => ({
                  value: category.id,
                  label:
                    category.label + (searchQuery ? ` (${category.count})` : ''),
                }))
              "
            >
              <template
                v-for="category in groupedPlugins"
                :key="category.id"
                #[category.id]
              >
                <AppTabs
                  v-if="activeCategory === category.id"
                  v-model="activeOrigin"
                  class="mt-4"
                  :label="$t('pluginOrigin')"
                  :tabs="
                    category.sections.map((section) => ({
                      value: section.id,
                      label:
                        section.label +
                        (searchQuery ? ` (${section.plugins.length})` : ''),
                    }))
                  "
                >
                  <template
                    v-for="section in category.sections"
                    :key="section.id"
                    #[section.id]
                  >
                    <template v-if="activeOrigin === section.id">
                      <AppText
                        v-if="!section.plugins.length"
                        class="empty-state py-8"
                      >
                        {{
                          searchQuery
                            ? $t('noPluginsInThisTabMatchValue', [
                                pluginSearch.trim(),
                              ])
                            : $t('noPluginsInstalledInThisTab')
                        }}
                      </AppText>
                      <PluginCatalogList
                        v-else
                        class="mt-4"
                        :plugins="section.plugins"
                        @select="selectedPlugin = $event"
                      />
                    </template>
                  </template>
                </AppTabs>
              </template>
            </AppTabs>
            <div
              v-if="store.pluginErrors.length"
              class="mt-4 rounded-xl border border-rose-300/20 bg-rose-300/[.05] p-4"
            >
              <AppText class="text-xs font-semibold text-rose-200">
                {{ $t('somePluginFilesCouldNotBeLoaded') }}
              </AppText>
              <div
                v-for="item in store.pluginErrors"
                :key="item.file"
                class="mt-2 text-xs text-rose-100/70"
              >
                <AppText>{{ item.file }} · {{ item.error }}</AppText>
              </div>
            </div>
          </AppCard>
          <PluginPackageUpload
            :busy="busy"
            :revision="uploadRevision"
            @install="installPlugin"
          />
        </div>
      </template>
      <template #default="{ tab }">
        <PluginMarketplace
          v-if="view === tab.value"
          :updates="view === 'updates'"
          v-model:busy="busy"
        />
      </template>
    </AppTabs>
    <PluginDetailsDialog
      v-if="selectedPlugin"
      :plugin="selectedPlugin"
      :busy="busy"
      @dismiss="selectedPlugin = null"
      @uninstall="uninstallPlugin"
    />
  </div>
</template>
