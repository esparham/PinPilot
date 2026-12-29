<script setup lang="ts">
import AutomationCanvas from './AutomationCanvas.vue'
import WorkflowCanvasNode from './WorkflowCanvasNode.vue'
import {
  canvasLayout,
  canvasPosition,
  canvasWire,
  cardWidth,
  headerHeight,
} from '~/utils/workflowCanvas'
import {
  useWorkflowLabels,
  type Route,
  type StepPosition,
  type StepRun,
  type WorkflowStep,
} from '~/utils/workflow'

const props = defineProps<{
  name: string
  steps: WorkflowStep[]
  selected: string
  results: Record<string, StepRun>
  label: (step: WorkflowStep) => string
  icon: (step: WorkflowStep) => string
  pins: Record<string, unknown>
  allowAdd?: boolean
  triggerReady: boolean
  disabled?: boolean
  invalidBindings: ReadonlyMap<string, string[]>
  stepProgress: ReadonlyMap<string, 'running' | 'finished'>
  canReconnect: (source: string, route: Route, target: string) => boolean
}>()
const emit = defineEmits<{
  select: [id: string]
  edit: [id: string]
  remove: [id: string]
  skip: [id: string]
  insert: [id: string]
  move: [id: string, position: StepPosition]
  reconnect: [source: string, route: Route, target: string]
  'append-branch': [id: string, route: Route, position?: StepPosition]
}>()
const { branchOptions } = useWorkflowLabels()
const placed = computed(() => canvasLayout(props.steps, branchOptions))
const items = computed(() =>
  placed.value.map((node) => ({ ...node, id: node.step.id, width: cardWidth })),
)
const armedInput = ref('')
const wireEnd = ref<StepPosition>()
const wireTarget = ref('')
const wireSource = ref<{ id: string; route: Route }>()
type Preview = { id: string; position: StepPosition }
type CanvasNode = (typeof items.value)[number]

const preview = ref<Preview>()
const nodes = computed(() =>
  items.value.map((node) =>
    preview.value?.id === node.id
      ? { ...node, ...preview.value.position }
      : node,
  ),
)
function status(id: string) {
  return props.pins[id] ? 'pinned' : props.results[id]?.status
}
function output(node: CanvasNode, route: Route) {
  const port = node.ports.find((port) => port.value === route) ?? node.ports[0]!
  return { x: node.x + cardWidth + 8, y: node.y + port.y }
}
function input(node: CanvasNode) {
  return { x: node.x - 8, y: node.y + headerHeight / 2 }
}
const nodeMap = computed(
  () => new Map(nodes.value.map((node) => [node.id, node])),
)
const edges = computed(() =>
  nodes.value
    .flatMap((node) => {
      const parents = [node.step.after, ...(node.step.merge_from ?? [])]
      return parents.flatMap((id, index) => {
        const source = id && nodeMap.value.get(id)
        if (!source) return []
        const route = index ? 'next' : node.step.route
        const wire = canvasWire(
          output(source, route),
          input(node),
          Math.max(source.y + source.height, node.y + node.height),
        )
        return [
          {
            ...wire,
            source: source.step.id,
            target: node.step,
            route,
            merge: index > 0,
            selected: props.selected === id || props.selected === node.step.id,
            insert:
              !index && node.step.kind !== 'gap' && source.step.kind !== 'gap',
            complete:
              props.stepProgress.has(node.step.id) &&
              ['succeeded', 'pinned'].includes(status(node.step.id) ?? '') &&
              (!index ||
                ['succeeded', 'pinned'].includes(status(source.step.id) ?? '')),
          },
        ]
      })
    })
    .sort(
      (a, b) =>
        Number(a.complete) - Number(b.complete) ||
        Number(a.selected) - Number(b.selected),
    ),
)

// Materialize the existing layout on the first manual edit, so moving or
// reconnecting a parent leaves every other card exactly where it was.
function keepLayout() {
  for (const node of placed.value)
    if (!node.step.position)
      emit('move', node.step.id, canvasPosition(node.x, node.y))
}
function commitMove(id: string, position: StepPosition) {
  keepLayout()
  emit('move', id, position)
}
function reconnect(source: string, route: Route, target: string) {
  if (!props.canReconnect(source, route, target)) return
  keepLayout()
  emit('reconnect', source, route, target)
  armedInput.value = ''
}
function connection(id: string, route: Route) {
  return {
    onTrack(position: StepPosition, hit: Element | null) {
      wireSource.value = { id, route }
      wireEnd.value = position
      const target = hit?.closest<HTMLElement>('[data-step-id]')?.dataset.stepId
      wireTarget.value =
        target && props.canReconnect(id, route, target) ? target : ''
    },
    onDrop(position: StepPosition, hit: Element | null) {
      if (wireTarget.value) reconnect(id, route, wireTarget.value)
      else if (props.allowAdd && !hit?.closest('button,[data-step-id]'))
        emit(
          'append-branch',
          id,
          route,
          canvasPosition(position.x, position.y - headerHeight / 2),
        )
    },
    onFinish() {
      wireSource.value = undefined
      wireEnd.value = undefined
      wireTarget.value = ''
    },
  }
}
const wire = computed(() => {
  const g = wireSource.value
  if (!g || !wireEnd.value) return
  const source = items.value.find((node) => node.id === g.id)
  if (!source) return
  const target = items.value.find((node) => node.id === wireTarget.value)
  const to = target ? input(target) : wireEnd.value
  return canvasWire(
    output(source, g.route),
    to,
    Math.max(
      source.y + source.height,
      target ? target.y + target.height : to.y,
    ),
  )
})
function outputClick(id: string, route: Route) {
  if (armedInput.value) reconnect(id, route, armedInput.value)
  else if (props.allowAdd) emit('append-branch', id, route)
}
</script>

