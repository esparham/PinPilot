<script setup lang="ts">
const {
  store,
  busy,
  flash,
  selectedPlugin,
  pluginSearch,
  origin,
  page,
  pages,
  activeCategory,
  categoryOptions,
  sections,
  uploadRevision,
  installPlugin,
  uninstallPlugin,
} = usePluginCatalog()
const view = ref('installed')
</script>

<template>
  <div>
    <AppText v-if="flash" role="status"
      class="mb-4 rounded-xl border border-emerald-300/20 bg-emerald-300/[.05] px-4 py-3 text-sm text-emerald-200">
      {{ flash }}
    </AppText>
    <AppText as="h2" variant="heading" class="mb-4! text-2xl font-semibold">
      {{ $t('devicePlugins') }}
    </AppText>
    <AppTabs v-model="view" :label="$t('devicePlugins')" :tabs="[
      { value: 'installed', label: $t('market.installed') },
      { value: 'catalog', label: $t('market.catalog') },
      { value: 'updates', label: $t('market.updates') },
    ]">
      <template #installed>
        <div class="mt-4 grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
          <AppCard class="panel border-white/[.12] bg-popover/90">
            <div class="mb-6 flex flex-wrap items-start gap-3" data-select-overlay>
              <AppInput v-model="pluginSearch" type="search" class="mt-0! w-full min-h-[2.7rem] sm:w-56!"
                :placeholder="$t('searchPlugins')" :aria-label="$t('searchPlugins')" />
              <AppSelect v-model="activeCategory" class="mt-0! w-full sm:w-48!" :label="$t('pluginCategory')"
                :options="categoryOptions" />
              <AppSelect v-model="origin" class="mt-0! w-full sm:w-48!" :label="$t('market.origin')" :options="[
                { value: 'all', label: $t('market.allOrigins') },
                { value: 'builtin', label: $t('builtIn') },
                { value: 'installed', label: $t('installedPluginPackages') },
              ]" />
            </div>
            <AppText v-if="!sections.length" variant="muted" class="text-sm">
              {{ $t('market.empty') }}
            </AppText>
            <section v-for="(section, index) in sections" :key="section.id"
              :aria-labelledby="`plugin-section-${section.id}`" class="grid gap-5"
              :class="{ 'mt-6 border-t border-white/10 pt-6': index > 0 }">
              <AppText :id="`plugin-section-${section.id}`" as="h3" variant="heading" class="text-lg font-semibold">
                {{ section.label }}
              </AppText>
              <div v-for="group in section.groups" :key="group.id" class="grid gap-3">
                <AppText v-if="activeCategory === 'all'" as="h4" variant="muted" class="text-sm font-medium">
                  {{ group.label }}
                </AppText>
                <PluginCatalogList :plugins="group.plugins" @select="selectedPlugin = $event" />
              </div>
            </section>
            <AppPagination v-if="pages > 1" v-model="page" class="mt-6 justify-center" :pages="pages"
              :label="$t('market.pagination')" :previous-label="$t('market.previousPage')"
              :next-label="$t('market.nextPage')" />
            <div v-if="store.pluginErrors.length" id="plugin-loading-errors"
              class="mt-4 rounded-xl border border-rose-300/20 bg-rose-300/[.05] p-4">
              <AppText class="text-xs font-semibold text-rose-200">
                {{ $t('somePluginFilesCouldNotBeLoaded') }}
              </AppText>
              <div v-for="item in store.pluginErrors" :key="item.file" class="mt-2 text-xs text-rose-100/70">
                <AppText>{{ item.file }} · {{ item.error }}</AppText>
              </div>
            </div>
          </AppCard>
          <PluginPackageUpload :busy="busy" :revision="uploadRevision" @install="installPlugin" />
        </div>
      </template>
      <template #default="{ tab }">
        <PluginMarketplace v-if="view === tab.value" :updates="view === 'updates'" v-model:busy="busy" />
      </template>
    </AppTabs>
    <PluginDetailsDialog v-if="selectedPlugin" :plugin="selectedPlugin" :busy="busy" @dismiss="selectedPlugin = null"
      @uninstall="uninstallPlugin" />
  </div>
</template>
