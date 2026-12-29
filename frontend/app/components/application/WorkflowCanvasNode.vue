<script setup lang="ts">
import AutomationCanvasTile from './AutomationCanvasTile.vue'
import AutomationOutputPort from './AutomationOutputPort.vue'
import {
  useWorkflowLabels,
  type Route,
  type StepKind,
  type StepRun,
} from '~/utils/workflow'
const { runStatusLabel, stepLabel } = useWorkflowLabels()
const statusMarks: Record<StepRun['status'], string> = {
  succeeded: '✓',
  failed: '!',
  pinned: '◆',
  skipped: '–',
  waiting: '◷',
  cancelled: '×',
  interrupted: '!',
}

defineOptions({ name: 'WorkflowCanvasNode' })
defineProps<{
  kind: StepKind
  hasName: boolean
  x: number
  y: number
  width: number
  dragging: boolean
  selected: boolean
  disabled?: boolean
  triggerReady: boolean
  progress?: 'running' | 'finished'
  status?: StepRun['status']
  invalid: boolean
  name: string
  icon: string
  parent: boolean
  ports: { value: Route; label: string; y: number }[]
  height: number
  wireTarget: boolean
  armed: boolean
  availableOutputs?: Route[]
  canWire: boolean
}>()
const emit = defineEmits<{
  dragStart: [event: PointerEvent]
  moveKeys: [event: KeyboardEvent]
  select: [event: MouseEvent]
  edit: []
  skip: []
  remove: []
  outputDown: [event: PointerEvent, route: Route]
  outputClick: [event: MouseEvent, route: Route]
  inputClick: []
}>()
</script>

<template>
  <AutomationCanvasTile
    :kind="kind"
    :icon="kind === 'trigger' && !triggerReady ? '+' : icon"
    :x="x"
    :y="y"
    :width="width"
    :height="height"
    :selected="selected"
    :dragging="dragging"
    :disabled="disabled"
    :target="wireTarget || armed"
    :empty="kind === 'gap' || (kind === 'trigger' && !triggerReady)"
    :active="!!progress"
    :status="status"
    :progress="progress"
    :action-label="$t('workflowStepActions', [name])"
    @drag-start="emit('dragStart', $event)"
    @move-keys="emit('moveKeys', $event)"
    @select="emit('select', $event)"
  >
    <span v-if="kind === 'trigger' && !triggerReady">
      {{ $t('addTrigger') }}
    </span>
    <span v-else class="min-w-0">
      <span
        v-if="kind === 'trigger' || hasName"
        class="block truncate text-[10px] font-medium text-slate-400"
      >
        {{ kind === 'trigger' ? $t('trigger') : stepLabel(kind) }}
      </span>
      <span class="line-clamp-2 break-words leading-tight" :title="name">
        {{ kind === 'gap' ? $t('emptyWorkflowStep') : name }}
      </span>
    </span>
    <span
      v-if="progress === 'running'"
      class="step-status step-running-mark"
      :title="runStatusLabel('running')"
    >
      <span class="sr-only">{{ runStatusLabel('running') }}</span>
    </span>
    <span
      v-else-if="invalid"
      class="step-status text-amber-300!"
      :title="$t('reviewInvalidWorkflowBindings')"
    >
      <span aria-hidden="true">!</span>
      <span class="sr-only">{{ $t('reviewInvalidWorkflowBindings') }}</span>
    </span>
    <span
      v-else-if="status"
      :data-status="status"
      class="step-status"
      :title="runStatusLabel(status!)"
    >
      <span aria-hidden="true">{{ statusMarks[status!] }}</span>
      <span class="sr-only">{{ runStatusLabel(status!) }}</span>
    </span>
    <template #actions>
      <AppButton
        variant="plain"
        type="button"
        class="canvas-button"
        :disabled="disabled"
        @click="emit('edit')"
      >
        {{
          kind === 'trigger' && !triggerReady
            ? $t('addTrigger')
            : kind === 'gap'
              ? $t('replaceWorkflowStep')
              : $t('edit')
        }}
      </AppButton>
      <AppButton
        variant="plain"
        v-if="parent"
        type="button"
        class="canvas-button step-remove"
        :aria-label="$t(kind === 'gap' ? 'removeWorkflowGap' : 'removeStep')"
        :disabled="disabled"
        @click="kind === 'gap' ? emit('skip') : emit('remove')"
      >
        {{ $t('remove') }}
      </AppButton>
    </template>
    <template #ports>
      <AppButton
        v-if="parent"
        variant="plain"
        class="input-port"
        :data-target="wireTarget || armed"
        :aria-label="$t('reconnectStepInput', [name])"
        :aria-pressed="armed"
        :title="$t('reconnectStepInput', [name])"
        :disabled="!canWire"
        @click="emit('inputClick')"
        ><span
      /></AppButton>
      <div
        v-for="port in ports"
        :key="port.value"
        class="port-row"
        :data-route="port.value"
        :style="{ top: port.y + 'px' }"
      >
        <span v-if="port.label" class="port-label" :title="port.label">{{
          port.label
        }}</span>
        <AutomationOutputPort
          v-if="kind !== 'gap'"
          :available="availableOutputs?.includes(port.value)"
          :disabled="
            !canWire ||
            (!!availableOutputs && !availableOutputs.includes(port.value))
          "
          :label="
            port.label
              ? $t('addStepOnBranch', [port.label])
              : $t('addStepAfterValue', [name])
          "
          :title="$t('workflowOutputHint')"
          @pointerdown="emit('outputDown', $event, port.value)"
          @click="emit('outputClick', $event, port.value)"
        />
        <span v-else class="gap-port" />
      </div>
    </template>
  </AutomationCanvasTile>
