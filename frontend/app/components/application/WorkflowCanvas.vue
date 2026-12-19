<script setup lang="ts">
import { useWorkflowLabels, type Route, type StepPosition, type StepRun, type WorkflowStep } from '~/utils/workflow'

const { branchLabel, branchOptions, runStatusLabel, stepLabel } = useWorkflowLabels()
const props = defineProps<{
  steps: WorkflowStep[]; selected: string; results: Record<string, StepRun>
  label: (step: WorkflowStep) => string; icon: (step: WorkflowStep) => string; pins: Record<string, unknown>; allowAdd?: boolean; triggerReady: boolean; disabled?: boolean
  invalidBindings: ReadonlyMap<string, string[]>
  stepProgress: ReadonlyMap<string, 'running' | 'finished'>
}>()
const emit = defineEmits<{
  select: [id: string]; edit: [id: string]; remove: [id: string]; skip: [id: string]
  append: [id: string]; insert: [id: string]; move: [id: string, position: StepPosition]
  'append-branch': [id: string, route: Route]
}>()
const viewport = ref<HTMLDivElement | null>(null)
const width = 176
const height = 60
const xGap = 118
const yGap = 50
const margin = 42
const positionLimit = 20_000
const minZoom = .4
const maxZoom = 2
const panPadding = 96
const zoom = ref(1)
const expanded = ref(false)
const expandButton = ref<Pick<HTMLButtonElement, 'focus'> | null>(null)
const panning = ref(false)
let pan: { pointer: number; x: number; y: number; scrollLeft: number; scrollTop: number } | undefined
const preview = ref<{ id: string; position: StepPosition }>()
let drag: {
  id: string; pointer: number; x: number; y: number; scrollLeft: number; scrollTop: number
  position: StepPosition; card: HTMLButtonElement
} | undefined
let pointerX = 0
let pointerY = 0
let scrollFrame = 0
let suppressClick = false

const statusMarks: Record<StepRun['status'], string> = { succeeded: '✓', failed: '!', pinned: '◆', skipped: '–' }

const automaticLayout = computed(() => {
  const positions = new Map<string, StepPosition>()
  const emptyBranches: (StepPosition & { parentId: string; route: Route; label: string })[] = []
  const children = new Map<string | null, WorkflowStep[]>()
  for (const step of props.steps) children.set(step.after, [...(children.get(step.after) || []), step])
  let row = 0
  const nextRow = () => margin + row++ * (height + yGap)
  const column = (depth: number) => margin + depth * (width + xGap)
  function place(step: WorkflowStep, depth: number): number {
    const descendants = children.get(step.id) || []
    const branches = step.kind === 'if' || step.kind === 'switch' ? branchOptions(step) : []
    const rows = branches.flatMap(({ value: route, label }) => {
      const branchSteps = descendants.filter(child => child.route === route)
      if (branchSteps.length) return branchSteps.map(child => place(child, depth + 1))
      const y = nextRow()
      emptyBranches.push({ parentId: step.id, route, label, x: column(depth + 1), y })
      return [y]
    })
    for (const child of descendants) {
      if (!branches.some(branch => branch.value === child.route)) rows.push(place(child, depth + 1))
    }
    const y = rows.length ? (rows[0]! + rows[rows.length - 1]!) / 2 : nextRow()
    positions.set(step.id, { x: column(depth), y })
    return y
  }
  const first = props.steps.find(step => step.kind === 'trigger')
  if (first) place(first, 0)
  return { positions, emptyBranches }
})