<template>
  <AutomationCanvas
    v-model:preview="preview"
    :name="name"
    :summary="$t('stepCount', steps.length)"
    :canvas-label="$t('workflowCanvas')"
    :hint="$t(armedInput ? 'chooseWorkflowOutput' : 'workflowCanvasHint')"
    :items="items"
    :selected="selected"
    :disabled="disabled"
    :connection-pending="!!armedInput"
    @move="commitMove"
    @clear-connection="armedInput = ''"
  >
    <template #wires="{ markerEnd }">
      <path
        v-for="edge in edges"
        :key="JSON.stringify([edge.source, edge.target.id])"
        class="workflow-edge"
        :class="{
          'workflow-edge-complete': edge.complete,
          'edge-selected': edge.selected,
          'edge-merge': edge.merge,
        }"
        :data-route="edge.route"
        :d="edge.path"
        :marker-end="markerEnd"
      />
      <path v-if="wire" class="workflow-edge wire-preview" :d="wire.path" />
    </template>
    <template #default="{ startMove, moveKeys, canSelect, startConnection }">
      <template v-for="edge in edges" :key="edge.target.id + '-' + edge.source">
        <AppButton
          v-if="allowAdd && edge.insert"
          variant="plain"
          class="insert-step"
          :class="{ 'edge-active': edge.selected }"
          :style="{ left: edge.x + 'px', top: edge.y + 'px' }"
          :aria-label="$t('insertAStepBeforeValue', [label(edge.target)])"
          :title="$t('insertStep')"
          @click="emit('insert', edge.target.id)"
          >+</AppButton
        >
      </template>
      <WorkflowCanvasNode
        v-for="node in nodes"
        :key="node.step.id"
        :data-step-id="node.id"
        :data-canvas-node="node.id"
        :kind="node.step.kind"
        :has-name="!!node.step.name"
        :name="label(node.step)"
        :icon="icon(node.step)"
        :x="node.x"
        :y="node.y"
        :width="cardWidth"
        :height="node.height"
        :ports="node.ports"
        :parent="!!node.step.after"
        :selected="selected === node.step.id"
        :dragging="preview?.id === node.step.id"
        :disabled="disabled"
        :trigger-ready="triggerReady"
        :status="status(node.step.id)"
        :invalid="invalidBindings.has(node.step.id)"
        :progress="stepProgress.get(node.step.id)"
        :can-wire="triggerReady && !disabled"
        :armed="armedInput === node.step.id"
        :wire-target="wireTarget === node.step.id"
        :available-outputs="
          armedInput
            ? node.ports
                .filter((port) =>
                  canReconnect(node.step.id, port.value, armedInput),
                )
                .map((port) => port.value)
            : undefined
        "
        @drag-start="startMove($event, node)"
        @move-keys="moveKeys($event, node)"
        @select="
          canSelect($event) &&
          (node.step.kind === 'trigger' && !triggerReady
            ? emit('edit', node.step.id)
            : emit('select', node.step.id))
        "
        @edit="emit('edit', node.step.id)"
        @skip="emit('skip', node.step.id)"
        @remove="emit('remove', node.step.id)"
        @output-down="
          (event, route) => startConnection(event, connection(node.id, route))
        "
        @output-click="
          (event, route) => canSelect(event) && outputClick(node.id, route)
        "
        @input-click="
          armedInput = armedInput === node.step.id ? '' : node.step.id
        "
      />
    </template>
    <template #inspector><slot name="inspector" /></template>
  </AutomationCanvas>
</template>

<style scoped>
.workflow-edge {
  fill: none;
  stroke: var(--color-slate-500);
  stroke-width: 2;
  stroke-linecap: round;
}

.edge-selected {
  stroke: var(--color-sky-300);
}

.edge-merge {
  stroke-dasharray: 6 4;
}

.workflow-edge-complete {
  stroke: var(--color-emerald-300);
  stroke-width: 3;
}

.wire-preview {
  stroke: var(--color-emerald-300);
  stroke-dasharray: 4 5;
}

.insert-step {
  position: absolute;
  translate: -50% -50%;
  border-radius: 50%;
  width: 22px;
  height: 22px;
  line-height: 1;
  background: var(--color-raised);
  border: 1px solid var(--color-slate-500);
  color: var(--color-slate-300);
  cursor: pointer;
}

@media (hover: hover) {
  .insert-step:not(.edge-active):not(:hover):not(:focus-visible) {
    opacity: 0;
  }
}

.insert-step:hover,
.insert-step:focus-visible {
  color: var(--color-emerald-300);
  border-color: currentColor;
}
</style>
