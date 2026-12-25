<script setup lang="ts">
defineOptions({ name: 'WorkflowLogEntry' });
defineProps<{ name: string; status: string; selected: boolean }>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <AppButton
    variant="plain"
    type="button"
    class="workflow-picker-row"
    :aria-pressed="selected"
    @click="emit('select')"
  >
    <span class="min-w-0 break-words">{{ name }}</span>
    <span class="text-xs text-slate-400">{{ status }}</span>
  </AppButton>
</template>
