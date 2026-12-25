<script setup lang="ts">
const { t } = useI18n();
defineProps<{ hideAuthentication?: boolean }>();
const method = defineModel<string>('method');
const auth = defineModel<string>('auth');

const methods = ['GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE'].map(
  (value) => ({ value, label: value }),
);
const authOptions = computed(() => [
  { value: 'none', label: t('noAuthentication') },
  { value: 'bearer', label: t('bearerToken') },
  { value: 'basic', label: t('usernameAndPassword') },
  { value: 'api_key', label: t('apiKeyHeader') },
]);
</script>

<template>
  <div class="@container space-y-4">
    <div class="grid grid-cols-1 items-end gap-4 @min-[29rem]:grid-cols-2">
      <slot name="source" />
      <slot name="method">
        <div class="grid gap-1.5">
          <span class="field-label">{{ $t('method') }}</span>
          <AppSelect
            :label="$t('method')"
            :model-value="method || 'GET'"
            :options="methods"
            @change="method = $event"
          />
        </div>
      </slot>
    </div>

    <slot name="url" />

    <div
      v-if="!hideAuthentication"
      class="grid grid-cols-1 gap-4 @min-[29rem]:grid-cols-2"
    >
      <div class="grid gap-1.5">
        <span class="field-label">{{ $t('authentication') }}</span>
        <AppSelect
          :label="$t('authentication')"
          :model-value="auth || 'none'"
          :options="authOptions"
          @change="auth = $event"
        />
      </div>
      <slot name="request-setting" />
    </div>

    <slot name="credentials" />
    <slot name="advanced" />
  </div>
</template>
