<script setup lang="ts">
import { useWorkflowLabels, type StepPosition, type WorkflowStep, type StepRun } from '~/utils/workflow'

const { branchLabel, runStatusLabel, stepLabel } = useWorkflowLabels()
const props = defineProps<{
  steps: WorkflowStep[]; selected: string; results: Record<string, StepRun>
  label: (step: WorkflowStep) => string; pins: Record<string, unknown>; allowAdd?: boolean; triggerReady: boolean; disabled?: boolean
  invalidBindings: ReadonlyMap<string, string[]>
}>()
const emit = defineEmits<{
  select: [id: string]; append: [id: string]; insert: [id: string]; skip: [id: string]; move: [id: string, position: StepPosition]
}>()
const viewport = ref<HTMLDivElement | null>(null)
const width = 176
const height = 60
const xGap = 118
const yGap = 50
const margin = 42
const positionLimit = 20_000
const preview = ref<{ id: string; position: StepPosition }>()
let drag: {
  id: string; pointer: number; x: number; y: number; scrollLeft: number; scrollTop: number
  position: StepPosition; card: HTMLButtonElement
} | undefined
let pointerX = 0
let pointerY = 0
let scrollFrame = 0
let suppressClick = false

const symbols: Record<WorkflowStep['kind'], string> = {
  trigger: '↯', action: '↗', fields: '≡', if: '⑂', show: '▤', switch: '⑃', transform: '{ }', foreach: '↻', gap: '+',
}
const statusMarks: Record<StepRun['status'], string> = { succeeded: '✓', failed: '!', pinned: '◆', skipped: '–' }

const automaticPositions = computed(() => {
  const positions = new Map<string, StepPosition>()
  const children = new Map<string | null, WorkflowStep[]>()
  for (const step of props.steps) children.set(step.after, [...(children.get(step.after) || []), step])
  let row = 0
  function place(step: WorkflowStep, depth: number): number {
    const descendants = children.get(step.id) || []
    const rows = descendants.map(child => place(child, depth + 1))
    const y = rows.length ? (rows[0]! + rows[rows.length - 1]!) / 2 : margin + row++ * (height + yGap)
    positions.set(step.id, { x: margin + depth * (width + xGap), y })
    return y
  }
  const first = props.steps.find(step => step.kind === 'trigger')
  if (first) place(first, 0)
  return positions
})

const placedPositions = computed(() => {
  const positions = new Map(automaticPositions.value)
  const custom = props.steps.flatMap(step => step.position ? [step.position] : [])
  const occupied = [...automaticPositions.value.values(), ...custom]
  for (const step of props.steps) {
    const position = positions.get(step.id)
    if (step.position) {
      positions.set(step.id, step.position)
    } else if (position && custom.some(other =>
      Math.abs(position.x - other.x) < width + margin && Math.abs(position.y - other.y) < height + yGap)) {
      const { x } = position
      let { y } = position
      do {
        y += height + yGap
      } while (occupied.some(other => Math.abs(x - other.x) < width + margin && Math.abs(y - other.y) < height + yGap))
      positions.set(step.id, { x, y })
      occupied.push({ x, y })
    }
  }
  return positions
})

const layout = computed(() => {
  const positions = new Map(placedPositions.value)
  if (preview.value) positions.set(preview.value.id, preview.value.position)
  const bounds = [...positions.values()]
  if (preview.value && drag) bounds.push(drag.position)
  const nodes = props.steps.flatMap(step => {
    const position = positions.get(step.id)
    const parent = step.after ? positions.get(step.after) : undefined
    return position ? [{
      step, ...position, parent, edge: parent && connector(parent, position),
      canInsert: step.kind !== 'gap' && props.steps.find(item => item.id === step.after)?.kind !== 'gap',
      branch: branchLabel(props.steps.find(item => item.id === step.after), step.route),
    }] : []
  })
  return {
    nodes,
    width: Math.max(margin, ...bounds.map(position => position.x)) + width + margin * 2,
    height: Math.max(margin, ...bounds.map(position => position.y)) + height + margin * 2,
  }
})

async function reveal(id: string) {
  await nextTick()
  const area = viewport.value
  const node = layout.value.nodes.find(item => item.step.id === id)
  if (!area || !node) return
  if (node.x < area.scrollLeft) area.scrollLeft = Math.max(0, node.x - margin)
  else if (node.x + width > area.scrollLeft + area.clientWidth) {
    area.scrollLeft = node.x + width - area.clientWidth + margin
  }
  if (node.y < area.scrollTop) area.scrollTop = Math.max(0, node.y - margin)
  else if (node.y + height + margin > area.scrollTop + area.clientHeight) {
    area.scrollTop = node.y + height + margin - area.clientHeight
  }
}
watch(() => props.selected, reveal)

