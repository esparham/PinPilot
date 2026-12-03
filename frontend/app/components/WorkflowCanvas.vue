<script setup lang="ts">
import { useWorkflowLabels, type WorkflowStep, type StepRun } from '~/utils/workflow'

const { branchLabel, runStatusLabel } = useWorkflowLabels()
const props = defineProps<{
  steps: WorkflowStep[]; selected: string; results: Record<string, StepRun>
  label: (step: WorkflowStep) => string; pins: Record<string, unknown>; allowAdd?: boolean; triggerReady: boolean; disabled?: boolean
}>()
const emit = defineEmits<{ select: [id: string]; append: [id: string]; insert: [id: string] }>()
const viewport = ref<HTMLDivElement | null>(null)
const width = 176
const height = 60
const xGap = 118
const yGap = 50
const margin = 42

const symbols: Record<WorkflowStep['kind'], string> = {
  trigger: '↯', action: '↗', fields: '≡', if: '⑂', show: '▤', switch: '⑃', transform: '{ }', foreach: '↻',
}
const statusMarks: Record<StepRun['status'], string> = { succeeded: '✓', failed: '!', pinned: '◆', skipped: '–' }

const layout = computed(() => {
  const positions = new Map<string, { x: number; y: number }>()
  const children = new Map<string | null, WorkflowStep[]>()
  for (const step of props.steps) children.set(step.after, [...(children.get(step.after) || []), step])
  let row = 0
  let deepest = 0
  function place(step: WorkflowStep, depth: number): number {
    deepest = Math.max(deepest, depth)
    const descendants = children.get(step.id) || []
    const rows = descendants.map(child => place(child, depth + 1))
    const y = rows.length ? (rows[0]! + rows[rows.length - 1]!) / 2 : margin + row++ * (height + yGap)
    positions.set(step.id, { x: margin + depth * (width + xGap), y })
    return y
  }
  const first = props.steps.find(step => step.kind === 'trigger')
  if (first) place(first, 0)
  const nodes = props.steps.flatMap(step => {
    const position = positions.get(step.id)
    const parent = step.after ? positions.get(step.after) : undefined
    return position ? [{ step, ...position, parent, branch: branchLabel(props.steps.find(item => item.id === step.after), step.route) }] : []
  })
  return { nodes, width: margin * 2 + (deepest + 1) * (width + xGap) - 48, height: margin * 2 + Math.max(1, row) * (height + yGap) }
})

watch(() => props.selected, async id => {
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
})

const outgoing = computed(() => new Set(props.steps.map(step => step.after)))

function status(id: string) {
  return props.pins[id] ? 'pinned' : props.results[id]?.status
}

function connector(node: typeof layout.value.nodes[number]) {
  const source = node.parent!
  const top = Math.min(source.y, node.y) + height / 2
  return { left: `${source.x + width}px`, top: `${top}px`,
    width: `${node.x - source.x - width}px`, height: `${Math.abs(node.y - source.y)}px` }
}
</script>

