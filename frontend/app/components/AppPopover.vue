<script setup lang="ts">
import { useId } from 'vue'
import AppButton from './AppButton.vue'

defineOptions({ inheritAttrs: false })
defineProps<{ id?: string; triggerLabel?: string; label?: string }>()
const generatedId = useId()
</script>

<template>
  <AppButton v-if="triggerLabel" :popovertarget="id || generatedId">{{ triggerLabel }}</AppButton>
  <div :id="id || generatedId" class="app-popover" popover="auto" :aria-label="label" v-bind="$attrs">
    <slot />
  </div>
</template>
