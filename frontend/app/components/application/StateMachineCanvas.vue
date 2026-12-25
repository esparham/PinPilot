<script setup lang="ts">
import type { MachineDraft, MachineState } from '~/utils/stateMachine';

const props = defineProps<{
  draft: MachineDraft;
  current: string | null;
  selected: string;
}>();
const emit = defineEmits<{
  select: [id: string];
  move: [id: string, position: { x: number; y: number }];
  addTransition: [id: string];
}>();
const { t } = useI18n();
const viewport = ref<HTMLElement>();
const expandButton = ref<{ focus: () => void }>();
const expanded = ref(false);
const zoom = ref(1);
const padding = 48;
const width = 176;
const height = 68;
const points = computed(
  () =>
    new Map(
      props.draft.states.map((state, index) => [
        state.id,
        state.position ?? {
          x: 65 + (index % 3) * 230,
          y: 58 + Math.floor(index / 3) * 145,
        },
      ]),
    ),
);
const bounds = computed(() => ({
  width: Math.max(
    580,
    ...Array.from(points.value.values(), (p) => p.x + width + 140),
  ),
  height: Math.max(
    310,
    ...Array.from(points.value.values(), (p) => p.y + height + 130),
  ),
}));
const edges = computed(() =>
  props.draft.transitions.flatMap((edge) => {
    const from = points.value.get(edge.source);
    const to = points.value.get(edge.target);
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
      const x = from.x + width;
      const y = from.y + height / 2;
      const radius = 72 + offset;
      return [
        {
          edge,
          label,
          path: `M ${x} ${y - 10} C ${x + radius} ${y - radius}, ${x + radius} ${y + radius}, ${x} ${y + 10}`,
          x: x + radius * 0.75,
          y,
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
  }),
);

function setZoom(value: number) {
  zoom.value = Math.max(0.4, Math.min(2, Math.round(value * 100) / 100));
}
function wheel(event: WheelEvent) {
  if (!event.ctrlKey && !event.metaKey) return;
  event.preventDefault();
  setZoom(zoom.value + (event.deltaY < 0 ? 0.1 : -0.1));
}
function collapse() {
  if (!expanded.value) return;
  expanded.value = false;
  nextTick(() => expandButton.value?.focus());
}
let drag:
  | {
      id: string;
      pointer: number;
      x: number;
      y: number;
      startX: number;
      startY: number;
    }
  | undefined;
const panning = ref(false);
let pan:
  | { pointer: number; x: number; y: number; left: number; top: number }
  | undefined;
function startPan(event: PointerEvent) {
  if (
    event.button !== 0 ||
    !viewport.value ||
    (event.target as HTMLElement).closest('button, [data-edge]')
  )
    return;
  pan = {
    pointer: event.pointerId,
    x: event.clientX,
    y: event.clientY,
    left: viewport.value.scrollLeft,
    top: viewport.value.scrollTop,
  };
  panning.value = true;
  viewport.value.setPointerCapture(event.pointerId);
}
function movePan(event: PointerEvent) {
  if (!pan || event.pointerId !== pan.pointer || !viewport.value) return;
  viewport.value.scrollLeft = pan.left - (event.clientX - pan.x);
  viewport.value.scrollTop = pan.top - (event.clientY - pan.y);
}
function finishPan() {
  pan = undefined;
  panning.value = false;
}
function start(event: PointerEvent, state: MachineState) {
  if (event.button !== 0) return;
  const position = points.value.get(state.id)!;
  drag = {
    id: state.id,
    pointer: event.pointerId,
    x: event.clientX,
    y: event.clientY,
    startX: position.x,
    startY: position.y,
  };
  (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId);
  emit('select', state.id);
}
function move(event: PointerEvent) {
  if (!drag || event.pointerId !== drag.pointer) return;
  emit('move', drag.id, {
    x: Math.max(
      12,
      Math.min(
        20_000,
        Math.round(drag.startX + (event.clientX - drag.x) / zoom.value),
      ),
    ),
    y: Math.max(
      12,
      Math.min(
        20_000,
        Math.round(drag.startY + (event.clientY - drag.y) / zoom.value),
      ),
    ),
  });
}
function keyboard(event: KeyboardEvent, state: MachineState) {
  const offset = (
    {
      ArrowLeft: [-12, 0],
      ArrowRight: [12, 0],
      ArrowUp: [0, -12],
      ArrowDown: [0, 12],
    } as Record<string, number[]>
  )[event.key];
  if (!offset) return;
  event.preventDefault();
  const p = points.value.get(state.id)!;
  emit('move', state.id, {
    x: Math.max(12, Math.min(20_000, p.x + offset[0]!)),
    y: Math.max(12, Math.min(20_000, p.y + offset[1]!)),
  });
}
</script>

<template>
  <div :class="{ 'canvas-expanded': expanded }" @keydown.esc="collapse">
    <div class="canvas-controls" role="group" :aria-label="$t('smDiagram')">
      <AppButton
        ref="expandButton"
        variant="plain"
        class="canvas-button mr-auto"
        :aria-expanded="expanded"
        @click="expanded = !expanded"
      >
        {{
          $t(expanded ? 'restoreWorkflowDesigner' : 'expandWorkflowDesigner')
        }}
      </AppButton>
      <AppButton
        variant="plain"
        class="canvas-button"
        :aria-label="$t('zoomOut')"
        :disabled="zoom <= 0.4"
        @click="setZoom(zoom - 0.1)"
      >
        −
      </AppButton>
      <AppButton
        variant="plain"
        class="canvas-button canvas-zoom-level"
        :aria-label="$t('resetZoom')"
        @click="setZoom(1)"
      >
        {{ Math.round(zoom * 100) }}%
      </AppButton>
      <AppButton
        variant="plain"
        class="canvas-button"
        :aria-label="$t('zoomIn')"
        :disabled="zoom >= 2"
        @click="setZoom(zoom + 0.1)"
      >
        +
      </AppButton>
    </div>
    <div
      ref="viewport"
      class="workflow-viewport"
      :class="{ 'workflow-panning': panning }"
      tabindex="0"
      role="region"
      :aria-label="$t('smDiagram')"
      :aria-description="$t('workflowPanHint')"
      @wheel="wheel"
      @pointerdown="startPan"
      @pointermove="movePan"
      @pointerup="finishPan"
      @pointercancel="finishPan"
      @lostpointercapture="finishPan"
    >
      <div
        class="workflow-surface"
        :style="{
          '--canvas-padding': padding + 'px',
          '--canvas-width': bounds.width + 'px',
          '--canvas-height': bounds.height + 'px',
          '--canvas-zoom': zoom,
        }"
      >
        <div class="workflow-grid">
          <svg class="absolute inset-0 h-full w-full" aria-hidden="true">
            <defs>
              <marker
                id="sm-arrow"
                markerWidth="8"
                markerHeight="8"
                refX="7"
                refY="4"
                orient="auto"
              >
                <path d="M0 0 L8 4 L0 8 Z" fill="var(--color-slate-500)" />
              </marker>
              <marker
                id="sm-arrow-selected"
                markerWidth="8"
                markerHeight="8"
                refX="7"
                refY="4"
                orient="auto"
              >
                <path d="M0 0 L8 4 L0 8 Z" fill="var(--color-emerald-300)" />
              </marker>
            </defs>
            <g
              v-for="item in edges"
              :key="item.edge.id"
              data-edge
              class="machine-edge"
              :class="{ 'machine-edge-selected': selected === item.edge.id }"
            >
              <path
                :d="item.path"
                fill="none"
                stroke="transparent"
                stroke-width="16"
                class="cursor-pointer"
                @click="emit('select', item.edge.id)"
              />
              <path
                :d="item.path"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                :marker-end="
                  selected === item.edge.id
                    ? 'url(#sm-arrow-selected)'
                    : 'url(#sm-arrow)'
                "
                pointer-events="none"
              />
            </g>
          </svg>
          <AppButton
            v-for="item in edges"
            :key="item.edge.id"
            variant="plain"
            class="absolute machine-edge-label"
            :style="{ left: item.x + 'px', top: item.y + 'px' }"
            :aria-pressed="selected === item.edge.id"
            :title="item.label"
            @click="emit('select', item.edge.id)"
          >
            {{ item.label }}
          </AppButton>
          <div
            v-for="state in draft.states"
            :key="state.id"
            class="absolute"
            :class="{ 'z-10': selected === state.id }"
            :style="{
              left: points.get(state.id)!.x + 'px',
              top: points.get(state.id)!.y + 'px',
              width: width + 'px',
              height: height + 'px',
            }"
          >
            <AppButton
              variant="plain"
              class="machine-state-node"
              :aria-pressed="selected === state.id"
              :data-current="state.id === current"
              @pointerdown.stop="start($event, state)"
              @pointermove="move"
              @pointerup="drag = undefined"
              @pointercancel="drag = undefined"
              @lostpointercapture="drag = undefined"
              @click="emit('select', state.id)"
              @keydown="keyboard($event, state)"
            >
              <span class="machine-state-icon" aria-hidden="true">
                {{ state.id === draft.initial ? '◉' : '◇' }}
              </span>
              <span class="min-w-0">
                <span class="block truncate text-xs text-slate-400">
                  {{ $t(state.id === draft.initial ? 'smInitial' : 'smState') }}
                  <template v-if="state.id === current">
                    · {{ $t('smCurrent') }}
                  </template>
                </span>
                <span
                  class="block truncate text-sm font-semibold"
                  :title="state.name"
                >
                  {{ state.name }}
                </span>
              </span>
            </AppButton>
            <span class="machine-state-port in" aria-hidden="true" />
            <span class="machine-state-port out" aria-hidden="true" />
            <AppButton
              v-if="selected === state.id && draft.transitions.length < 200"
              variant="plain"
              class="canvas-button machine-state-add"
              :aria-label="$t('smAddTransition')"
              :title="$t('smAddTransition')"
              @click="emit('addTransition', state.id)"
            >
              +
            </AppButton>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
