<script setup lang="ts">
import { computed } from 'vue';

const props = withDefaults(defineProps<{ checked?: boolean }>(), {
  checked: undefined,
});
const model = defineModel<boolean | string[] | Set<string>>();
const value = computed({
  get: () => (props.checked !== undefined ? props.checked : model.value),
  set: (next: boolean | string[] | Set<string> | undefined) => {
    model.value = next;
  },
});
</script>

<template>
  <input v-model="value" class="app-checkbox" type="checkbox" />
</template>
