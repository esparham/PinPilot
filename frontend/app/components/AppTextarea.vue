<script setup lang="ts">
import { computed, ref } from 'vue'

const props = defineProps<{ value?: string; variant?: 'plain' }>()
const model = defineModel<string>()
const value = computed({
  get: () => props.value !== undefined ? props.value : model.value,
  set: (next: string | undefined) => { model.value = next },
})
const element = ref<HTMLTextAreaElement>()
defineExpose({ focus: (options?: FocusOptions) => element.value?.focus(options) })
</script>

<template>
  <textarea ref="element" v-model="value" :class="variant !== 'plain' && 'field-control'" />
</template>
