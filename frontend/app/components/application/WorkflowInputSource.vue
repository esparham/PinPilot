<script setup lang="ts">
import type { Binding } from '~/utils/workflow'

defineOptions({ name: 'WorkflowInputSource' })
defineProps<{
  stepId: string
  triggerStep: boolean
  output?: unknown
  open: boolean
  name: string
  canEditTriggerSample: boolean
  sampleText: string
  samplePlaceholder?: string
  busy: boolean
  canCaptureTriggerSample: boolean
  sampleFromOutputs: boolean
  skipped: boolean
  declaredOutput?: unknown
  selectedBinding?: string
}>()
const emit = defineEmits<{ sample: [value: string]; capture: []; pick: [value: Binding]; invalidate: [] }>()
</script>

<template>
  <details class="workflow-detail" :open="open">
    <summary>{{ name }}</summary>
    <div class="mt-2 space-y-2">
      <template v-if="triggerStep">
        <details v-if="canEditTriggerSample" class="workflow-detail">
          <summary>{{ $t('enterSampleJson') }}</summary>
          <AppText variant="plain" as="label" class="field-label mt-2">{{ $t('eventPayload') }}
            <AppTextarea variant="plain" :model-value="sampleText" :placeholder="samplePlaceholder" rows="5" class="field-control font-mono text-xs" spellcheck="false"
              :disabled="!!busy" @update:model-value="emit('sample', String($event))" @input="emit('invalidate')" />
          </AppText>
        </details>
        <AppButton variant="plain" v-if="canCaptureTriggerSample" type="button" class="device-action text-xs" :disabled="!!busy" @click="emit('capture')">
          {{ $t('captureNextEvent') }}
        </AppButton>
        <AppText variant="plain" v-if="canCaptureTriggerSample && sampleFromOutputs
          && !output && !sampleText.trim()" class="text-xs text-slate-400">{{ $t('captureOrEnterTriggerSample') }}</AppText>
      </template>
      <AppText variant="plain" v-if="skipped" class="text-xs text-slate-400">{{ $t('thisSampleTookADifferentBranchThe') }}</AppText>
      <WorkflowOutputPin :step-id="stepId" :output="output" :sample="triggerStep" />
      <WorkflowOutput :step="stepId" :value="output ?? declaredOutput" :fields-only="!output"
        :selected-binding="selectedBinding"
        map @pick="emit('pick', $event)" />
    </div>
  </details>
</template>
