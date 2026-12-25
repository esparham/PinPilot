<script setup lang="ts">
import {
  useWorkflowLabels,
  type StepKind,
  type StepRun,
} from '~/utils/workflow';
const { runStatusLabel, stepLabel } = useWorkflowLabels();
const statusMarks: Record<StepRun['status'], string> = {
  succeeded: '✓',
  failed: '!',
  pinned: '◆',
  skipped: '–',
};

defineOptions({ name: 'WorkflowCanvasNode' });
defineProps<{
  kind: StepKind;
  hasName: boolean;
  x: number;
  y: number;
  width: number;
  dragging: boolean;
  selected: boolean;
  disabled?: boolean;
  triggerReady: boolean;
  progress?: 'running' | 'finished';
  status?: StepRun['status'];
  invalid: boolean;
  name: string;
  icon: string;
  parent: boolean;
  outgoing: boolean;
  allowAdd?: boolean;
}>();
const emit = defineEmits<{
  dragStart: [event: PointerEvent];
  dragMove: [event: PointerEvent];
  dragEnd: [event: PointerEvent];
  moveKeys: [event: KeyboardEvent];
  select: [event: MouseEvent];
  edit: [];
  skip: [];
  remove: [];
  append: [];
}>();
</script>

<template>
  <div
    class="workflow-node absolute"
    :class="{
      'workflow-node-dragging': dragging,
      'workflow-node-selected': selected,
    }"
    :style="{ left: `${x}px`, top: `${y}px`, width: `${width}px` }"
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
      @pointermove="emit('dragMove', $event)"
      @pointerup="emit('dragEnd', $event)"
      @pointercancel="emit('dragEnd', $event)"
      @lostpointercapture="emit('dragEnd', $event)"
      @keydown="emit('moveKeys', $event)"
      @click="emit('select', $event)"
    >
      <span class="step-icon" aria-hidden="true">
        {{ kind === 'trigger' && !triggerReady ? '+' : icon }}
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
    <span
      v-if="allowAdd || outgoing"
      class="step-port step-port-out"
      aria-hidden="true"
    />
    <span v-if="parent" class="step-port step-port-in" aria-hidden="true" />
    <div
      v-if="kind !== 'gap' && allowAdd"
      class="step-tail"
      :class="{
        'step-tail-open':
          selected || (!outgoing && kind !== 'if' && kind !== 'switch'),
      }"
    >
      <AppButton
        variant="plain"
        type="button"
        class="step-plus"
        :aria-label="$t('addStepAfterValue', [name])"
        :title="$t('addStep')"
        @click="emit('append')"
      >
        +
      </AppButton>
    </div>
  </div>
</template>