const outgoing = computed(() => new Set(props.steps.map(step => step.after)))

function status(id: string) {
  return props.pins[id] ? 'pinned' : props.results[id]?.status
}

function connector(source: StepPosition, target: StepPosition) {
  const start = source.x + width
  const from = source.y + height / 2
  const to = target.y + height / 2
  if (target.x - start >= 48) {
    const middle = (start + target.x) / 2
    return { path: `M ${start} ${from} H ${middle} V ${to} H ${target.x}`,
      x: target.x - 29, y: to, labelX: start + 8, labelY: from }
  }
  const bottom = Math.max(source.y, target.y) + height + 26
  const x = (start + target.x) / 2
  return { path: `M ${start} ${from} H ${start + 24} V ${bottom} H ${target.x - 24} V ${to} H ${target.x}`,
    x, y: bottom, labelX: x + 17, labelY: bottom }
}

function boundedPosition(x: number, y: number) {
  return {
    x: Math.min(positionLimit, Math.max(28, Math.round(x))),
    y: Math.min(positionLimit, Math.max(28, Math.round(y))),
  }
}

function startDrag(event: PointerEvent, id: string, position: StepPosition) {
  if (drag || props.disabled || !event.isPrimary || event.button !== 0 || !viewport.value) return
  suppressClick = false
  const card = event.currentTarget as HTMLButtonElement
  card.setPointerCapture(event.pointerId)
  drag = { id, position: { x: position.x, y: position.y }, card, pointer: event.pointerId,
    x: event.clientX, y: event.clientY, scrollLeft: viewport.value.scrollLeft, scrollTop: viewport.value.scrollTop }
}

function trackDrag(event: PointerEvent) {
  if (drag?.pointer !== event.pointerId) return
  pointerX = event.clientX
  pointerY = event.clientY
  if (!preview.value && Math.hypot(pointerX - drag.x, pointerY - drag.y) < 5) return
  updatePreview()
  if (!scrollFrame) scrollFrame = requestAnimationFrame(scrollWhileDragging)
}

function updatePreview() {
  const area = viewport.value
  if (!drag || !area) return
  const position = boundedPosition(drag.position.x + pointerX - drag.x + area.scrollLeft - drag.scrollLeft,
    drag.position.y + pointerY - drag.y + area.scrollTop - drag.scrollTop)
  if (position.x !== preview.value?.position.x || position.y !== preview.value?.position.y) {
    preview.value = { id: drag.id, position }
  }
}

function scrollWhileDragging() {
  scrollFrame = 0
  const area = viewport.value
  if (!preview.value || !area) return
  const rect = area.getBoundingClientRect()
  const edgeSpeed = (point: number, start: number, end: number) =>
    Math.max(-14, Math.min(0, (point - start - 28) / 2)) + Math.min(14, Math.max(0, (point - end + 28) / 2))
  const dx = edgeSpeed(pointerX, rect.left, rect.left + area.clientWidth)
  const dy = edgeSpeed(pointerY, rect.top, rect.top + area.clientHeight)
  if (!dx && !dy) return
  area.scrollBy(dx, dy)
  scrollFrame = requestAnimationFrame(scrollWhileDragging)
}

function finishDrag(event?: PointerEvent) {
  if (!drag || (event && drag.pointer !== event.pointerId)) return
  const { card, pointer, id } = drag
  const position = preview.value?.position
  drag = undefined
  preview.value = undefined
  suppressClick = !!position
  cancelAnimationFrame(scrollFrame)
  scrollFrame = 0
  if (card.hasPointerCapture(pointer)) card.releasePointerCapture(pointer)
  if (position && event?.type === 'pointerup' && !props.disabled) emit('move', id, position)
}

function moveWithKeys(event: KeyboardEvent, id: string, position: StepPosition) {
  if (!event.shiftKey || props.disabled || drag) return
  const offsets: Record<string, [number, number]> = {
    ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, -10], ArrowDown: [0, 10],
  }
  const delta = offsets[event.key]
  if (!delta) return
  event.preventDefault()
  emit('move', id, boundedPosition(position.x + delta[0], position.y + delta[1]))
  reveal(id)
}

