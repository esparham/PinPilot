<script setup lang="ts">
import type { DeviceDefinition } from '~/types/pinpilot';
import { sourceCategory } from '~/utils/pinpilot/sources';

const props = defineProps<{ definitions: DeviceDefinition[] }>();
defineEmits<{ close: []; select: [definition: DeviceDefinition] }>();
const { search: pluginSearch, matches: matchingSources } = usePluginSearch(
  toRef(props, 'definitions'),
);

function sourceTag(kind: string) {
  return sourceCategory(
    props.definitions.find((item) => item.kind === kind),
    kind,
  );
}
</script>

<template>
  <AppModal
    aria-labelledby="source-picker-title"
    dismiss-on-backdrop
    @dismiss="$emit('close')"
    class="flex max-h-[calc(100dvh-1.5rem)] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl"
  >
    <header
      class="flex shrink-0 items-start justify-between gap-4 border-b border-white/[.08] p-4 sm:p-5"
    >
      <div class="min-w-0">
        <AppText
          variant="plain"
          as="h2"
          id="source-picker-title"
          class="text-xl font-semibold"
        >
          {{ $t('availableSourceTypes') }}
        </AppText>
        <AppText variant="plain" class="mt-1 text-xs text-slate-400">
          {{ $t('theseRunOnTheHostAndNeed') }}
        </AppText>
      </div>
      <AppButton
        variant="plain"
        type="button"
        class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5"
        :aria-label="$t('closeDialog')"
        @click="$emit('close')"
      >
        ×
      </AppButton>
    </header>
    <div class="shrink-0 px-4 pt-4 sm:px-5 sm:pt-5">
      <AppInput
        variant="plain"
        v-model="pluginSearch"
        type="search"
        data-modal-focus
        class="field-control"
        :placeholder="$t('searchPlugins')"
        :aria-label="$t('searchPlugins')"
      />
    </div>
    <div class="grid min-h-0 gap-3 overflow-y-auto p-4 sm:grid-cols-2 sm:p-5">
      <SourceTypeCard
        v-for="definition in matchingSources"
        :key="definition.kind"
        :name="definition.name"
        :description="definition.description"
        :outputs="definition.outputs"
        :tag="sourceTag(definition.kind)"
        @select="$emit('select', definition)"
      />
      <AppText
        variant="plain"
        v-if="!matchingSources.length"
        role="status"
        class="text-xs text-slate-400 sm:col-span-2"
      >
        {{
          $t(
            definitions.length
              ? 'noMatchingPlugins'
              : 'noVirtualSourceTypesAreInstalled',
          )
        }}
      </AppText>
    </div>
  </AppModal>
</template>
