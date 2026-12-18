<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ checked?: boolean }>()
const model = defineModel<boolean | string[] | Set<string>>()
const value = computed({
  get: () => props.checked !== undefined ? props.checked : model.value,
  set: (next: boolean | string[] | Set<string> | undefined) => { model.value = next },
})
</script>

<template>
  <input v-model="value" class="app-checkbox" type="checkbox">
</template>
