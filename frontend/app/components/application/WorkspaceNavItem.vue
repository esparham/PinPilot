<script setup lang="ts">
defineOptions({ name: 'WorkspaceNavItem' });
defineProps<{
  item: {
    id: string;
    label: string;
    icon: string;
    to: string;
    count?: number;
    countLabel?: string;
  };
  active: boolean;
  sidebarCollapsed: boolean;
}>();
</script>

<template>
  <NuxtLink
    :to="item.to"
    class="workspace-nav-link group relative flex shrink-0 items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm transition lg:w-full"
    :class="[
      active
        ? 'bg-emerald-300/10 font-semibold text-emerald-200 ring-1 ring-inset ring-emerald-300/10'
        : 'text-slate-400 hover:bg-white/[.04] hover:text-white',
      { 'lg:justify-center lg:px-0': sidebarCollapsed },
    ]"
    :title="sidebarCollapsed ? item.label : undefined"
  >
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="1.75"
      stroke-linecap="round"
      stroke-linejoin="round"
      class="mx-0.5 size-5 shrink-0"
      :class="
        active ? 'text-emerald-300' : 'text-slate-500 group-hover:text-current'
      "
    >
      <path :d="item.icon" />
    </svg>
    <span :class="{ 'lg:sr-only': sidebarCollapsed }">{{ item.label }}</span>
    <AppBadge
      variant="plain"
      v-if="item.count"
      :title="item.countLabel"
      class="ml-auto min-w-5 rounded-md bg-white/[.06] px-1.5 py-0.5 text-center text-[10px] tabular-nums text-slate-400"
      :class="{ 'lg:hidden': sidebarCollapsed }"
    >
      <template v-if="item.countLabel">
        <span aria-hidden="true">{{ item.count }}</span>
        <span class="sr-only">{{ item.countLabel }}</span>
      </template>
      <template v-else>{{ item.count }}</template>
    </AppBadge>
  </NuxtLink>
</template>