const placedPositions = computed(() => {
  const positions = new Map(automaticLayout.value.positions)
  const custom = props.steps.flatMap(step => step.position ? [step.position] : [])
  const occupied = [...positions.values(), ...custom]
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
  const emptyBranches = automaticLayout.value.emptyBranches.map(branch => {
    const parent = positions.get(branch.parentId)!
    const automaticParent = automaticLayout.value.positions.get(branch.parentId)!
    const x = branch.x + parent.x - automaticParent.x
    let y = Math.max(margin, branch.y + parent.y - automaticParent.y)
    while (bounds.some(other => Math.abs(x - other.x) < width + margin && Math.abs(y - other.y) < height + 12)) {
      y += height + yGap
    }
    const position = { x, y }
    bounds.push(position)
    return { ...branch, ...position, edge: connector(parent, position) }
  })
  const nodes = props.steps.flatMap(step => {
    const position = positions.get(step.id)
    const parent = step.after ? positions.get(step.after) : undefined
    return position ? [{
      step, ...position, parent, edge: parent && connector(parent, position),
      canInsert: step.kind !== 'gap' && props.steps.find(item => item.id === step.after)?.kind !== 'gap',
      branch: branchLabel(props.steps.find(item => item.id === step.after), step.route),
    }] : []
  })
  const mergeEdges = nodes.flatMap(node => (node.step.merge_from ?? []).flatMap(id => {
    const source = positions.get(id)
    return source ? [{ id: JSON.stringify([id, node.step.id]), path: connector(source, node).path,
      complete: props.stepProgress.has(node.step.id) && ['succeeded', 'pinned'].includes(status(id) ?? '') && ['succeeded', 'pinned'].includes(status(node.step.id) ?? '') }] : []
  }))
  return {
    nodes,
    emptyBranches,
    // Shared branch segments must keep the completed path on top of skipped paths.
    edges: [
      ...nodes.flatMap(node => node.edge ? [{ id: node.step.id, path: node.edge.path, empty: false,
        complete: props.stepProgress.has(node.step.id) && ['succeeded', 'pinned'].includes(status(node.step.id) ?? '') }] : []),
      ...emptyBranches.map(branch => ({ id: `branch-${branch.parentId}-${branch.route}`, path: branch.edge.path,
        empty: true, complete: false })),
      ...mergeEdges.map(edge => ({ ...edge, empty: false })),
    ].sort((a, b) => Number(a.complete) - Number(b.complete)),
    width: Math.max(margin, ...bounds.map(position => position.x)) + width + margin * 2,
    height: Math.max(margin, ...bounds.map(position => position.y)) + height + margin * 2,
  }
})

async function setZoom(value: number, x?: number, y?: number) {
  const area = viewport.value
  const next = Math.min(maxZoom, Math.max(minZoom, Math.round(value * 1000) / 1000))
  if (!area || drag || pan || next === zoom.value) return
  const anchorX = x ?? area.clientWidth / 2
  const anchorY = y ?? area.clientHeight / 2
  const scale = next / zoom.value
  const left = panPadding + (area.scrollLeft + anchorX - panPadding) * scale - anchorX
  const top = panPadding + (area.scrollTop + anchorY - panPadding) * scale - anchorY
  zoom.value = next
  await nextTick()
  area.scrollTo(left, top)
}

function wheelZoom(event: WheelEvent) {
  if (!event.ctrlKey && !event.metaKey) return
  const area = viewport.value
  if (!area) return
  event.preventDefault()
  const rect = area.getBoundingClientRect()
  const delta = event.deltaY * (event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? area.clientHeight : 1)
  setZoom(zoom.value * Math.exp(-delta * .003), event.clientX - rect.left, event.clientY - rect.top)
}

function keyboardZoom(event: KeyboardEvent) {
  if (event.ctrlKey || event.metaKey || event.altKey) return
  if (!['+', '=', '-', '0'].includes(event.key)) return
  event.preventDefault()
  setZoom(event.key === '0' ? 1 : zoom.value + (event.key === '-' ? -.1 : .1))
}

function startPan(event: PointerEvent) {
  const area = viewport.value
  if (!area || drag || pan || !event.isPrimary || (event.button !== 0 && event.button !== 1)) return
  if (event.button === 0 && (event.target as Element).closest('button')) return
  event.preventDefault()
  area.focus({ preventScroll: true })
  pan = { pointer: event.pointerId, x: event.clientX, y: event.clientY, scrollLeft: area.scrollLeft, scrollTop: area.scrollTop }
  panning.value = true
  area.setPointerCapture(event.pointerId)
}

function trackPan(event: PointerEvent) {
  if (pan?.pointer !== event.pointerId) return
  viewport.value?.scrollTo(pan.scrollLeft - (event.clientX - pan.x), pan.scrollTop - (event.clientY - pan.y))
}

