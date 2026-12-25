<script setup lang="ts">
defineOptions({ name: 'ProjectDeviceMapping' });
const props = defineProps<{
  name: string;
  kind: string;
  options: Record<string, unknown>;
  omittedOptions: string[];
  secretOptions: string[];
  busy: boolean;
  mapping: string;
  pinText: string;
  showPins: boolean;
  matching: { value: string; label: string }[];
}>();
const emit = defineEmits<{
  map: [id: string];
  pins: [value: string];
  option: [field: string, value: unknown];
  invalidate: [];
}>();
function chosenCredential(field: string) {
  const value = props.options[field];
  return value && typeof value === 'object' && 'credential_id' in value
    ? String(value.credential_id)
    : '';
}
</script>

<template>
  <fieldset
    class="space-y-2 rounded-lg border border-white/10 p-3"
    :disabled="busy"
  >
    <legend class="px-1 text-sm font-semibold">{{ name }} · {{ kind }}</legend>
    <div class="field-label">
      {{ $t('projectDeviceMapping') }}
      <AppSelect
        :model-value="mapping"
        :label="$t('projectDeviceMapping')"
        :disabled="busy"
        :options="matching"
        @update:model-value="emit('map', $event)"
      />
    </div>
    <template v-if="!mapping">
      <AppText variant="plain" as="label" v-if="showPins" class="field-label">
        {{ $t('projectBcmPins') }}
        <AppInput
          variant="plain"
          :model-value="pinText"
          class="field-control"
          @update:model-value="emit('pins', $event as string)"
          @input="emit('invalidate')"
        />
      </AppText>
      <div v-for="field in omittedOptions" :key="field" class="space-y-2">
        <CredentialPicker
          v-if="secretOptions.includes(field) && kind !== 'http_json_source'"
          :label="$t('savedCredentialForField', [field])"
          :model-value="chosenCredential(field)"
          @update:model-value="
            emit('option', field, $event ? { credential_id: $event } : '')
          "
        />
        <AppText
          v-if="!chosenCredential(field)"
          variant="plain"
          as="label"
          class="field-label"
        >
          {{ field }}
          <AppInput
            variant="plain"
            :model-value="options[field] as string"
            type="password"
            autocomplete="off"
            class="field-control"
            @update:model-value="emit('option', field, $event)"
            @input="emit('invalidate')"
          />
        </AppText>
      </div>
      <CredentialPicker
        v-if="
          kind === 'ai_source' ||
          (kind === 'http_json_source' &&
            ['bearer', 'basic', 'api_key'].includes(String(options.auth_type)))
        "
        :model-value="String(options.credential_id || '')"
        @update:model-value="emit('option', 'credential_id', $event || '')"
      />
    </template>
  </fieldset>
</template>
