<script setup lang="ts">
defineProps<{ label?: string; disabled?: boolean }>();
const checked = defineModel<boolean>({ required: true });
</script>

<template>
  <button
    type="button"
    role="switch"
    :aria-label="label"
    :aria-checked="checked"
    :disabled="disabled"
    class="flex w-full items-center justify-between rounded-xl border border-white/[.09] bg-inset/20 px-3 py-2.5 text-left text-sm transition hover:border-white/20"
    @click="checked = !checked"
  >
    <span class="min-w-0 break-words text-slate-300">
      <slot>{{ checked ? $t('enabled') : $t('disabled') }}</slot>
    </span>
    <span
      class="relative ml-2 h-5 w-9 shrink-0 rounded-full transition"
      :class="checked ? 'bg-emerald-300' : 'bg-white/15'"
      aria-hidden="true"
    >
      <span
        class="absolute top-0.5 size-4 rounded-full bg-white transition-all"
        :class="checked ? 'left-[1.15rem]' : 'left-0.5'"
      />
    </span>
  </button>
</template>
