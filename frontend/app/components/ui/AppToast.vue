<script setup lang="ts">
import AppText from './AppText.vue';
import { onBeforeUnmount, watch } from 'vue';
import AppButton from './AppButton.vue';

const props = defineProps<{
  dismissLabel?: string;
  label?: string;
  message?: string;
  duration?: number;
}>();
const emit = defineEmits<{ dismiss: [] }>();
const open = defineModel<boolean>('open', { default: true });

function close() {
  open.value = false;
  emit('dismiss');
}
let timer: ReturnType<typeof setTimeout> | undefined;
watch(
  () => [open.value, props.duration],
  () => {
    clearTimeout(timer);
    if (open.value && props.duration && props.duration > 0)
      timer = setTimeout(close, props.duration);
  },
  { immediate: true },
);
onBeforeUnmount(() => clearTimeout(timer));
</script>

<template>
  <div class="app-toast-region">
    <div role="status">
      <div v-if="open" class="app-toast">
        <slot :close="close">
          <strong v-if="label">{{ label }}</strong>
          <AppText variant="plain" v-if="message" class="app-item-description">
            {{ message }}
          </AppText>
        </slot>
        <AppButton v-if="dismissLabel" variant="ghost" @click="close">
          {{ dismissLabel }}
        </AppButton>
      </div>
    </div>
  </div>
</template>
