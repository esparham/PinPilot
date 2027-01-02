<script setup lang="ts">
defineProps<{ label: string; docked: boolean }>();
const emit = defineEmits<{ resize: [] }>();
</script>

<template>
  <AppButton
    variant="plain"
    type="button"
    class="workflow-panel-icon"
    :aria-label="label"
    :title="label"
    @click="emit('resize')"
  >
    <svg
      viewBox="0 0 20 20"
      fill="none"
      stroke="currentColor"
      stroke-width="1.5"
      aria-hidden="true"
    >
      <path
        :d="
          docked
            ? 'M7 3H3v4m10-4h4v4M3 13v4h4m10-4v4h-4'
            : 'M3 7h4V3m10 4h-4V3M7 17v-4H3m10 4v-4h4'
        "
      />
    </svg>
  </AppButton>
</template>
