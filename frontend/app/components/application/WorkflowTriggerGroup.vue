<script setup lang="ts">
defineOptions({ name: 'WorkflowTriggerGroup' });
defineProps<{
  group: {
    title: string;
    options: { value: string; label: string; icon: string; detail?: string }[];
  };
  choice: string;
}>();
const emit = defineEmits<{ select: [value: string] }>();
</script>

<template>
  <section>
    <AppText
      variant="plain"
      as="h3"
      class="mb-1 text-xs font-semibold text-slate-400"
    >
      {{ group.title }}
    </AppText>
    <div class="workflow-picker-options">
      <AppButton
        variant="plain"
        v-for="option in group.options"
        :key="option.value"
        type="button"
        class="workflow-picker-row"
        :aria-pressed="choice === option.value"
        @click="emit('select', option.value)"
      >
        <span class="workflow-picker-icon" aria-hidden="true">
          {{ option.icon }}
        </span>
        <span class="min-w-0 flex-1 break-words">
          {{ option.label }}
          <small v-if="option.detail" class="block text-slate-400">
            {{ option.detail }}
          </small>
        </span>
        <span v-if="choice === option.value" aria-hidden="true">✓</span>
      </AppButton>
    </div>
  </section>
</template>
