<script setup lang="ts">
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

// Keep plugin-provided symbols, and draw the built-in step symbols at any zoom.
const symbolPaths: Record<string, string> = {
  '▶': 'M8 5l11 7-11 7z',
  '↯': 'M14 2 5 14h6l-1 8 9-13h-6z',
  '↗': 'M5 19 18 6M8 6h10v10',
  '≡': 'M5 6h14M5 12h14M5 18h14M9 4v4m6 2v4m-7 2v4',
  '⑂': 'M5 12h4c4 0 3-6 7-6h3m-3-3 3 3-3 3M9 12c4 0 3 6 7 6h3m-3-3 3 3-3 3',
  '⑃': 'M5 12h14M9 12c4 0 3-7 7-7h3M9 12c4 0 3 7 7 7h3',
  '▤': 'M3 5h18v14H3zM7 9h10M7 13h6',
  '{ }': 'M9 4H7v6l-3 2 3 2v6h2m6-16h2v6l3 2-3 2v6h-2',
  '↻': 'M19 11a7 7 0 1 0-2 6m2-12v6h-6',
  '◷': 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18m0 4v5l4 2',
  '⋈': 'M4 5h2c5 0 4 7 9 7h5M4 19h2c5 0 4-7 9-7m1-4 4 4-4 4',
  '↳': 'M5 4v8a3 3 0 0 0 3 3h11m-5-5 5 5-5 5',
  '↩': 'M5 11h10a4 4 0 0 1 0 8h-4M10 6l-5 5 5 5',
  '⇄': 'M3 8h16l-4-4M21 16H5l4 4',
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
  <div
    class="workflow-node absolute"
    :class="{
      'workflow-node-dragging': dragging,
      'workflow-node-selected': selected,
      'workflow-node-target': wireTarget || armed,
    }"
    :data-kind="kind"
    :style="{
      left: `${x}px`,
      top: `${y}px`,
      width: `${width}px`,
      height: `${height}px`,
    }"
  >
    <AppButton
      variant="plain"
      type="button"
      class="step-card"
      :data-kind="kind"
      :data-status="status"
      :data-progress="progress"
      :class="{
        'step-empty': kind === 'gap' || (kind === 'trigger' && !triggerReady),
      }"
      :aria-pressed="selected"
      :disabled="disabled"
      :title="$t('moveWorkflowStepHint')"
      :aria-description="$t('moveWorkflowStepHint')"
      aria-keyshortcuts="Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight"
      @pointerdown="emit('dragStart', $event)"
      @keydown="emit('moveKeys', $event)"
      @click="emit('select', $event)"
    >
      <span class="step-icon" aria-hidden="true">
        <span v-if="kind === 'trigger' && !triggerReady">+</span>
        <svg
          v-else-if="symbolPaths[icon]"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.7"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <path :d="symbolPaths[icon]" />
        </svg>
        <span v-else>{{ icon }}</span>
      </span>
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
        class="step-status"
        :title="runStatusLabel(status!)"
      >
        <span aria-hidden="true">{{ statusMarks[status!] }}</span>
        <span class="sr-only">{{ runStatusLabel(status!) }}</span>
      </span>
    </AppButton>
    <div
      v-if="selected"
      class="step-actions"
      role="group"
      :aria-label="$t('workflowStepActions', [name])"
    >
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
    </div>
    <AppButton
      v-if="parent"
      variant="plain"
      class="input-port"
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
      <AppButton
        v-if="kind !== 'gap'"
        variant="plain"
        class="output-port"
        :class="{ 'port-available': availableOutputs?.includes(port.value) }"
        :disabled="
          !canWire ||
          (!!availableOutputs && !availableOutputs.includes(port.value))
        "
        :aria-label="
          port.label
            ? $t('addStepOnBranch', [port.label])
            : $t('addStepAfterValue', [name])
        "
        :title="$t('workflowOutputHint')"
        @pointerdown="emit('outputDown', $event, port.value)"
        @click="emit('outputClick', $event, port.value)"
        ><span aria-hidden="true">+</span></AppButton
      >
      <span v-else class="gap-port" />
    </div>
  </div>
</template>

<style scoped>
.workflow-node {
  --node-accent: var(--color-sky-300);
  border-radius: 0.85rem;
  background: var(--color-raised);
  color: var(--color-slate-100);
  box-shadow:
    inset 0 0 0 1px var(--color-slate-600),
    0 4px 12px rgb(0 0 0 / 0.15);
  touch-action: none;
}
.workflow-node[data-kind='trigger'],
.workflow-node[data-kind='action'] {
  --node-accent: var(--color-emerald-300);
}
.workflow-node[data-kind='if'],
.workflow-node[data-kind='switch'],
.workflow-node[data-kind='wait'],
.workflow-node[data-kind='wait_event'],
.workflow-node[data-kind='foreach'] {
  --node-accent: var(--color-amber-300);
}
.workflow-node[data-kind='show'],
.workflow-node[data-kind='return'] {
  --node-accent: var(--color-violet-300);
}
.workflow-node-selected,
.workflow-node:focus-within {
  z-index: 1;
}
.workflow-node-selected,
.workflow-node:has(.step-card[data-progress]) {
  box-shadow:
    inset 0 0 0 1.5px var(--node-accent),
    0 0 0 4px color-mix(in srgb, var(--node-accent) 10%, transparent);
}
.workflow-node-target {
  outline: 3px solid var(--color-emerald-300);
}
.workflow-node-dragging {
  z-index: 3;
}
.step-card {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  width: 100%;
  height: 64px;
  padding: 0 16px;
  text-align: left;
  font-size: 0.85rem;
  font-weight: 650;
  user-select: none;
  border-radius: inherit;
}
.step-card:not(:disabled) {
  cursor: grab;
}
.workflow-node-dragging .step-card {
  cursor: grabbing;
}
.step-card.step-empty {
  border: 1px dashed var(--color-slate-500);
}
.step-icon {
  flex: none;
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 0.65rem;
  background: color-mix(in srgb, var(--node-accent) 13%, transparent);
  color: var(--node-accent);
  font-size: 1.2rem;
  line-height: 1;
}
.step-icon svg {
  width: 21px;
  height: 21px;
}
.step-status {
  margin-left: auto;
  color: var(--color-emerald-300);
}
[data-status='failed'] .step-status,
.step-remove {
  color: var(--color-rose-300);
}
.step-running-mark {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: currentColor;
}
.step-actions {
  position: absolute;
  bottom: calc(100% + 6px);
  left: 0;
  display: flex;
  gap: 3px;
  padding: 2px;
  border-radius: 0.45rem;
  background: var(--color-dialog);
  border: 1px solid var(--color-slate-700);
}
.step-actions .canvas-button {
  font-size: 0.7rem;
  min-height: 24px;
  border: 0;
  background: transparent;
  white-space: nowrap;
}
.step-actions .canvas-button:hover {
  background: var(--color-raised);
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
.input-port,
.output-port {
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
.output-port {
  right: 0;
  top: 50%;
  translate: 50% -50%;
}
.output-port span,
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
.output-port span {
  width: 17px;
  height: 17px;
  font-size: 14px;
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
.output-port:hover span,
.port-available span,
.workflow-node-target .input-port span {
  border-color: var(--color-emerald-300);
  color: var(--color-emerald-300);
}
.output-port:disabled {
  cursor: default;
  opacity: 0.55;
}
</style>
