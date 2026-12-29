<script setup lang="ts">
import { canvasPosition } from '~/utils/workflowCanvas'
import type { StepPosition } from '~/utils/workflow'

type CanvasItem = StepPosition & { id: string; width: number; height: number }
type Connection = {
  onTrack: (position: StepPosition, hit: Element | null) => void
  onDrop: (position: StepPosition, hit: Element | null) => void
  onFinish: () => void
}
type CanvasAction =
  | { kind: 'pan'; origin: StepPosition }
  | { kind: 'move'; id: string; origin: StepPosition }
  | ({ kind: 'wire' } & Connection)
type Gesture = CanvasAction & {
  pointer: number
  element: HTMLElement
  start: StepPosition
  startWorld: StepPosition
  moved: boolean
}

const props = defineProps<{
  name: string
  summary: string
  canvasLabel: string
  hint?: string
  items: CanvasItem[]
  selected: string
  disabled?: boolean
  connectionPending?: boolean
}>()
const emit = defineEmits<{
  move: [id: string, position: StepPosition]
  clearConnection: []
}>()
const viewport = ref<HTMLElement>()
const arrowId = useId()
const expandButton = ref<{ focus: () => void }>()
const expanded = ref(false)
const zoom = ref(1)
const camera = ref({ x: 0, y: 0 })
const preview = defineModel<{ id: string; position: StepPosition }>('preview')
const gesture = shallowRef<Gesture>()
const nodeMap = computed(
  () => new Map(props.items.map((node) => [node.id, node])),
)

function startMove(event: PointerEvent, node: CanvasItem) {
  begin(event, { kind: 'move', id: node.id, origin: node })
}
function startConnection(event: PointerEvent, connection: Connection) {
  begin(event, { kind: 'wire', ...connection })
}
function canSelect(event: MouseEvent) {
  return !event.detail || !ignoreClick
}
function moveKeys(event: KeyboardEvent, node: CanvasItem) {
  if (!event.shiftKey || props.disabled) return
  const delta = keyOffset(event.key)
  if (!delta) return
  event.preventDefault()
  emit(
    'move',
    node.id,
    canvasPosition(node.x + delta.x * 10, node.y + delta.y * 10),
  )
  nextTick(() => reveal(node.id))
}

function frame() {
  const area = viewport.value
  if (!area || !props.items.length || !area.clientWidth || !area.clientHeight)
    return
  const left = Math.min(...props.items.map((node) => node.x)) - 44
  const right = Math.max(...props.items.map((node) => node.x + node.width)) + 44
  const top = Math.min(...props.items.map((node) => node.y)) - 50
  const bottom =
    Math.max(...props.items.map((node) => node.y + node.height)) + 50
  zoom.value = Math.max(
    0.01,
    Math.min(
      1,
      area.clientWidth / (right - left),
      area.clientHeight / (bottom - top),
    ),
  )
  camera.value = {
    x: (area.clientWidth - (left + right) * zoom.value) / 2,
    y: (area.clientHeight - (top + bottom) * zoom.value) / 2,
  }
}
function reveal(id: string) {
  const node = nodeMap.value.get(id)
  const area = viewport.value
  if (!node || !area || gesture.value) return
  const x = camera.value.x + node.x * zoom.value
  const y = camera.value.y + node.y * zoom.value
  if (x < 20 || x + node.width * zoom.value > area.clientWidth - 20)
    camera.value.x =
      (area.clientWidth - node.width * zoom.value) / 2 - node.x * zoom.value
  if (y < 40 || y + node.height * zoom.value > area.clientHeight - 20)
    camera.value.y =
      (area.clientHeight - node.height * zoom.value) / 2 - node.y * zoom.value
}
watch(
  () => props.selected,
  (id) => nextTick(() => reveal(id)),
)
let resizeObserver: ResizeObserver | undefined
onMounted(() => {
  frame()
  if (viewport.value && typeof ResizeObserver !== 'undefined') {
    resizeObserver = new ResizeObserver(() => reveal(props.selected))
    resizeObserver.observe(viewport.value)
  }
  if (zoom.value < 0.55) {
    zoom.value = 0.75
    const node = nodeMap.value.get(props.selected) ?? props.items[0]
    if (node && viewport.value) {
      camera.value = {
        x: 40 - node.x * zoom.value,
        y:
          viewport.value.clientHeight / 2 -
          (node.y + node.height / 2) * zoom.value,
      }
    }
  }
})

