<script setup lang="ts">
import type { MachineDraft, MachinePreview, MachineTransition } from '~/utils/stateMachine'

const { t } = useI18n()
const states = ['locked', 'unlocked', 'open']
const initial = 'locked'
const rules = [
  { event: 'unlock', source: 'locked', target: 'unlocked' },
  { event: 'open', source: 'unlocked', target: 'open' },
  { event: 'close', source: 'open', target: 'locked' },
]
const transitions: MachineTransition[] = rules.map(rule => ({
  ...rule,
  id: rule.event + '-door',
  kind: 'event',
  device_id: null,
  seconds: 60,
  action: null,
  condition: rule.event === 'unlock' ? {
    mode: 'all',
    javascript: '',
    rules: [{
      left: { $ref: { step: 'event', path: ['payload', 'hasKey'] } },
      comparison: 'eq',
      right: true,
    }],
  } : null,
}))
const stateName = (id: string) => t('smLesson.states.' + id)
const draft = computed<MachineDraft>(() => ({
  name: t('smLesson.title'),
  initial,
  states: states.map(id => ({
    id,
    name: stateName(id),
    position: null,
    entry: null,
    exit: null,
  })),
  transitions,
}))

const open = ref(false)
const state = ref(initial)
const hasKey = ref(false)
const busy = ref(false)
const error = ref('')
const lastStep = ref<{ edge: MachineTransition; result: MachinePreview }>()
const feedback = computed(() => {
  if (!lastStep.value) return t('smLesson.tryUnlock')
  const { edge, result } = lastStep.value
  const params = {
    event: t('smLesson.events.' + edge.event),
    from: stateName(edge.source),
    state: stateName(result.target),
  }
  if (result.transition) return t('smLesson.moved', params)
  return t(result.conditions.length ? 'smLesson.blocked' : 'smLesson.ignored', params)
})

async function send(edge: MachineTransition) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    const result = await $fetch<MachinePreview>('/api/state-machines/preview', {
      method: 'POST',
      body: {
        draft: draft.value,
        state: state.value,
        name: edge.event,
        payload: { hasKey: hasKey.value },
      },
    })
    state.value = result.target
    lastStep.value = { edge, result }
  } catch (err) {
    const detail = (err as { data?: { detail?: unknown } })?.data?.detail
    error.value = typeof detail === 'string' ? detail : t('smRequestFailed')
  } finally {
    busy.value = false
  }
}

function reset() {
  state.value = initial
  hasKey.value = false
  lastStep.value = undefined
  error.value = ''
}
</script>

<template>
  <AppButton variant="plain" class="workflow-button" @click="open = true">
    {{ $t('smLesson.launch') }}
  </AppButton>
  <AppDialog v-model:open="open" :label="$t('smLesson.title')" class="machine-preview-dialog">
    <div class="workflow-editor-bar border-b border-slate-700">
      <h2 class="text-base font-semibold">{{ $t('smLesson.title') }}</h2>
      <AppButton variant="plain" class="workflow-button" @click="open = false">
        {{ $t('smClose') }}
      </AppButton>
    </div>

    <div class="space-y-5 p-4 text-sm">
      <p>{{ $t('smLesson.intro') }}</p>

      <section>
        <h3 class="mb-2 font-semibold">{{ $t('smLesson.current', { state: stateName(state) }) }}</h3>
        <ul class="grid grid-cols-3 gap-1.5 sm:gap-2">
          <li
            v-for="id in states"
            :key="id"
            :aria-current="id === state ? 'true' : undefined"
            class="rounded-lg border px-1 py-2 text-center sm:px-2"
            :class="id === state ? 'border-current bg-current/10 font-bold' : 'border-slate-700'"
          >
            {{ stateName(id) }}
          </li>
        </ul>
      </section>

      <section class="space-y-2">
        <h3 class="font-semibold">{{ $t('smLesson.sendEvent') }}</h3>
        <label class="inline-flex items-center gap-2">
          <input v-model="hasKey" class="app-checkbox" type="checkbox" :disabled="busy" />
          {{ $t('smLesson.hasKey') }}
        </label>

        <ul class="divide-y divide-slate-700 rounded-lg border border-slate-700">
          <li v-for="edge in transitions" :key="edge.id" class="flex flex-wrap items-center gap-x-3 gap-y-1 px-3 py-2">
            <AppButton variant="plain" class="workflow-button" :disabled="busy" @click="send(edge)">
              {{ $t('smLesson.events.' + edge.event) }}
            </AppButton>
            <span>
              {{ $t('smLesson.rule', { from: stateName(edge.source), to: stateName(edge.target) }) }}
              <span v-if="edge.condition">· {{ $t('smLesson.keyRequired') }}</span>
            </span>
          </li>
        </ul>
      </section>

      <div class="rounded-lg border border-slate-700 p-3">
        <p role="status">{{ busy ? $t('smLesson.checking') : feedback }}</p>
        <p v-if="error" role="alert" class="mt-1 text-rose-300">{{ error }}</p>
      </div>

      <p>{{ $t('smLesson.pinpilot') }}</p>
      <AppButton variant="plain" class="workflow-button" :disabled="busy" @click="reset">
        {{ $t('smLesson.reset') }}
      </AppButton>
    </div>
  </AppDialog>
</template>
