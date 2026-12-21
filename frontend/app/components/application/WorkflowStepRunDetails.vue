<script setup lang="ts">
import type { StepRun } from '~/utils/workflow'

defineOptions({ name: 'WorkflowStepRunDetails' })
defineProps<{ item: StepRun; name: string; status: string; canReplay: boolean; busy: boolean }>()
const emit = defineEmits<{ replay: [] }>()
</script>

<template>
  <details class="workflow-detail">
    <summary>{{ name }} · {{ status }}<span v-if="item.duration_ms !== undefined"> · {{ item.duration_ms }} ms</span></summary>
    <AppText variant="plain" v-if="item.error" class="mt-2 text-xs text-rose-300">{{ item.error }}</AppText>
    <pre v-if="item.script_output" class="mt-2 max-h-48 overflow-auto whitespace-pre-wrap text-xs" :aria-label="$t('scriptOutput')">{{ item.script_output }}</pre>
    <pre v-if="item.inputs || item.output" class="mt-2 max-h-64 overflow-auto whitespace-pre-wrap break-all text-xs">{{ JSON.stringify({ inputs: item.inputs, output: item.output }, null, 2) }}</pre>
    <AppButton variant="plain" v-if="item.status === 'failed' && canReplay" type="button" class="workflow-secondary mt-2" :disabled="!!busy" @click="emit('replay')">{{ $t('replayInDraft') }}</AppButton>
  </details>
</template>