<template>
  <div ref="viewport" class="workflow-viewport" :aria-label="$t('workflowCanvas')">
    <div class="workflow-grid relative min-h-full min-w-full" :style="{ width: `${layout.width}px`, height: `${layout.height}px` }">
      <template v-for="node in layout.nodes" :key="`edge-${node.step.id}`">
        <div v-if="node.parent" class="workflow-edge absolute flex items-stretch" :style="connector(node)"
          :class="{ 'workflow-edge-complete': status(node.step.id) === 'succeeded' || status(node.step.id) === 'pinned' }" aria-hidden="true">
          <div class="w-1/2 border-current" :class="node.y >= node.parent.y ? 'border-t' : 'border-b'" />
          <div class="w-1/2 border-l border-current" :class="node.y >= node.parent.y ? 'border-b' : 'border-t'" />
          <span v-if="node.branch" class="workflow-edge-label absolute -top-5 left-2 max-w-full truncate text-[11px]" :title="node.branch">{{ node.branch }}</span>
        </div>
        <div v-if="node.parent && allowAdd" class="edge-target absolute"
          :style="{ left: `${node.x - 42}px`, top: `${node.y + height / 2}px` }">
          <button type="button" class="step-plus" :aria-label="$t('insertAStepBeforeValue', [label(node.step)])"
            :title="$t('insertStep')" @click="emit('insert', node.step.id)">+</button>
        </div>
      </template>
      <div v-for="node in layout.nodes" :key="node.step.id" class="workflow-node absolute"
        :style="{ left: `${node.x}px`, top: `${node.y}px`, width: `${width}px` }">
        <button type="button" class="step-card" :data-kind="node.step.kind" :data-status="status(node.step.id)"
          :class="{ 'step-empty': node.step.kind === 'trigger' && !triggerReady }"
          :aria-pressed="node.step.id === selected" :disabled="disabled" @click="emit('select', node.step.id)">
          <span class="step-icon" aria-hidden="true">{{ node.step.kind === 'trigger' && !triggerReady ? '+' : symbols[node.step.kind] }}</span>
          <span v-if="node.step.kind === 'trigger' && !triggerReady">{{ $t('addTrigger') }}</span>
          <span v-else class="min-w-0">
            <span v-if="node.step.kind === 'trigger'" class="block text-[10px] font-medium text-slate-400">{{ $t('trigger') }}</span>
            <span class="block truncate" :title="label(node.step)">{{ label(node.step) }}</span>
          </span>
          <span v-if="status(node.step.id)" class="step-status" :title="runStatusLabel(status(node.step.id)!)">
            <span aria-hidden="true">{{ statusMarks[status(node.step.id)!] }}</span>
            <span class="sr-only">{{ runStatusLabel(status(node.step.id)!) }}</span>
          </span>
        </button>
        <span v-if="allowAdd || outgoing.has(node.step.id)" class="step-port step-port-out" aria-hidden="true" />
        <span v-if="node.parent" class="step-port step-port-in" aria-hidden="true" />
        <div v-if="allowAdd" class="step-tail" :class="{ 'step-tail-open': !outgoing.has(node.step.id) }">
          <button type="button" class="step-plus" :aria-label="$t('addStepAfterValue', [label(node.step)])"
            :title="$t('addStep')" @click="emit('append', node.step.id)">+</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.workflow-viewport {
  height: clamp(18rem, 55dvh, 42rem);
  overflow: auto;
  background: var(--color-code);
}
.workflow-grid { background-image: radial-gradient(circle, color-mix(in srgb, var(--color-slate-500) 44%, transparent) 1px, transparent 1px); background-size: 20px 20px; }
.workflow-edge { color: var(--color-slate-600); }
.workflow-edge-complete { color: var(--color-emerald-300); }
.workflow-edge-label { color: var(--color-slate-300); background: var(--color-code); padding-inline: .25rem; }
.step-card {
  position: relative; display: flex; align-items: center; gap: .6rem; width: 100%; height: 60px;
  padding: .55rem .65rem; border: 1px solid var(--color-slate-600); border-radius: .7rem;
  background: var(--color-raised); color: var(--color-slate-100); font-size: .8rem; font-weight: 650; text-align: left;
}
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
.step-status { margin-left: auto; flex: none; color: var(--color-emerald-300); }
.step-card[data-status="failed"] .step-status { color: var(--color-rose-300); }
.step-card[data-status="skipped"] .step-status { color: var(--color-slate-400); }
.step-port { position: absolute; top: 50%; width: .45rem; height: .45rem; border: 1px solid var(--color-slate-500); border-radius: 50%; background: var(--color-code); translate: -50% -50%; pointer-events: none; }
.step-port-in { left: 0; }
.step-port-out { left: 100%; }
.step-tail { position: absolute; left: 100%; top: 50%; display: flex; align-items: center; translate: 0 -50%; }
.step-tail::before { content: ''; width: 1.2rem; border-top: 1px solid var(--color-slate-600); }
.edge-target { translate: 0 -50%; }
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
