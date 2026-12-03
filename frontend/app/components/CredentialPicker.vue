<script setup lang="ts">
const { t } = useI18n()
const props = defineProps<{ label?: string; emptyLabel?: string }>()
const model = defineModel<string>()
const { data, status } = useFetch<{ id: string; name: string }[]>('/api/credentials', { server: false })
const options = computed(() => [
  { value: '', label: props.emptyLabel || t('noSavedCredential') },
  ...(model.value && !data.value?.some(item => item.id === model.value)
    ? [{ value: model.value, label: t('savedCredentialUnavailable'), disabled: true }]
    : []),
  ...(data.value || []).map(item => ({ value: item.id, label: item.name })),
])
</script>

<template>
  <div class="field-label">
    {{ label || $t('savedCredential') }}
    <AppSelect :label="label || $t('savedCredential')" :model-value="model || ''" :options="options"
      :disabled="status === 'pending'" @update:model-value="model = $event" />
    <p v-if="status === 'error'" class="mt-1 text-xs text-rose-300">{{ $t('couldNotLoadCredentials') }}</p>
    <NuxtLink to="/settings#credentials" class="mt-1 inline-block text-xs text-emerald-300 underline">{{ $t('manageCredentials') }}</NuxtLink>
  </div>
</template>
