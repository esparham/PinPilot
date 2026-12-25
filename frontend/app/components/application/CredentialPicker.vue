<script setup lang="ts">
const { t } = useI18n();
const props = defineProps<{
  label?: string;
  emptyLabel?: string;
  placeholder?: string;
}>();
const model = defineModel<string>();
const formOpen = ref(false);
const { data, status, refresh } = useFetch<{ id: string; name: string }[]>(
  '/api/credentials',
  { key: 'credentials', server: false },
);
const options = computed(() => {
  const empty = {
    value: '',
    label: props.emptyLabel || t('noSavedCredential'),
  };
  const credentials = [
    ...(model.value && !data.value?.some((item) => item.id === model.value)
      ? [
          {
            value: model.value,
            label: t('savedCredentialUnavailable'),
            disabled: true,
          },
        ]
      : []),
    ...(data.value || []).map((item) => ({ value: item.id, label: item.name })),
  ];
  if (!props.placeholder) return [empty, ...credentials];
  return model.value ? [...credentials, empty] : credentials;
});
function selectNewCredential(credential: { id: string; name: string }) {
  data.value = [
    ...(data.value ?? []).filter((item) => item.id !== credential.id),
    credential,
  ];
  model.value = credential.id;
  formOpen.value = false;
  void refresh();
}
</script>

<template>
  <div class="field-label">
    {{ label || $t('savedCredential') }}
    <AppSelect
      :label="label || $t('savedCredential')"
      :model-value="model || ''"
      :options="options"
      :placeholder="placeholder"
      :disabled="status === 'pending' || !options.length"
      @update:model-value="model = $event"
    />
    <AppText
      variant="plain"
      v-if="status === 'error'"
      class="mt-1 text-xs text-rose-300"
    >
      {{ $t('couldNotLoadCredentials') }}
    </AppText>
    <AppButton
      variant="plain"
      class="app-link mt-1 text-xs underline"
      @click="formOpen = true"
    >
      {{ $t('addCredential') }}
    </AppButton>
    <AppModalTransition>
      <CredentialFormModal
        v-if="formOpen"
        @dismiss="formOpen = false"
        @saved="selectNewCredential"
      />
    </AppModalTransition>
  </div>
</template>
