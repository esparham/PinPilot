<script setup lang="ts">
import AppText from './AppText.vue';
import AppButton from './AppButton.vue';

defineProps<{
  title?: string;
  message?: string;
  urgent?: boolean;
  dismissLabel?: string;
}>();
const open = defineModel<boolean>('open', { default: true });
const emit = defineEmits<{ dismiss: [] }>();
</script>

<template>
  <div v-if="open" class="app-alert">
    <div :role="urgent ? 'alert' : 'status'">
      <strong v-if="title">{{ title }}</strong>
      <slot>
        <AppText variant="plain" v-if="message" class="app-item-description">
          {{ message }}
        </AppText>
      </slot>
    </div>
    <div v-if="dismissLabel || $slots.actions" class="app-flex">
      <slot name="actions" />
      <AppButton
        v-if="dismissLabel"
        variant="ghost"
        @click="((open = false), emit('dismiss'))"
      >
        {{ dismissLabel }}
      </AppButton>
    </div>
  </div>
</template>