</template>

<style scoped>
.step-status {
  margin-left: auto;
  color: var(--color-emerald-300);
}
.step-status[data-status='failed'],
.step-remove {
  color: var(--color-rose-300);
}
.step-running-mark {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: currentColor;
}
.port-row {
  position: absolute;
  left: 1px;
  right: 0;
  height: 26px;
  display: flex;
  align-items: center;
  justify-content: end;
  translate: 0 -50%;
  pointer-events: none;
}
.port-label {
  width: 100%;
  padding: 3px 15px;
  border-top: 1px solid
    color-mix(in srgb, var(--color-slate-600) 55%, transparent);
  font-size: 0.69rem;
  font-weight: 600;
  color: var(--color-slate-300);
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
}
.port-label::before {
  content: '';
  display: inline-block;
  width: 5px;
  height: 5px;
  margin-right: 7px;
  border-radius: 50%;
  vertical-align: middle;
  background: var(--color-slate-400);
}
[data-route='true'] .port-label::before,
[data-route='received'] .port-label::before,
[data-route='each'] .port-label::before {
  background: var(--color-emerald-300);
}
[data-route='false'] .port-label::before,
[data-route='timeout'] .port-label::before {
  background: var(--color-amber-300);
}
.input-port {
  position: absolute;
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  pointer-events: auto;
  border-radius: 50%;
  touch-action: none;
  cursor: crosshair;
}
.input-port {
  left: 0;
  top: 32px;
  translate: -50% -50%;
}
.input-port span,
.gap-port {
  display: grid;
  place-items: center;
  border-radius: 50%;
  border: 1.5px solid var(--color-slate-500);
  background: var(--color-raised);
  color: var(--color-slate-200);
  line-height: 1;
}
.input-port span,
.gap-port {
  width: 10px;
  height: 10px;
}
.gap-port {
  translate: 50% 0;
}
.input-port:hover span,
.input-port[data-target='true'] span {
  border-color: var(--color-emerald-300);
  color: var(--color-emerald-300);
}
</style>
