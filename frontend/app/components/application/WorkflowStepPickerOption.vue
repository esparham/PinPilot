<script setup lang="ts">
defineOptions({ name: 'WorkflowStepPickerOption' });
defineProps<{
  title: string;
  icon: string;
  detail?: string;
  disabled: boolean;
}>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <AppButton
    variant="plain"
    type="button"
    class="workflow-picker-row"
    :disabled="disabled"
    @click="emit('select')"
  >
    <span class="workflow-picker-icon" aria-hidden="true">{{ icon }}</span>
    <span class="min-w-0 flex-1">
      <span class="block break-words">{{ title }}</span>
      <span
        v-if="detail"
        class="mt-0.5 block break-words text-xs font-normal text-slate-400"
      >
        {{ detail }}
      </span>
    </span>
    <span aria-hidden="true">+</span>
  </AppButton>
</template>
