<script setup lang="ts">
defineOptions({ name: 'WorkflowEdgeControls' });
defineProps<{
  edge?: { x: number; y: number; labelX: number; labelY: number };
  branch?: string;
  below: boolean;
  canInsert: boolean;
  name: string;
}>();
const emit = defineEmits<{ insert: [] }>();
</script>

<template>
  <span
    v-if="edge && branch"
    class="workflow-edge-label absolute max-w-32 truncate text-[11px]"
    :class="{ 'workflow-edge-label-below': below }"
    :style="{ left: `${edge.labelX}px`, top: `${edge.labelY}px` }"
    :title="branch"
  >
    {{ branch }}
  </span>
  <div
    v-if="edge && canInsert"
    class="edge-target absolute"
    :style="{ left: `${edge.x}px`, top: `${edge.y}px` }"
  >
    <AppButton
      variant="plain"
      type="button"
      class="step-plus"
      :aria-label="$t('insertAStepBeforeValue', [name])"
      :title="$t('insertStep')"
      @click="emit('insert')"
    >
      +
    </AppButton>
  </div>
</template>
