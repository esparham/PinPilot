<script setup lang="ts">
defineOptions({ name: 'CommandPaletteItem' });
defineProps<{
  id: string;
  label: string;
  group: string;
  hint: string;
  selected: boolean;
}>();
const emit = defineEmits<{ choose: []; activate: [] }>();
</script>

<template>
  <AppButton
    variant="plain"
    :id="id"
    type="button"
    role="option"
    tabindex="-1"
    :aria-selected="selected"
    class="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm"
    :class="
      selected
        ? 'bg-emerald-300/10 text-emerald-100'
        : 'text-slate-300 hover:bg-white/[.05]'
    "
    @mousedown.prevent
    @click="emit('choose')"
    @mousemove="emit('activate')"
  >
    <span class="truncate">{{ label }}</span>
    <span class="shrink-0 text-[10px] uppercase tracking-wider text-slate-500">
      {{ group }} · {{ hint }}
    </span>
  </AppButton>
</template>
