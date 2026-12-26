<script setup lang="ts">
import { computed, useId, watchEffect } from 'vue';
import AppButton from './AppButton.vue';
const props = defineProps<{
  label: string;
  tabs: { value: string; label: string; disabled?: boolean }[];
}>();
const value = defineModel<string>({ default: '' });
const id = useId();
const enabled = computed(() => props.tabs.filter((tab) => !tab.disabled));
watchEffect(() => {
  if (!enabled.value.some((tab) => tab.value === value.value))
    value.value = enabled.value[0]?.value ?? '';
});
function move(event: KeyboardEvent, tabValue: string) {
  const tabs = enabled.value;
  if (!tabs.length) return;
  const index = tabs.findIndex((tab) => tab.value === tabValue);
  const rtl =
    getComputedStyle(event.currentTarget as HTMLElement).direction === 'rtl';
  const next = {
    ArrowLeft: (index + (rtl ? 1 : tabs.length - 1)) % tabs.length,
    ArrowRight: (index + (rtl ? tabs.length - 1 : 1)) % tabs.length,
    Home: 0,
    End: tabs.length - 1,
  }[event.key];
  if (next === undefined) return;
  event.preventDefault();
  value.value = tabs[next]!.value;
  document
    .getElementById(`${id}-tab-${props.tabs.indexOf(tabs[next]!)}`)
    ?.focus();
}
</script>

<template>
  <div class="app-tabs">
    <div class="app-tab-header">
      <div class="app-tab-list" role="tablist" :aria-label="label">
        <AppButton
          v-for="(tab, index) in tabs"
          :id="`${id}-tab-${index}`"
          :key="tab.value"
          variant="neutral"
          role="tab"
          :disabled="tab.disabled"
          :aria-selected="tab.value === value"
          :aria-controls="`${id}-panel-${index}`"
          :tabindex="tab.value === value ? 0 : -1"
          @click="value = tab.value"
          @keydown="move($event, tab.value)"
        >
          {{ tab.label }}
        </AppButton>
      </div>
      <div v-if="$slots.actions" class="app-tab-actions">
        <slot name="actions" />
      </div>
    </div>
    <div
      v-for="(tab, index) in tabs"
      v-show="tab.value === value"
      :id="`${id}-panel-${index}`"
      :key="tab.value"
      class="app-tab-panel"
      role="tabpanel"
      :aria-labelledby="`${id}-tab-${index}`"
      tabindex="0"
    >
      <slot :name="tab.value" :tab="tab"><slot :tab="tab" /></slot>
    </div>
  </div>
</template>
