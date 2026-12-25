<script setup lang="ts">
import type { useWorkflowEditorContext } from '~/composables/useWorkflowEditor';
type Editor = ReturnType<typeof useWorkflowEditorContext>;
type PickerGroup = NonNullable<
  Editor['pickerCategory']['value']
>['groups'][number];

defineOptions({ name: 'WorkflowStepPickerGroup' });
defineProps<{ group: PickerGroup; search: string; busy: boolean }>();
const emit = defineEmits<{
  select: [option: PickerGroup['options'][number]];
}>();
</script>

<template>
  <component
    :is="'name' in group ? 'details' : 'div'"
    class="workflow-picker-options"
    :open="'name' in group ? !!search.trim() : undefined"
  >
    <summary
      v-if="'name' in group"
      class="workflow-picker-row workflow-picker-group"
    >
      <span class="min-w-0 break-words">{{ group.name }}</span>
      <span class="workflow-picker-chevron" aria-hidden="true"></span>
    </summary>
    <WorkflowStepPickerOption
      v-for="option in group.options"
      :key="option.id"
      :title="option.title"
      :icon="option.icon"
      :detail="'detail' in option ? option.detail : undefined"
      :disabled="!!busy"
      @select="emit('select', option)"
    />
  </component>
</template>
