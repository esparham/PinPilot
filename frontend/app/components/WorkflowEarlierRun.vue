<script setup lang="ts">
defineProps<{
  label: string
  busy?: string
  editSample?: boolean
  captureSample?: boolean
  skipped?: boolean
}>()
const sample = defineModel<string>({ required: true })
const emit = defineEmits<{ run: []; capture: [] }>()
</script>

<template>
  <div class="space-y-2">
    <details v-if="editSample" class="detail">
      <summary>{{ $t('enterSampleJson') }}</summary>
      <label class="field-label mt-2">{{ $t('eventPayload') }}
        <textarea v-model="sample" rows="5" class="field-control font-mono text-xs" spellcheck="false" :disabled="!!busy" />
      </label>
    </details>
    <div class="flex flex-wrap gap-2">
      <button v-if="captureSample" type="button" class="device-action text-xs" :disabled="!!busy" @click="emit('capture')">
        {{ $t('captureNextEvent') }}
      </button>
      <button type="button" class="device-action text-xs" :disabled="!!busy" @click="emit('run')">{{ busy || label }}</button>
    </div>
    <p v-if="skipped" class="text-xs text-slate-400">{{ $t('thisSampleTookADifferentBranchThe') }}</p>
  </div>
</template>
