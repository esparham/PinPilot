<script setup lang="ts">
import { ref } from 'vue';
import AppButton from './AppButton.vue';

defineProps<{ submitLabel?: string; busy?: boolean; variant?: 'plain' }>();
const element = ref<HTMLFormElement>();
defineExpose({
  checkValidity: () => element.value?.checkValidity() ?? true,
  reportValidity: () => element.value?.reportValidity() ?? true,
});
</script>

<template>
  <form ref="element" class="app-form" :aria-busy="busy || undefined">
    <slot />
    <slot name="actions">
      <AppButton
        v-if="submitLabel"
        type="submit"
        variant="primary"
        :disabled="busy"
      >
        {{ submitLabel }}
      </AppButton>
    </slot>
  </form>
</template>