watch(() => props.disabled, disabled => { if (disabled) finishDrag() })
onBeforeUnmount(() => finishDrag())
</script>

<template>
  <div ref="viewport" class="workflow-viewport" role="region" :aria-label="$t('workflowCanvas')"
    @scroll="preview && updatePreview()">
    <div class="workflow-grid relative min-h-full min-w-full" :style="{ width: `${layout.width}px`, height: `${layout.height}px` }">
      <svg class="pointer-events-none absolute inset-0 h-full w-full" aria-hidden="true">
        <path v-for="node in layout.nodes.filter(item => item.edge)" :key="node.step.id"
          class="workflow-edge" :class="{ 'workflow-edge-complete': status(node.step.id) === 'succeeded' || status(node.step.id) === 'pinned' }"
          :d="node.edge!.path" fill="none" stroke="currentColor" />
      </svg>
      <template v-for="node in layout.nodes" :key="`edge-${node.step.id}`">
        <span v-if="node.edge && node.branch" class="workflow-edge-label absolute max-w-32 truncate text-[11px]"
          :style="{ left: `${node.edge.labelX}px`, top: `${node.edge.labelY}px` }" :title="node.branch">{{ node.branch }}</span>
        <div v-if="node.edge && allowAdd && node.canInsert" class="edge-target absolute"
          :style="{ left: `${node.edge.x}px`, top: `${node.edge.y}px` }">
          <button type="button" class="step-plus" :aria-label="$t('insertAStepBeforeValue', [label(node.step)])"
            :title="$t('insertStep')" @click="emit('insert', node.step.id)">+</button>
        </div>
      </template>
      <div v-for="node in layout.nodes" :key="node.step.id" class="workflow-node absolute"
        :class="{ 'workflow-node-dragging': preview?.id === node.step.id }"
        :style="{ left: `${node.x}px`, top: `${node.y}px`, width: `${width}px` }">
        <button type="button" class="step-card" :data-kind="node.step.kind" :data-status="status(node.step.id)"
          :class="{ 'step-empty': node.step.kind === 'gap' || (node.step.kind === 'trigger' && !triggerReady) }"
          :aria-pressed="node.step.id === selected" :disabled="disabled" :title="$t('moveWorkflowStepHint')"
          :aria-description="$t('moveWorkflowStepHint')" aria-keyshortcuts="Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight"
          @pointerdown="startDrag($event, node.step.id, node)" @pointermove="trackDrag"
          @pointerup="finishDrag" @pointercancel="finishDrag" @lostpointercapture="finishDrag"
          @keydown="moveWithKeys($event, node.step.id, node)"
          @click="($event.detail === 0 || !suppressClick) && emit('select', node.step.id)">
          <span class="step-icon" aria-hidden="true">{{ node.step.kind === 'trigger' && !triggerReady ? '+' : symbols[node.step.kind] }}</span>
          <span v-if="node.step.kind === 'trigger' && !triggerReady">{{ $t('addTrigger') }}</span>
          <span v-else class="min-w-0">
            <span v-if="node.step.kind === 'trigger' || node.step.name" class="block truncate text-[10px] font-medium text-slate-400">
              {{ node.step.kind === 'trigger' ? $t('trigger') : stepLabel(node.step.kind) }}
            </span>
            <span class="line-clamp-2 break-words leading-tight" :title="label(node.step)">{{ node.step.kind === 'gap' ? $t('replaceWorkflowStep') : label(node.step) }}</span>
          </span>
          <span v-if="invalidBindings.has(node.step.id)" class="step-status text-amber-300!" :title="$t('reviewInvalidWorkflowBindings')">
            <span aria-hidden="true">!</span>
            <span class="sr-only">{{ $t('reviewInvalidWorkflowBindings') }}</span>
          </span>
          <span v-else-if="status(node.step.id)" class="step-status" :title="runStatusLabel(status(node.step.id)!)">
            <span aria-hidden="true">{{ statusMarks[status(node.step.id)!] }}</span>
            <span class="sr-only">{{ runStatusLabel(status(node.step.id)!) }}</span>
          </span>
        </button>
        <span v-if="allowAdd || outgoing.has(node.step.id)" class="step-port step-port-out" aria-hidden="true" />
        <span v-if="node.parent" class="step-port step-port-in" aria-hidden="true" />
        <button v-if="node.step.kind === 'gap'" type="button" class="device-action absolute right-0 top-full mt-1 text-[11px]"
          :disabled="disabled" @click="emit('skip', node.step.id)">{{ $t('removeWorkflowGap') }}</button>
        <div v-else-if="allowAdd" class="step-tail" :class="{ 'step-tail-open': !outgoing.has(node.step.id) }">
          <button type="button" class="step-plus" :aria-label="$t('addStepAfterValue', [label(node.step)])"
            :title="$t('addStep')" @click="emit('append', node.step.id)">+</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.workflow-viewport {
  height: clamp(17rem, 42dvh, 37rem);
  overflow: auto;
  background: var(--color-code);
}
.workflow-grid { background-image: radial-gradient(circle, color-mix(in srgb, var(--color-slate-500) 32%, transparent) 1px, transparent 1px); background-size: 20px 20px; }
.workflow-edge { color: var(--color-slate-600); }
.workflow-edge-complete { color: var(--color-emerald-300); }
.workflow-edge-label { color: var(--color-slate-300); background: var(--color-code); padding-inline: .25rem; translate: 0 -115%; }
.workflow-node:focus-within { z-index: 1; }
.workflow-node.workflow-node-dragging { z-index: 2; }
.step-card {
  position: relative; display: flex; align-items: center; gap: .6rem; width: 100%; height: 60px;
  padding: .55rem .65rem; border: 1px solid var(--color-slate-600); border-radius: .7rem;
  background: var(--color-raised); box-shadow: 0 3px 8px rgb(0 0 0 / .18);
  color: var(--color-slate-100); font-size: .8rem; font-weight: 650; text-align: left;
}
.step-card:not(:disabled) { cursor: grab; touch-action: none; user-select: none; }
.workflow-node-dragging .step-card:not(:disabled) { cursor: grabbing; }
.step-card[data-kind="trigger"] { border-radius: 1rem .7rem .7rem 1rem; }
.step-card:hover:not(:disabled), .step-card[aria-pressed="true"] { border-color: var(--color-emerald-300); }
.step-card[aria-pressed="true"] { box-shadow: 0 0 0 2px color-mix(in srgb, var(--color-emerald-300) 24%, transparent); }
.step-card.step-empty { border-style: dashed; background: var(--color-code); }
.step-icon {
  display: grid; place-items: center; flex: none; width: 2rem; height: 2rem; border-radius: .45rem;
  background: color-mix(in srgb, var(--step-accent, var(--color-emerald-300)) 15%, transparent);
  color: var(--step-accent, var(--color-emerald-300)); font-size: 1.15rem; line-height: 1;
}
.step-card[data-kind="if"], .step-card[data-kind="switch"], .step-card[data-kind="foreach"] { --step-accent: var(--color-amber-300); }
.step-card[data-kind="transform"], .step-card[data-kind="fields"] { --step-accent: var(--color-sky-300); }
.step-card[data-kind="show"] { --step-accent: var(--color-violet-300); }
.step-status { margin-left: auto; flex: none; color: var(--color-emerald-300); }
.step-card[data-status="failed"] .step-status { color: var(--color-rose-300); }
.step-card[data-status="skipped"] .step-status { color: var(--color-slate-400); }
.step-port { position: absolute; top: 50%; width: .45rem; height: .45rem; border: 1px solid var(--color-slate-500); border-radius: 50%; background: var(--color-code); translate: -50% -50%; pointer-events: none; }
.step-port-in { left: 0; }
.step-port-out { left: 100%; }
.step-tail { position: absolute; left: 100%; top: 50%; display: flex; align-items: center; translate: 0 -50%; }
.step-tail::before { content: ''; width: 1.2rem; border-top: 1px solid var(--color-slate-600); }
.edge-target { translate: -50% -50%; }
.step-plus {
  display: grid; place-items: center; width: 1.65rem; height: 1.65rem;
  border: 1px solid var(--color-slate-600); border-radius: .4rem; background: var(--color-raised);
  color: var(--color-slate-200); font-size: 1.15rem; line-height: 1;
}
.step-plus:hover, .step-plus:focus-visible { border-color: var(--color-emerald-300); color: var(--color-emerald-200); }
@media (hover: hover) {
  .step-tail:not(.step-tail-open), .edge-target { opacity: 0; }
  .workflow-node:hover .step-tail, .workflow-node:focus-within .step-tail, .edge-target:hover, .edge-target:focus-within { opacity: 1; }
}
</style>
