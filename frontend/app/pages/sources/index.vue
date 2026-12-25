<script setup lang="ts">
const {
  store,
  pickerOpen,
  builderOpen,
  editing,
  builderKind,
  builderKindName,
  builderKindDescription,
  builderDefinition,
  sourceDefinitions,
  sources,
  openNew,
  openEdit,
  closeBuilder,
  removeSource,
  sourceTag,
  configSummary,
  workflowsUsing,
} = useSourcesWorkspace();
</script>

<template>
  <div>
    <AppText variant="plain" class="mb-6 max-w-2xl text-sm text-slate-400">
      {{ $t('runSourcesOnDemandInspectTheirOutputs') }}
    </AppText>

    <!-- Configured sources -->
    <AppCard variant="plain" as="section" class="panel mb-6">
      <div class="section-head flex-wrap">
        <div>
          <AppText variant="plain" as="h2" class="section-title">
            {{ $t('yourSources') }}
            <span class="ml-2 text-sm font-normal text-slate-500">
              {{ sources.length }}
            </span>
          </AppText>
        </div>
        <div class="flex flex-wrap gap-2">
          <NuxtLink to="/history" class="device-action">
            {{ $t('outputHistory') }}
          </NuxtLink>
          <AppButton
            variant="plain"
            type="button"
            class="device-action device-action-on"
            aria-haspopup="dialog"
            @click="pickerOpen = true"
          >
            {{ $t('addADataSource') }}
          </AppButton>
        </div>
      </div>

      <div v-if="sources.length" class="space-y-3">
        <SourceCard
          v-for="device in sources"
          :key="device.id"
          :device="device"
          :board="store.board"
          :definition="
            sourceDefinitions.find((item) => item.kind === device.kind)
          "
          :tag="sourceTag(device.kind)"
          :summary="configSummary(device)"
          :workflow-count="workflowsUsing(device.id)"
          @edit="openEdit"
          @remove="removeSource"
        />
      </div>

      <div v-else class="empty-state">
        <div class="empty-glyph">⇄</div>
        <AppText variant="plain" class="font-medium">
          {{ $t('noDataSourcesYet') }}
        </AppText>
      </div>
    </AppCard>

    <AppModalTransition>
      <SourceTypePicker
        v-if="pickerOpen"
        :definitions="sourceDefinitions"
        @close="pickerOpen = false"
        @select="openNew"
      />
    </AppModalTransition>

    <AppModalTransition>
      <SourceBuilder
        v-if="builderOpen"
        :device="editing"
        :kind="builderKind"
        :kind-name="builderKindName"
        :kind-description="builderKindDescription"
        :definition="builderDefinition"
        @close="closeBuilder"
        @saved="closeBuilder"
      />
    </AppModalTransition>
  </div>
</template>
