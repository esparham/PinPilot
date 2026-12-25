<script setup lang="ts">
const emit = defineEmits<{ files: [files: File[]] }>();

function change(event: Event) {
  emit('files', Array.from((event.target as HTMLInputElement).files ?? []));
}
</script>

<template>
  <input class="field-control" type="file" @change="change" />
</template>
