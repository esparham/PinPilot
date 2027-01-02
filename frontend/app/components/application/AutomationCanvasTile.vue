<script setup lang="ts">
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
defineProps<{
  kind: string
  x: number
  y: number
  width: number
  height: number
  icon: string
  actionLabel: string
  selected: boolean
  disabled?: boolean
  dragging?: boolean
  target?: boolean
  empty?: boolean
  active?: boolean
  current?: boolean
  status?: string
  progress?: string
}>()
const emit = defineEmits<{
  dragStart: [event: PointerEvent]
  moveKeys: [event: KeyboardEvent]
  select: [event: MouseEvent]
}>()
</script>

<template>
  <div
    class="workflow-node absolute"
    :class="{
      'workflow-node-dragging': dragging,
      'workflow-node-active': active,
      'workflow-node-selected': selected,
      'workflow-node-target': target,
    }"
    :data-kind="kind"
    :data-current="current"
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
        'step-empty': empty,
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
        <svg
          v-if="symbolPaths[icon]"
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
      <slot />
    </AppButton>
    <div
      v-if="selected && $slots.actions"
      class="step-actions"
      role="group"
      :aria-label="actionLabel"
    >
      <slot name="actions" />
    </div>
    <slot name="ports" />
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
.workflow-node[data-kind='initial-state'],
.workflow-node[data-kind='action'],
.workflow-node[data-current='true'] {
  --node-accent: var(--color-emerald-300);
}
.workflow-node[data-kind='if'],
.workflow-node[data-kind='switch'],
.workflow-node[data-kind='wait'],
.workflow-node[data-kind='wait_event'],
.workflow-node[data-kind='wait_form'],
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
.workflow-node-active {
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
.step-actions :slotted(.canvas-button) {
  font-size: 0.7rem;
  min-height: 24px;
  border: 0;
  background: transparent;
  white-space: nowrap;
}
.step-actions :slotted(.canvas-button):hover {
  background: var(--color-raised);
}
</style>
