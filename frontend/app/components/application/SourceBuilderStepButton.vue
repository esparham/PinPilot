<script setup lang="ts">
defineOptions({ name: 'SourceBuilderStepButton' });
defineProps<{
  id: number;
  label: string;
  active: boolean;
  disabled: boolean;
  title?: string;
}>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <AppButton
    variant="plain"
    class="flex items-center gap-1.5 rounded-xl px-2 py-2 text-left text-xs transition disabled:cursor-not-allowed disabled:opacity-40 @min-[24rem]/source:px-3"
    :class="
      active
        ? 'bg-emerald-300/10 font-semibold text-emerald-200 ring-1 ring-inset ring-emerald-300/20'
        : 'text-slate-400 hover:bg-white/[.04]'
    "
    :disabled="disabled"
    :title="title"
    @click="emit('select')"
  >
    <AppBadge
      variant="plain"
      class="grid size-5 place-items-center rounded-md text-[10px]"
      :class="active ? 'bg-emerald-300 text-slate-950' : 'bg-white/10'"
    >
      {{ id }}
    </AppBadge>
    <span>{{ label }}</span>
  </AppButton>
</template>