function point(event: PointerEvent | WheelEvent) {
  const rect = viewport.value!.getBoundingClientRect()
  return { x: event.clientX - rect.left, y: event.clientY - rect.top }
}
function world(local: StepPosition) {
  return {
    x: (local.x - camera.value.x) / zoom.value,
    y: (local.y - camera.value.y) / zoom.value,
  }
}
function setZoom(value: number, anchor?: StepPosition) {
  const area = viewport.value
  if (!area || gesture.value) return
  const local = anchor ?? { x: area.clientWidth / 2, y: area.clientHeight / 2 }
  const fixed = world(local)
  zoom.value = Math.min(2, Math.max(Math.min(zoom.value, 0.1), value))
  camera.value = {
    x: local.x - fixed.x * zoom.value,
    y: local.y - fixed.y * zoom.value,
  }
}
function wheel(event: WheelEvent) {
  if (gesture.value) return
  const multiplier =
    event.deltaMode === 1
      ? 16
      : event.deltaMode === 2
        ? viewport.value!.clientHeight
        : 1
  if (event.ctrlKey || event.metaKey)
    setZoom(
      zoom.value * Math.exp(-event.deltaY * multiplier * 0.003),
      point(event),
    )
  else {
    camera.value.x -=
      (event.shiftKey && !event.deltaX ? event.deltaY : event.deltaX) *
      multiplier
    camera.value.y -=
      (event.shiftKey && !event.deltaX ? 0 : event.deltaY) * multiplier
  }
}

function keyOffset(key: string) {
  return (
    {
      ArrowLeft: { x: -1, y: 0 },
      ArrowRight: { x: 1, y: 0 },
      ArrowUp: { x: 0, y: -1 },
      ArrowDown: { x: 0, y: 1 },
    } as Record<string, StepPosition>
  )[key]
}
function navigate(event: KeyboardEvent) {
  if (event.ctrlKey || event.metaKey || event.altKey) return
  const delta = keyOffset(event.key)
  if (delta) {
    camera.value.x -= delta.x * 60
    camera.value.y -= delta.y * 60
  } else if (['=', '+', '-'].includes(event.key))
    setZoom(zoom.value * (event.key === '-' ? 0.8 : 1.25))
  else if (event.key === '0') frame()
  else return
  event.preventDefault()
}

let ignoreClick = false
function begin(event: PointerEvent, action: CanvasAction) {
  if (
    !event.isPrimary ||
    gesture.value ||
    (event.button !== 0 && !(action.kind === 'pan' && event.button === 1))
  )
    return
  if (props.disabled && action.kind !== 'pan') return
  const element = event.currentTarget as HTMLElement
  ignoreClick = false
  element.setPointerCapture(event.pointerId)
  const start = point(event)
  gesture.value = {
    ...action,
    pointer: event.pointerId,
    element,
    moved: false,
    start,
    startWorld: world(start),
  }
}
function startPan(event: PointerEvent) {
  if (
    event.button === 0 &&
    (event.target as Element).closest('button, [data-canvas-interactive]')
  )
    return
  emit('clearConnection')
  viewport.value?.focus({ preventScroll: true })
  begin(event, { kind: 'pan', origin: { ...camera.value } })
}
let edgeFrame = 0
let lastPointer: PointerEvent | undefined
function panAtEdge() {
  edgeFrame = 0
  if (!lastPointer || !gesture.value || !viewport.value) return
  const p = point(lastPointer)
  const speed = (at: number, size: number) =>
    at < 32
      ? Math.min(12, (32 - at) / 3)
      : at > size - 32
        ? -Math.min(12, (at - size + 32) / 3)
        : 0
  const dx = speed(p.x, viewport.value.clientWidth)
  const dy = speed(p.y, viewport.value.clientHeight)
  if (!dx && !dy) return
  camera.value.x += dx
  camera.value.y += dy
  track(lastPointer)
}
function track(event: PointerEvent) {
  const g = gesture.value
  if (!g || g.pointer !== event.pointerId) return
  const local = point(event)
  const dx = local.x - g.start.x
  const dy = local.y - g.start.y
  if (!g.moved && Math.hypot(dx, dy) < 4) return
  g.moved = true
  if (g.kind === 'pan')
    camera.value = { x: g.origin.x + dx, y: g.origin.y + dy }
  else if (g.kind === 'move') {
    const current = world(local)
    preview.value = {
      id: g.id,
      position: canvasPosition(
        g.origin.x + current.x - g.startWorld.x,
        g.origin.y + current.y - g.startWorld.y,
      ),
    }
  } else {
    g.onTrack(
      world(local),
      document.elementFromPoint(event.clientX, event.clientY),
    )
  }
  if (g.kind !== 'pan') {
    lastPointer = event
    if (!edgeFrame) edgeFrame = requestAnimationFrame(panAtEdge)
  }
}
function finish(event?: PointerEvent) {
  const g = gesture.value
  if (!g || (event && g.pointer !== event.pointerId)) return
  if (event?.type === 'pointerup') track(event)
  if (g.moved && event?.type === 'pointerup' && !props.disabled) {
    if (g.kind === 'move' && preview.value)
      emit('move', g.id, preview.value.position)
    if (g.kind === 'wire') {
      const hit = document.elementFromPoint(event.clientX, event.clientY)
      if (viewport.value?.contains(hit)) g.onDrop(world(point(event)), hit)
    }
  }
  cancelAnimationFrame(edgeFrame)
  edgeFrame = 0
  lastPointer = undefined
  ignoreClick = g.moved
  gesture.value = undefined
  preview.value = undefined
  if (g.kind === 'wire') g.onFinish()
  if (g.element.hasPointerCapture(g.pointer))
    g.element.releasePointerCapture(g.pointer)
}
function toggleExpanded() {
  expanded.value = !expanded.value
  nextTick(frame)
}
function escape() {
  if (gesture.value || props.connectionPending) {
    finish()
    emit('clearConnection')
  } else if (expanded.value) {
    toggleExpanded()
    nextTick(() => expandButton.value?.focus())
  }
}
watch(
  () => props.disabled,
  (disabled) => {
    if (disabled) {
      finish()
      emit('clearConnection')
    }
  },
)
onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  finish()
})
</script>

