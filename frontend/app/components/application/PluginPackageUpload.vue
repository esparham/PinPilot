<script setup lang="ts">
const props = defineProps<{ busy: boolean; revision: number }>();
const emit = defineEmits<{ install: [file: File] }>();
const pluginFile = ref<File | null>(null);

watch(
  () => props.revision,
  () => {
    pluginFile.value = null;
  },
);

function submit() {
  if (pluginFile.value) emit('install', pluginFile.value);
}
</script>

<template>
  <AppForm class="panel [--app-gap:1rem]" :busy="busy" @submit.prevent="submit">
    <AppText
      as="label"
      variant="label"
      class="field-label"
      :class="busy ? 'cursor-not-allowed' : 'cursor-pointer'"
    >
      {{ $t('installAPluginFile') }}
      <AppFileInput
        :key="revision"
        accept=".pinpilot.zip,.zip,application/zip"
        :disabled="busy"
        required
        class="file:mr-3 file:rounded-md file:border-0 file:bg-white/10 file:px-3 file:py-2 file:text-xs file:text-slate-200 file:[cursor:inherit]"
        @files="pluginFile = $event[0] ?? null"
      />
    </AppText>
    <AppText variant="muted">{{ $t('pluginPackageUploadHint') }}</AppText>
    <AppButton
      type="submit"
      variant="primary"
      :disabled="busy || !pluginFile"
      class="w-full"
    >
      {{ busy ? $t('working') : $t('installPlugin') }}
    </AppButton>
  </AppForm>
</template>
