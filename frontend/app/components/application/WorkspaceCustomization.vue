<script setup lang="ts">
const { t } = useI18n();
const { preferences, orderedLinks, saveNavigation, resetNavigation } =
  useWorkspaceNavigation();
const homeOptions = computed(() =>
  workspaceLinks.map((link) => ({ value: link.id, label: t(link.labelKey) })),
);

function setVisible(id: string, visible: boolean) {
  const hidden = preferences.value.hidden.filter((link) => link !== id);
  if (!visible) hidden.push(id);
  saveNavigation({ hidden });
}

function moveLink(index: number, offset: number) {
  const order = orderedLinks.value.map((link) => link.id);
  const target = index + offset;
  if (target < 0 || target >= order.length) return;
  const [id] = order.splice(index, 1);
  order.splice(target, 0, id!);
  saveNavigation({ order });
}
</script>

<template>
  <div class="grid max-w-5xl items-start gap-4 md:grid-cols-2">
    <div class="grid min-w-0 gap-4">
      <AppCard as="section" variant="plain" class="panel min-w-0">
        <AppText as="h2" variant="heading">{{ $t('homePage') }}</AppText>
        <AppSelect
          class="mt-3"
          :model-value="preferences.home"
          :label="$t('homePage')"
          :options="homeOptions"
          @update:model-value="saveNavigation({ home: $event })"
        />
      </AppCard>
      <AppCard variant="plain" class="panel min-w-0">
        <AppSwitch
          :model-value="preferences.showCounts"
          :label="$t('showSidebarCounts')"
          @update:model-value="saveNavigation({ showCounts: $event })"
        >
          {{ $t('showSidebarCounts') }}
        </AppSwitch>
      </AppCard>
      <AppCard variant="plain" class="panel min-w-0">
        <AppButton variant="neutral" @click="resetNavigation">
          {{ $t('resetNavigationPreferences') }}
        </AppButton>
      </AppCard>
    </div>
    <AppCard as="section" variant="plain" class="panel min-w-0">
      <AppText as="h2" variant="heading">{{ $t('sidebarLinks') }}</AppText>
      <ul class="mt-3 space-y-2">
        <li
          v-for="(link, index) in orderedLinks"
          :key="link.id"
          class="flex items-center gap-2"
        >
          <AppSwitch
            :model-value="!preferences.hidden.includes(link.id)"
            :label="$t(link.labelKey)"
            @update:model-value="setVisible(link.id, $event)"
          >
            {{ $t(link.labelKey) }}
          </AppSwitch>
          <AppIconButton
            variant="neutral"
            class="shrink-0"
            :label="$t('moveSidebarLinkUp', [$t(link.labelKey)])"
            :disabled="index === 0"
            @click="moveLink(index, -1)"
          >
            ↑
          </AppIconButton>
          <AppIconButton
            variant="neutral"
            class="shrink-0"
            :label="$t('moveSidebarLinkDown', [$t(link.labelKey)])"
            :disabled="index === orderedLinks.length - 1"
            @click="moveLink(index, 1)"
          >
            ↓
          </AppIconButton>
        </li>
      </ul>
    </AppCard>
  </div>
</template>