function finishPan(event?: PointerEvent) {
  if (!pan || (event && pan.pointer !== event.pointerId)) return
  const { pointer } = pan
  const area = viewport.value
  pan = undefined
  panning.value = false
  if (area?.hasPointerCapture(pointer)) area.releasePointerCapture(pointer)
}

async function reveal(id: string) {
  await nextTick()
  const area = viewport.value
  const node = layout.value.nodes.find(item => item.step.id === id)
  if (!area || !node) return
  const scale = zoom.value
  const x = panPadding + node.x * scale
  const y = panPadding + node.y * scale
  const right = x + width * scale
  const bottom = y + height * scale
  if (x < area.scrollLeft) area.scrollLeft = x - margin
  else if (right > area.scrollLeft + area.clientWidth) {
    area.scrollLeft = right - area.clientWidth + margin
  }
  const actionTop = y - 36 * scale
  if (actionTop < area.scrollTop) area.scrollTop = actionTop - 8
  else if (bottom > area.scrollTop + area.clientHeight) {
    area.scrollTop = bottom - area.clientHeight + margin
  }
}
watch(() => props.selected, reveal)
onMounted(() => {
  viewport.value?.scrollTo(panPadding, panPadding)
  if (props.selected) reveal(props.selected)
})

const outgoing = computed(() => new Set(props.steps.flatMap(step => [step.after, ...(step.merge_from ?? [])])))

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
      x: target.x - 29, y: to, labelX: target.x - 8, labelY: to }
  }
  const bottom = Math.max(source.y, target.y) + height + 26
  const x = (start + target.x) / 2
  return { path: `M ${start} ${from} H ${start + 24} V ${bottom} H ${target.x - 24} V ${to} H ${target.x}`,
    x, y: bottom, labelX: target.x - 8, labelY: to }
}

function boundedPosition(x: number, y: number) {
  return {
    x: Math.min(positionLimit, Math.max(28, Math.round(x))),
    y: Math.min(positionLimit, Math.max(28, Math.round(y))),
  }
}

