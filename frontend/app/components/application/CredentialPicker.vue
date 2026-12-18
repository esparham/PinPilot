<script setup lang="ts">
const { t } = useI18n()
const props = defineProps<{ label?: string; emptyLabel?: string; placeholder?: string }>()
const model = defineModel<string>()
const { data, status } = useFetch<{ id: string; name: string }[]>('/api/credentials', { server: false })
const options = computed(() => {
  const empty = { value: '', label: props.emptyLabel || t('noSavedCredential') }
  const credentials = [
    ...(model.value && !data.value?.some(item => item.id === model.value)
      ? [{ value: model.value, label: t('savedCredentialUnavailable'), disabled: true }]
      : []),
    ...(data.value || []).map(item => ({ value: item.id, label: item.name })),
  ]
  if (!props.placeholder) return [empty, ...credentials]
  return model.value ? [...credentials, empty] : credentials
})
</script>

<template>
  <div class="field-label">
    {{ label || $t('savedCredential') }}
    <AppSelect :label="label || $t('savedCredential')" :model-value="model || ''" :options="options" :placeholder="placeholder"
      :disabled="status === 'pending' || !options.length" @update:model-value="model = $event" />
    <AppText variant="plain" v-if="status === 'error'" class="mt-1 text-xs text-rose-300">{{ $t('couldNotLoadCredentials') }}</AppText>
    <NuxtLink to="/settings#credentials" class="mt-1 inline-block text-xs text-emerald-300 underline">{{ $t('manageCredentials') }}</NuxtLink>
  </div>
</template>
