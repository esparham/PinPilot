<script setup lang="ts">
import AutomationCanvas from './AutomationCanvas.vue';
import AutomationCanvasTile from './AutomationCanvasTile.vue';
import AutomationOutputPort from './AutomationOutputPort.vue';
import type { MachineDraft, MachineState } from '~/utils/stateMachine';
import type { StepPosition } from '~/utils/workflow';
import {
  canvasWire,
  cardWidth as width,
  headerHeight as height,
} from '~/utils/workflowCanvas';

const props = defineProps<{
  draft: MachineDraft;
  current: string | null;
  selected: string;
  disabled?: boolean;
}>();
const emit = defineEmits<{
  edit: [id: string];
  removeState: [];
  move: [id: string, position: StepPosition];
  addTransition: [source: string, target?: string];
}>();
const { t } = useI18n();
const items = computed(() =>
  props.draft.states.map((state, index) => ({
    ...state,
    ...(state.position ?? {
      x: 65 + (index % 3) * 230,
      y: 58 + Math.floor(index / 3) * 145,
    }),
    width,
    height,
  })),
);
const preview = ref<{ id: string; position: StepPosition }>();
function position(node: StepPosition & { id: string }) {
  return preview.value?.id === node.id ? preview.value.position : node;
}
const connectingTo = ref<string>();
const wire = ref<string>();
function connection(state: (typeof items.value)[number]) {
  const from = { x: state.x + width + 8, y: state.y + height / 2 };
  return {
    onTrack(point: StepPosition, hit: Element | null) {
      connectingTo.value =
        hit?.closest<HTMLElement>('[data-canvas-node]')?.dataset.canvasNode;
      wire.value = canvasWire(
        from,
        point,
        Math.max(state.y + height, point.y),
      ).path;
    },
    onDrop() {
      if (connectingTo.value)
        emit('addTransition', state.id, connectingTo.value);
    },
    onFinish() {
      connectingTo.value = undefined;
      wire.value = undefined;
    },
  };
}
function stateLabel(state: MachineState) {
  return t(state.id === props.draft.initial ? 'smInitial' : 'smState');
}

const edges = computed(() => {
  const points = new Map(items.value.map((node) => [node.id, position(node)]));
  return props.draft.transitions.flatMap((edge) => {
    const from = points.get(edge.source);
    const to = points.get(edge.target);
    if (!from || !to) return [];
    const label =
      edge.kind === 'timeout'
        ? t('smAfterSeconds', { seconds: edge.seconds })
        : edge.event || t('smEvent');
    const parallel = props.draft.transitions.filter(
      (item) => item.source === edge.source && item.target === edge.target,
    );
    const offset = parallel.indexOf(edge) * 25;
    if (edge.source === edge.target) {
      const x = from.x + width / 2;
      const y = from.y + height;
      const radius = 72 + offset;
      return [
        {
          edge,
          label,
          path: `M ${x + 10} ${y} C ${x + radius} ${y + radius}, ${x - radius} ${y + radius}, ${x - 10} ${y}`,
          x,
          y: y + radius * 0.75,
        },
      ];
    }
    const dx = to.x - from.x;
    const dy = to.y - from.y;
    const horizontal = Math.abs(dx) >= Math.abs(dy) * 0.75;
    const forward = horizontal ? dx >= 0 : dy >= 0;
    const x1 = from.x + (horizontal ? (forward ? width : 0) : width / 2);
    const x2 = to.x + (horizontal ? (forward ? 0 : width) : width / 2);
    const y1 = from.y + (horizontal ? height / 2 : forward ? height : 0);
    const y2 = to.y + (horizontal ? height / 2 : forward ? 0 : height);
    const reverse = props.draft.transitions.some(
      (item) => item.source === edge.target && item.target === edge.source,
    );
    const curve = (reverse || offset ? 32 + offset : 0) * (forward ? -1 : 1);
    const middleX = (x1 + x2) / 2;
    const middleY = (y1 + y2) / 2;
    const path = horizontal
      ? `M ${x1} ${y1} C ${middleX} ${y1 + curve}, ${middleX} ${y2 + curve}, ${x2} ${y2}`
      : `M ${x1} ${y1} C ${x1 + curve} ${middleY}, ${x2 + curve} ${middleY}, ${x2} ${y2}`;
    return [
      {
        edge,
        label,
        path,
        x: middleX + (horizontal ? 0 : curve * 0.75),
        y: middleY + (horizontal ? curve * 0.75 : 0),
      },
    ];
  });
});
</script>

