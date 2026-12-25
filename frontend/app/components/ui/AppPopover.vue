<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, useId } from 'vue';
import AppButton from './AppButton.vue';

defineOptions({ inheritAttrs: false });
const props = defineProps<{
  id?: string;
  triggerLabel?: string;
  label?: string;
}>();
const generatedId = useId();
const trigger = ref<HTMLElement>();
const panel = ref<HTMLElement>();
function position() {
  const popup = panel.value;
  const anchor = (
    trigger.value ??
    document.querySelector<HTMLElement>(
      `[popovertarget="${CSS.escape(props.id || generatedId)}"]`,
    )
  )?.getBoundingClientRect();
  if (!popup?.matches(':popover-open') || !anchor) return;
  const { width, height } = popup.getBoundingClientRect();
  const below = anchor.bottom + 8;
  const top =
    below + height > innerHeight - 8 ? anchor.top - height - 8 : below;
  popup.style.left = `${Math.max(8, Math.min(anchor.left, innerWidth - width - 8))}px`;
  popup.style.top = `${Math.max(8, Math.min(top, innerHeight - height - 8))}px`;
}
onMounted(() => {
  window.addEventListener('resize', position);
  window.addEventListener('scroll', position, true);
});
onBeforeUnmount(() => {
  window.removeEventListener('resize', position);
  window.removeEventListener('scroll', position, true);
});
</script>

<template>
  <span v-if="triggerLabel" ref="trigger" class="app-popover-trigger">
    <AppButton :popovertarget="id || generatedId">{{ triggerLabel }}</AppButton>
  </span>
  <div
    :id="id || generatedId"
    ref="panel"
    class="app-popover"
    popover="auto"
    :aria-label="label"
    v-bind="$attrs"
    @toggle="position"
  >
    <slot />
  </div>
</template>