<template>
  <div
    class="designer"
    :class="{ 'canvas-expanded': expanded }"
    @keydown.esc="escape"
  >
    <header v-if="expanded" class="designer-heading">
      <strong>{{ name }}</strong>
      <span>{{ summary }}</span>
    </header>
    <div class="designer-body">
      <div class="designer-canvas">
        <div
          ref="viewport"
          class="workflow-viewport designer-viewport"
          tabindex="0"
          role="region"
          :aria-label="canvasLabel"
          :aria-description="$t('workflowPanHint')"
          :style="{
            backgroundSize: zoom * 24 + 'px ' + zoom * 24 + 'px',
            backgroundPosition: camera.x + 'px ' + camera.y + 'px',
          }"
          :class="{ 'is-panning': gesture?.kind === 'pan' }"
          @wheel.prevent="wheel"
          @keydown.self="navigate"
          @pointerdown="startPan"
          @pointermove="track"
          @pointerup="finish"
          @pointercancel="finish"
          @lostpointercapture="finish"
          @focusin="
            ($event.target as HTMLElement).matches(':focus-visible') &&
            reveal(
              ($event.target as HTMLElement).closest<HTMLElement>(
                '[data-canvas-node]',
              )?.dataset.canvasNode || '',
            )
          "
        >
          <div
            class="designer-world"
            :style="{
              transform: `translate(${camera.x}px, ${camera.y}px) scale(${zoom})`,
            }"
          >
            <svg class="designer-wires" aria-hidden="true">
              <defs>
                <marker
                  :id="arrowId"
                  viewBox="0 0 8 8"
                  refX="8"
                  refY="4"
                  markerWidth="6"
                  markerHeight="6"
                  orient="auto"
                >
                  <path
                    d="M1 1 L7 4 L1 7"
                    fill="none"
                    stroke="context-stroke"
                    stroke-width="1.5"
                  />
                </marker>
              </defs>
              <slot name="wires" :marker-end="`url(#${arrowId})`" />
            </svg>
            <slot
              :start-move="startMove"
              :move-keys="moveKeys"
              :can-select="canSelect"
              :start-connection="startConnection"
            />
          </div>
        </div>
        <div class="designer-tools" role="group" :aria-label="canvasLabel">
          <span class="designer-hint" aria-live="polite">{{
            hint ?? $t('workflowPanHint')
          }}</span>
          <div class="view-tools">
            <AppButton
              v-if="connectionPending"
              variant="plain"
              @click="emit('clearConnection')"
              >{{ $t('cancel') }}</AppButton
            >
            <AppButton
              variant="plain"
              :aria-label="$t('zoomOut')"
              :title="$t('zoomOut')"
              :disabled="zoom <= 0.1"
              @click="setZoom(zoom / 1.25)"
              >−</AppButton
            >
            <AppButton
              variant="plain"
              class="zoom-level"
              :aria-label="$t('resetWorkflowZoom', [Math.round(zoom * 100)])"
              :title="$t('resetZoom')"
              @click="setZoom(1)"
              >{{ Math.round(zoom * 100) }}%</AppButton
            >
            <AppButton
              variant="plain"
              :aria-label="$t('zoomIn')"
              :title="$t('zoomIn')"
              :disabled="zoom >= 2"
              @click="setZoom(zoom * 1.25)"
              >+</AppButton
            >
            <AppButton
              variant="plain"
              class="tool-divider fit-button"
              @click="frame"
            >
              <svg viewBox="0 0 20 20" aria-hidden="true">
                <path d="M3 7V3h4m6 0h4v4m0 6v4h-4m-6 0H3v-4" />
              </svg>
              {{ $t('fitWorkflow') }}
            </AppButton>
            <AppButton
              ref="expandButton"
              variant="plain"
              class="tool-divider"
              :aria-expanded="expanded"
              :aria-label="
                $t(
                  expanded
                    ? 'restoreWorkflowDesigner'
                    : 'expandWorkflowDesigner',
                )
              "
              :title="
                $t(
                  expanded
                    ? 'restoreWorkflowDesigner'
                    : 'expandWorkflowDesigner',
                )
              "
              @click="((expanded = !expanded), nextTick(frame))"
            >
              <svg viewBox="0 0 20 20" aria-hidden="true">
                <path
                  :d="
                    expanded
                      ? 'M8 3v5H3m14 4h-5v5M8 8 3 3m9 9 5 5'
                      : 'M3 8V3h5m4 14h5v-5M3 3l5 5m4 4 5 5'
                  "
                />
              </svg>
            </AppButton>
          </div>
        </div>
      </div>
      <slot name="inspector" />
    </div>
  </div>
