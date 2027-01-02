<script setup lang="ts">
withDefaults(defineProps<{
  open: boolean;
  docked: boolean;
  title: string;
  modalClass: string;
  closeLabel: string;
  resizeLabel?: string;
  expanded?: boolean;
  busy?: boolean;
}>(), { expanded: undefined });
const emit = defineEmits<{ dismiss: []; resize: [] }>();
const titleId = useId();
const heading = ref<HTMLElement>();
defineExpose({
  focus: (options?: FocusOptions) => heading.value?.focus(options),
});
</script>

<template>
  <AppModalTransition :inline="docked">
    <AppModal
      v-if="open"
      :inline="docked"
      class="w-full rounded-2xl border border-slate-400/20 bg-dialog text-slate-200 shadow-2xl"
      :class="docked ? 'workflow-inspector' : modalClass"
      :aria-labelledby="titleId"
      @dismiss="emit('dismiss')"
      @keydown.esc="
        docked &&
        !$event.defaultPrevented &&
        ($event.stopPropagation(), emit('dismiss'))
      "
    >
      <div class="workflow-dialog-shell">
        <header class="workflow-dialog-header">
          <div class="min-w-0 flex-1">
            <h2
              :id="titleId"
              ref="heading"
              data-modal-focus
              tabindex="-1"
              class="wrap-anywhere text-base font-semibold leading-tight text-white focus:outline-none"
            >
              {{ title }}
            </h2>
            <slot name="description" />
          </div>
          <div class="flex shrink-0 items-center gap-2">
            <slot name="header-actions" />
            <AutomationResizeButton
              v-if="resizeLabel"
              :label="resizeLabel"
              :docked="expanded === undefined ? docked : !expanded"
              @resize="emit('resize')"
            />
            <AppButton
              variant="plain"
              class="workflow-panel-icon"
              :aria-label="closeLabel"
              :disabled="busy"
              @click="emit('dismiss')"
            >
              ×
            </AppButton>
          </div>
        </header>
        <slot />
        <footer
          v-if="$slots['footer-start'] || $slots['footer-end']"
          class="workflow-inspector-footer workflow-dialog-footer"
        >
          <div v-if="$slots['footer-start']" class="workflow-footer-actions">
            <slot name="footer-start" />
          </div>
          <div
            v-if="$slots['footer-end']"
            class="workflow-footer-actions workflow-save-actions"
          >
            <slot name="footer-end" />
          </div>
        </footer>
      </div>
    </AppModal>
  </AppModalTransition>
</template>