<template>
  <AutomationCanvas
    v-model:preview="preview"
    :name="draft.name"
    :summary="$t('smStateCount', draft.states.length)"
    :canvas-label="$t('smDiagram')"
    :items="items"
    :selected="selected"
    :disabled="disabled"
    @move="(id, position) => emit('move', id, position)"
  >
    <template #wires="{ markerEnd }">
      <g
        v-for="item in edges"
        :key="item.edge.id"
        data-canvas-interactive
        :class="{
          'edge-selected': [
            item.edge.id,
            item.edge.source,
            item.edge.target,
          ].includes(selected),
        }"
      >
        <path
          :d="item.path"
          class="edge-hit"
          @click="emit('edit', item.edge.id)"
        />
        <path :d="item.path" class="machine-edge" :marker-end="markerEnd" />
      </g>
      <path v-if="wire" class="machine-edge wire-preview" :d="wire" />
    </template>
    <template #default="{ startMove, moveKeys, canSelect, startConnection }">
      <AppButton
        v-for="item in edges"
        :key="item.edge.id"
        variant="plain"
        class="machine-edge-label"
        :style="{ left: item.x + 'px', top: item.y + 'px' }"
        :aria-pressed="selected === item.edge.id"
        :title="item.label"
        @click="emit('edit', item.edge.id)"
      >
        {{ item.label }}
      </AppButton>
      <AutomationCanvasTile
        v-for="state in items"
        :key="state.id"
        :data-canvas-node="state.id"
        :kind="state.id === draft.initial ? 'initial-state' : 'state'"
        :target="connectingTo === state.id"
        :icon="state.id === draft.initial ? '◉' : '◇'"
        :x="position(state).x"
        :y="position(state).y"
        :width="width"
        :height="height"
        :action-label="$t('workflowStepActions', [state.name])"
        :selected="selected === state.id"
        :dragging="preview?.id === state.id"
        :active="current === state.id"
        :current="current === state.id"
        :disabled="disabled"
        @drag-start="startMove($event, state)"
        @move-keys="moveKeys($event, state)"
        @select="canSelect($event) && emit('edit', state.id)"
      >
        <span class="min-w-0">
          <span class="block truncate text-[10px] font-medium text-slate-400">
            {{ stateLabel(state) }}
            <template v-if="state.id === current">
              · {{ $t('smCurrent') }}</template
            >
          </span>
          <span
            class="line-clamp-2 break-words leading-tight"
            :title="state.name"
          >
            {{ state.name }}
          </span>
        </span>
        <template #actions>
          <AppButton
            variant="plain"
            class="canvas-button"
            :disabled="disabled"
            @click="emit('edit', state.id)"
          >
            {{ $t('edit') }}
          </AppButton>
          <AppButton
            v-if="draft.states.length > 1"
            variant="plain"
            class="canvas-button text-rose-300!"
            :aria-label="$t('smRemoveState')"
            :disabled="disabled"
            @click="emit('removeState')"
          >
            {{ $t('remove') }}
          </AppButton>
        </template>
        <template #ports>
          <AutomationOutputPort
            v-if="draft.transitions.length < 200"
            :label="$t('smAddTransition')"
            :title="$t('smTransitionPortHint')"
            :disabled="disabled"
            @pointerdown="startConnection($event, connection(state))"
            @click="canSelect($event) && emit('addTransition', state.id)"
          />
        </template>
      </AutomationCanvasTile>
    </template>
    <template #inspector><slot name="inspector" /></template>
  </AutomationCanvas>
</template>

<style scoped>
.edge-hit {
  fill: none;
  stroke: transparent;
  stroke-width: 16;
  pointer-events: stroke;
  cursor: pointer;
}
.machine-edge {
  fill: none;
  stroke: var(--color-slate-500);
  stroke-width: 2;
  stroke-linecap: round;
}
.wire-preview {
  stroke: var(--color-emerald-300);
  stroke-dasharray: 4 5;
}
.edge-selected .machine-edge {
  stroke: var(--color-sky-300);
}
.machine-edge-label {
  position: absolute;
  max-width: 11rem;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  translate: -50% -50%;
  background: var(--color-code);
  padding: 0.2rem 0.4rem;
  border: 1px solid var(--color-slate-700);
  border-radius: 0.35rem;
  color: var(--color-slate-300);
  font-size: 0.7rem;
}
.machine-edge-label:hover,
.machine-edge-label[aria-pressed='true'] {
  border-color: var(--color-sky-300);
  color: var(--color-sky-300);
}
</style>
