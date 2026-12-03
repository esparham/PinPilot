<script setup lang="ts">
import type { Route, WorkflowStep } from '~/utils/workflow'

type Option = { value: string; label: string }
defineProps<{
  step: WorkflowStep
  label: string
  parents: Option[]
  branches: Option[]
  devices: Option[]
  actions: Option[]
}>()
const emit = defineEmits<{ rename: [string]; parent: [string]; branch: [Route]; device: [string]; action: [string] }>()
</script>

<template>
  <details class="rounded-lg border border-slate-700/60 px-3 py-2.5" :open="step.kind === 'action' && !actions.some(option => option.value === step.capability) || undefined">
    <summary class="cursor-pointer text-xs text-slate-300">{{ $t('stepSettings') }}</summary>
    <div class="mt-3 space-y-3">
      <label class="field-label">{{ $t('stepName') }}
        <input :value="step.name" maxlength="100" :placeholder="label" class="field-control" @input="emit('rename', ($event.target as HTMLInputElement).value)">
      </label>
      <div v-if="step.after" class="field-label">{{ $t('runsAfter') }}
        <AppSelect :label="$t('runsAfter')" :model-value="step.after" :options="parents" @update:model-value="emit('parent', $event)" />
      </div>
      <div v-if="branches.length" class="field-label">{{ $t('branch') }}
        <AppSelect :label="$t('branch')" :model-value="step.route" :options="branches" @update:model-value="emit('branch', $event as Route)" />
      </div>
      <template v-if="step.kind === 'action' && !['__mqtt_publish', '__webhook_send'].includes(step.capability || '')">
        <div class="field-label">{{ $t('deviceOrDataSource') }}
          <AppSelect :label="$t('deviceOrDataSource')" :placeholder="$t('chooseADeviceOrDataSource')" :model-value="step.device_id || ''" :options="devices" @update:model-value="emit('device', $event)" />
        </div>
        <div v-if="actions.length" class="field-label">{{ $t('action') }}
          <AppSelect :label="$t('action')" :placeholder="$t('chooseAnAction')" :model-value="step.capability || ''" :options="actions" @update:model-value="emit('action', $event)" />
        </div>
      </template>
    </div>
  </details>
</template>
