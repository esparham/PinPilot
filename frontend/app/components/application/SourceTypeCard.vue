<script setup lang="ts">
import type { PortDefinition } from '~/types/pinpilot';

defineOptions({ name: 'SourceTypeCard' });
defineProps<{
  name: string;
  description?: string;
  outputs?: PortDefinition[];
  tag: string;
}>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <AppCard
    variant="plain"
    as="article"
    class="flex flex-col rounded-2xl border border-white/10 bg-card p-4 transition hover:border-violet-200/25 hover:bg-violet-200/[.025]"
  >
    <div class="flex items-start justify-between gap-3">
      <div>
        <AppText variant="plain" class="font-semibold text-slate-100">
          {{ name }}
        </AppText>
        <AppText variant="plain" class="mt-1 text-xs leading-5 text-slate-400">
          {{ description }}
        </AppText>
      </div>
      <AppBadge
        variant="plain"
        class="rounded-lg bg-violet-200/[.08] px-2 py-1 text-[9px] uppercase tracking-wider text-violet-100"
      >
        {{ tag }}
      </AppBadge>
    </div>
    <div class="mt-3 flex grow flex-wrap content-start gap-1.5">
      <AppBadge
        variant="plain"
        v-for="port in outputs || []"
        :key="port.name"
        class="rounded-md border border-white/[.07] px-2 py-1 text-[9px] text-slate-400"
      >
        {{ port.label || port.name }}
      </AppBadge>
    </div>
    <AppButton
      variant="plain"
      type="button"
      class="mt-4 w-full rounded-xl border border-violet-200/20 bg-violet-200/[.08] px-3 py-2.5 text-xs font-semibold text-violet-50 hover:bg-violet-200/[.14]"
      @click="emit('select')"
    >
      {{ $t('addValue', [name]) }}
      <span aria-hidden="true" class="ml-1">→</span>
    </AppButton>
  </AppCard>
</template>