</template>

<style scoped>
.designer {
  display: flex;
  flex-direction: column;
}

.designer-body {
  --workflow-inspector-width: clamp(22rem, 30vw, 28rem);
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  flex: 1;
  min-height: 0;
}
.designer-canvas {
  min-width: 0;
  display: flex;
  flex-direction: column;
}
/* The wrapper also stays outside the grid so it cannot add a row in expanded view. */
.designer-body :deep(.app-modal-inline) {
  position: fixed;
  z-index: 45;
}
.designer-body :deep(.app-modal-inline[inert]) {
  display: none;
}

.designer-heading {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
  padding: 0.8rem 1rem;
  border-bottom: 1px solid var(--color-slate-700);
  font-size: 0.9rem;
}

.designer-heading strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.designer-heading span {
  flex: none;
  font-size: 0.75rem;
  color: var(--color-slate-400);
}

.designer-viewport {
  position: relative;
  height: clamp(22rem, 55dvh, 49rem);
  overflow: clip;
  isolation: isolate;
  background-color: var(--color-code);
  background-image: radial-gradient(
    circle,
    color-mix(in srgb, var(--color-slate-500) 42%, transparent) 1px,
    transparent 1.4px
  );
}

.designer-viewport.is-panning {
  cursor: grabbing;
}

.designer-world {
  position: absolute;
  inset: 0 auto auto 0;
  transform-origin: 0 0;
}

.designer-wires {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: visible;
  pointer-events: none;
}

.designer-tools {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
  padding: 0.5rem 0.85rem;
  border-top: 1px solid var(--color-slate-700);
  background: var(--color-dialog);
}

.designer-hint {
  color: var(--color-slate-400);
  font-size: 0.75rem;
}

.view-tools {
  display: flex;
  align-items: center;
  gap: 2px;
  margin-inline-start: auto;
}

.view-tools button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  border-radius: 0.35rem;
  padding: 0 0.4rem;
  min-width: 30px;
  height: 30px;
  color: var(--color-slate-200);
  cursor: pointer;
}

.view-tools button:hover {
  background: var(--color-raised);
}

.view-tools button:disabled {
  opacity: 0.4;
}

.view-tools .zoom-level,
.fit-button {
  font-size: 0.75rem;
  font-variant-numeric: tabular-nums;
}

.view-tools .tool-divider {
  border-left: 1px solid var(--color-slate-700);
  border-radius: 0;
  margin-left: 0.3rem;
  padding-left: 0.65rem;
}

.view-tools svg {
  width: 17px;
  height: 17px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.5;
  stroke-linecap: round;
}
</style>
