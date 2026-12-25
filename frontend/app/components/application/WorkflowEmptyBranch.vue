<script setup lang="ts">
defineOptions({ name: 'WorkflowEmptyBranch' });
defineProps<{
  x: number;
  y: number;
  width: number;
  label: string;
  allowAdd?: boolean;
}>();
const emit = defineEmits<{ append: [] }>();
</script>

<template>
  <div
    class="workflow-node absolute"
    :style="{ left: `${x}px`, top: `${y}px`, width: `${width}px` }"
  >
    <AppButton
      variant="plain"
      type="button"
      class="step-card step-empty branch-card"
      :disabled="!allowAdd"
      :aria-label="$t('addStepOnBranch', [label])"
      :title="label"
      @click="emit('append')"
    >
      <span class="step-icon" aria-hidden="true">+</span>
      <span class="line-clamp-2 break-words leading-tight">{{ label }}</span>
    </AppButton>
    <span class="step-port step-port-in" aria-hidden="true" />
  </div>
</template>