function startDrag(event: PointerEvent, id: string, position: StepPosition) {
  if (drag || pan || props.disabled || !event.isPrimary || event.button !== 0 || !viewport.value) return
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
  const position = boundedPosition(drag.position.x + (pointerX - drag.x + area.scrollLeft - drag.scrollLeft) / zoom.value,
    drag.position.y + (pointerY - drag.y + area.scrollTop - drag.scrollTop) / zoom.value)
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
function collapseCanvas() {
  if (!expanded.value) return
  expanded.value = false
  expandButton.value?.focus()
}

onBeforeUnmount(() => {
  finishDrag()
  finishPan()
})
</script>

<template>
  <div :class="{ 'canvas-expanded': expanded }" @keydown.esc="collapseCanvas">
    <div class="canvas-controls" role="group" :aria-label="$t('workflowCanvas')">
      <AppButton variant="plain" ref="expandButton" type="button" class="canvas-button mr-auto" :aria-expanded="expanded"
        @click="expanded = !expanded">{{ $t(expanded ? 'restoreWorkflowDesigner' : 'expandWorkflowDesigner') }}</AppButton>
      <AppButton variant="plain" type="button" class="canvas-button" :aria-label="$t('zoomOut')" :title="$t('zoomOut')"
        :disabled="zoom <= minZoom" @click="setZoom(zoom - .1)"><span aria-hidden="true">−</span></AppButton>
      <AppButton variant="plain" type="button" class="canvas-button canvas-zoom-level" :aria-label="$t('resetWorkflowZoom', [Math.round(zoom * 100)])"
        :title="$t('resetZoom')" @click="setZoom(1)">{{ Math.round(zoom * 100) }}%</AppButton>
      <AppButton variant="plain" type="button" class="canvas-button" :aria-label="$t('zoomIn')" :title="$t('zoomIn')"
        :disabled="zoom >= maxZoom" @click="setZoom(zoom + .1)"><span aria-hidden="true">+</span></AppButton>
    </div>
    <div ref="viewport" class="workflow-viewport" :class="{ 'workflow-panning': panning }" tabindex="0"
      role="region" :aria-label="$t('workflowCanvas')" :aria-description="$t('workflowPanHint')"
      @scroll="preview && updatePreview()" @wheel="wheelZoom" @keydown.self="keyboardZoom"
      @pointerdown="startPan" @pointermove="trackPan"
      @pointerup="finishPan" @pointercancel="finishPan" @lostpointercapture="finishPan">
      <div class="workflow-surface" :style="{
        '--canvas-padding': `${panPadding}px`, '--canvas-width': `${layout.width}px`,
        '--canvas-height': `${layout.height}px`, '--canvas-zoom': zoom,
      }">
        <div class="workflow-grid">
          <svg class="pointer-events-none absolute inset-0 h-full w-full" aria-hidden="true">
            <path v-for="edge in layout.edges" :key="edge.id" class="workflow-edge"
              :class="{ 'workflow-edge-complete': edge.complete, 'workflow-edge-empty': edge.empty }"
              :d="edge.path" fill="none" stroke="currentColor" />
          </svg>
          <template v-for="node in layout.nodes" :key="`edge-${node.step.id}`">
            <span v-if="node.edge && node.branch" class="workflow-edge-label absolute max-w-32 truncate text-[11px]"
              :class="{ 'workflow-edge-label-below': node.step.route === 'false' }"
              :style="{ left: `${node.edge.labelX}px`, top: `${node.edge.labelY}px` }" :title="node.branch">{{ node.branch }}</span>
            <div v-if="node.edge && allowAdd && node.canInsert" class="edge-target absolute"
              :style="{ left: `${node.edge.x}px`, top: `${node.edge.y}px` }">
              <AppButton variant="plain" type="button" class="step-plus" :aria-label="$t('insertAStepBeforeValue', [label(node.step)])"
                :title="$t('insertStep')" @click="emit('insert', node.step.id)">+</AppButton>
            </div>
          </template>
          <div v-for="node in layout.nodes" :key="node.step.id" class="workflow-node absolute"
            :class="{ 'workflow-node-dragging': preview?.id === node.step.id, 'workflow-node-selected': node.step.id === selected }"
            :style="{ left: `${node.x}px`, top: `${node.y}px`, width: `${width}px` }">
            <AppButton variant="plain" type="button" class="step-card" :data-kind="node.step.kind" :data-status="status(node.step.id)"
              :data-progress="stepProgress.get(node.step.id)"
              :class="{ 'step-empty': node.step.kind === 'gap' || (node.step.kind === 'trigger' && !triggerReady) }"
              :aria-pressed="node.step.id === selected" :disabled="disabled" :title="$t('moveWorkflowStepHint')"
              :aria-description="$t('moveWorkflowStepHint')" aria-keyshortcuts="Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight"
              @pointerdown="startDrag($event, node.step.id, node)" @pointermove="trackDrag"
              @pointerup="finishDrag" @pointercancel="finishDrag" @lostpointercapture="finishDrag"
              @keydown="moveWithKeys($event, node.step.id, node)"
              @click="($event.detail === 0 || !suppressClick) && emit('select', node.step.id)">
              <span class="step-icon" aria-hidden="true">{{ node.step.kind === 'trigger' && !triggerReady ? '+' : icon(node.step) }}</span>
              <span v-if="node.step.kind === 'trigger' && !triggerReady">{{ $t('addTrigger') }}</span>
              <span v-else class="min-w-0">
                <span v-if="node.step.kind === 'trigger' || node.step.name" class="block truncate text-[10px] font-medium text-slate-400">
                  {{ node.step.kind === 'trigger' ? $t('trigger') : stepLabel(node.step.kind) }}
                </span>
                <span class="line-clamp-2 break-words leading-tight" :title="label(node.step)">{{ node.step.kind === 'gap' ? $t('emptyWorkflowStep') : label(node.step) }}</span>
              </span>
              <span v-if="stepProgress.get(node.step.id) === 'running'" class="step-status step-running-mark" :title="runStatusLabel('running')">
                <span class="sr-only">{{ runStatusLabel('running') }}</span>
              </span>
              <span v-else-if="invalidBindings.has(node.step.id)" class="step-status text-amber-300!" :title="$t('reviewInvalidWorkflowBindings')">
                <span aria-hidden="true">!</span>
                <span class="sr-only">{{ $t('reviewInvalidWorkflowBindings') }}</span>
              </span>
              <span v-else-if="status(node.step.id)" class="step-status" :title="runStatusLabel(status(node.step.id)!)">
                <span aria-hidden="true">{{ statusMarks[status(node.step.id)!] }}</span>
                <span class="sr-only">{{ runStatusLabel(status(node.step.id)!) }}</span>
              </span>
            </AppButton>
            <div v-if="node.step.id === selected" class="step-actions" role="group" :aria-label="$t('workflowStepActions', [label(node.step)])">
              <AppButton variant="plain" type="button" class="canvas-button" :disabled="disabled" @click="emit('edit', node.step.id)">
                {{ node.step.kind === 'trigger' && !triggerReady ? $t('addTrigger') : node.step.kind === 'gap' ? $t('replaceWorkflowStep') : $t('edit') }}
              </AppButton>
              <AppButton variant="plain" v-if="node.parent" type="button" class="canvas-button step-remove"
                :aria-label="$t(node.step.kind === 'gap' ? 'removeWorkflowGap' : 'removeStep')" :disabled="disabled"
                @click="node.step.kind === 'gap' ? emit('skip', node.step.id) : emit('remove', node.step.id)">{{ $t('remove') }}</AppButton>
            </div>
            <span v-if="allowAdd || outgoing.has(node.step.id)" class="step-port step-port-out" aria-hidden="true" />
            <span v-if="node.parent" class="step-port step-port-in" aria-hidden="true" />
            <div v-if="node.step.kind !== 'gap' && allowAdd" class="step-tail"
              :class="{ 'step-tail-open': node.step.id === selected || (!outgoing.has(node.step.id) && node.step.kind !== 'if' && node.step.kind !== 'switch') }">
              <AppButton variant="plain" type="button" class="step-plus" :aria-label="$t('addStepAfterValue', [label(node.step)])"
                :title="$t('addStep')" @click="emit('append', node.step.id)">+</AppButton>
            </div>
          </div>
          <div v-for="branch in layout.emptyBranches" :key="`branch-${branch.parentId}-${branch.route}`" class="workflow-node absolute"
            :style="{ left: `${branch.x}px`, top: `${branch.y}px`, width: `${width}px` }">
            <AppButton variant="plain" type="button" class="step-card step-empty branch-card"
              :disabled="!allowAdd" :aria-label="$t('addStepOnBranch', [branch.label])" :title="branch.label"
              @click="emit('append-branch', branch.parentId, branch.route)">
              <span class="step-icon" aria-hidden="true">+</span>
              <span class="line-clamp-2 break-words leading-tight">{{ branch.label }}</span>
            </AppButton>
            <span class="step-port step-port-in" aria-hidden="true" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.canvas-expanded {
  position: fixed;
  inset: .5rem;
  z-index: 40;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid var(--color-slate-700);
  border-radius: .9rem;
  background: var(--color-dialog);
  box-shadow: var(--shadow-2xl);
}
.canvas-expanded .workflow-viewport { flex: 1; min-height: 0; height: auto; }
.workflow-viewport {
  height: clamp(17rem, 42dvh, 37rem);
  overflow: auto;
  background: var(--color-code);
  cursor: grab;
  touch-action: none;
  overscroll-behavior: contain;
}
.workflow-viewport:focus-visible { outline: 1px solid var(--color-emerald-300); outline-offset: -2px; }
.workflow-panning, .workflow-panning .step-card:not(:disabled) { cursor: grabbing; }
.workflow-surface {
  position: relative;
  width: max(calc(100% + 2 * var(--canvas-padding)), calc(var(--canvas-width) * var(--canvas-zoom) + 2 * var(--canvas-padding)));
  height: max(calc(100% + 2 * var(--canvas-padding)), calc(var(--canvas-height) * var(--canvas-zoom) + 2 * var(--canvas-padding)));
  overflow: clip;
  background-image: radial-gradient(circle, color-mix(in srgb, var(--color-slate-500) 32%, transparent) 1px, transparent 1px);
  background-size: calc(20px * var(--canvas-zoom)) calc(20px * var(--canvas-zoom));
}
.workflow-grid {
  position: absolute;
  top: var(--canvas-padding);
  left: var(--canvas-padding);
  width: var(--canvas-width);
  height: var(--canvas-height);
  transform: scale(var(--canvas-zoom));
  transform-origin: top left;
}
.canvas-controls {
  display: flex;
  justify-content: flex-end;
  gap: .25rem;
  padding: .3rem .6rem;
  border-bottom: 1px solid var(--color-slate-700);
}
.canvas-button {
  display: inline-grid;
  min-width: 1.8rem;
  min-height: 1.8rem;
  place-items: center;
  border: 1px solid var(--color-slate-600);
  border-radius: .4rem;
  background: var(--color-raised);
  padding-inline: .5rem;
  color: var(--color-slate-200);
  font-size: .75rem;
}
.canvas-button:hover:not(:disabled), .canvas-button:focus-visible { border-color: var(--color-emerald-300); }
.canvas-button:disabled { opacity: .5; cursor: not-allowed; }
.canvas-zoom-level { min-width: 3.75rem; font-variant-numeric: tabular-nums; }
.step-actions {
  position: absolute;
  bottom: calc(100% + .25rem);
  left: 0;
  display: flex;
  gap: .25rem;
  white-space: nowrap;
}
.step-remove { color: var(--color-rose-300); }
.workflow-edge { color: var(--color-slate-600); }
.workflow-edge-complete { color: var(--color-emerald-300); }
.workflow-edge-empty { stroke-dasharray: 4 3; }
.workflow-edge-label { color: var(--color-slate-300); background: var(--color-code); padding-inline: .25rem; translate: -100% -115%; }
.workflow-edge-label-below { translate: -100% 15%; }
.workflow-node:focus-within, .workflow-node-selected { z-index: 1; }
.workflow-node.workflow-node-dragging { z-index: 2; }
.step-card {
  position: relative; display: flex; align-items: center; gap: .6rem; width: 100%; height: 60px;
  padding: .55rem .65rem; border: 1px solid var(--color-slate-600); border-radius: .7rem;
  background: var(--color-raised); box-shadow: 0 3px 8px rgb(0 0 0 / .18);
  color: var(--color-slate-100); font-size: .8rem; font-weight: 650; text-align: left;
}
.step-card:not(:disabled) { cursor: grab; touch-action: none; user-select: none; }
.step-card.branch-card:not(:disabled) { cursor: pointer; touch-action: manipulation; }
.workflow-node-dragging .step-card:not(:disabled) { cursor: grabbing; }
.step-card[data-kind="trigger"] { border-radius: 1rem .7rem .7rem 1rem; }
.step-card:hover:not(:disabled), .step-card[aria-pressed="true"] { border-color: var(--color-emerald-300); }
.step-card[aria-pressed="true"] { box-shadow: 0 0 0 2px color-mix(in srgb, var(--color-emerald-300) 24%, transparent); }
.step-card[data-progress] {
  border-color: var(--color-emerald-300);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--color-emerald-300) 50%, transparent);
}
.step-running-mark { width: .5rem; height: .5rem; border-radius: 50%; background: currentColor; }
@media (prefers-reduced-motion: no-preference) {
  .step-card[data-progress="running"] { animation: step-running 1s ease-in-out infinite alternate; }
}
@keyframes step-running {
  to { box-shadow: 0 0 0 5px color-mix(in srgb, var(--color-emerald-300) 24%, transparent); }
}
.step-card.step-empty { border-style: dashed; background: var(--color-code); }
.step-icon {
  display: grid; place-items: center; flex: none; width: 2rem; height: 2rem; border-radius: .45rem;
  background: color-mix(in srgb, var(--step-accent, var(--color-emerald-300)) 15%, transparent);
  color: var(--step-accent, var(--color-emerald-300)); font-size: 1.15rem; line-height: 1;
}
.step-card[data-kind="if"], .step-card[data-kind="switch"], .step-card[data-kind="foreach"], .step-card[data-kind="wait"] { --step-accent: var(--color-amber-300); }
.step-card[data-kind="transform"], .step-card[data-kind="fields"], .step-card[data-kind="merge"] { --step-accent: var(--color-sky-300); }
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
