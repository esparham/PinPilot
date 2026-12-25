<script setup lang="ts">
const { t } = useI18n();
const props = defineProps<{
  provider: string;
  credentialId: string;
  baseUrl: string;
}>();
const model = defineModel<string>();
const models = ref<string[]>([]);
const search = ref('');
const error = ref('');
const loading = ref(false);
const loaded = ref(false);
const canLoad = computed(() =>
  props.provider === 'local' ? !!props.baseUrl.trim() : !!props.credentialId,
);
const choices = computed(() =>
  models.value.map((id) => ({ value: id, label: id })),
);
const matches = computed(() =>
  choices.value.filter((item) =>
    item.label.toLowerCase().includes(search.value.trim().toLowerCase()),
  ),
);
let pending: AbortController | undefined;

watch(
  () => [props.provider, props.credentialId, props.baseUrl],
  () => {
    pending?.abort();
    pending = undefined;
    loading.value = false;
    loaded.value = false;
    models.value = [];
    search.value = '';
    error.value = '';
  },
);
onBeforeUnmount(() => pending?.abort());

async function loadModels() {
  const request = new AbortController();
  pending = request;
  loading.value = true;
  error.value = '';
  try {
    const result = await $fetch<string[]>('/api/sources/ai/models', {
      method: 'POST',
      body: {
        provider: props.provider,
        credential_id: props.credentialId,
        base_url: props.baseUrl,
      },
      signal: request.signal,
    });
    if (pending !== request) return;
    models.value = result;
    loaded.value = true;
  } catch (failure: any) {
    if (pending !== request) return;
    error.value = failure?.data?.detail || t('aiCouldNotLoadModels');
  } finally {
    if (pending === request) {
      loading.value = false;
      pending = undefined;
    }
  }
}
</script>

<template>
  <div class="grid min-w-0 grid-cols-1 gap-2">
    <AppText variant="plain" as="label" class="field-label">
      {{ $t('aiModelId') }}
      <AppInput
        variant="plain"
        :value="model"
        type="text"
        maxlength="200"
        required
        class="field-control"
        autocomplete="off"
        @input="model = ($event.target as HTMLInputElement).value"
      />
    </AppText>
    <div class="flex flex-wrap items-center gap-2">
      <AppButton
        variant="plain"
        type="button"
        class="device-action"
        :disabled="!canLoad || loading"
        @click="loadModels"
      >
        {{ loading ? $t('aiLoadingModels') : $t('aiLoadModels') }}
      </AppButton>
      <AppSelect
        v-if="models.length"
        :model-value="model || ''"
        v-model:search="search"
        class="min-w-0 max-w-full flex-[1_1_12rem]"
        :label="$t('aiAvailableModels')"
        :placeholder="$t('aiSearchModels')"
        :options="choices"
        :search-options="matches"
        :empty-search-label="$t('aiNoMatchingModels')"
        @update:model-value="model = $event"
      />
    </div>
    <AppText
      variant="plain"
      v-if="error"
      role="alert"
      class="text-xs text-rose-300"
    >
      {{ error }}
    </AppText>
    <AppText
      variant="plain"
      v-else-if="loaded && !models.length"
      role="status"
      class="text-xs text-slate-400"
    >
      {{ $t('aiNoModels') }}
    </AppText>
    <AppText
      variant="plain"
      v-else-if="!canLoad && provider !== 'local'"
      class="text-xs text-slate-400"
    >
      {{ $t('aiSelectKeyToLoadModels') }}
    </AppText>
  </div>
</template>
