<script setup lang="ts">
import { ref } from 'vue';
import AppFileInput from './AppFileInput.vue';

const props = defineProps<{
  label: string;
  accept?: string;
  multiple?: boolean;
  disabled?: boolean;
}>();
const emit = defineEmits<{
  files: [files: File[]];
  rejected: [files: File[]];
}>();
const dragging = ref(false);

function drop(event: DragEvent) {
  dragging.value = false;
  if (props.disabled) return;
  const files = Array.from(event.dataTransfer?.files ?? []);
  const types =
    props.accept
      ?.toLowerCase()
      .split(',')
      .map((type) => type.trim())
      .filter(Boolean) ?? [];
  const accepted: File[] = [];
  const rejected: File[] = [];
  for (const file of files) {
    const matches =
      !types.length ||
      types.some((type) => {
        if (type.startsWith('.')) return file.name.toLowerCase().endsWith(type);
        if (type.endsWith('/*'))
          return file.type.toLowerCase().startsWith(type.slice(0, -1));
        return file.type.toLowerCase() === type;
      });
    if (matches && (props.multiple || accepted.length === 0))
      accepted.push(file);
    else rejected.push(file);
  }
  if (accepted.length) emit('files', accepted);
  if (rejected.length) emit('rejected', rejected);
}
</script>

<template>
  <label
    class="app-dropzone"
    :data-dragging="dragging"
    @dragover.prevent="dragging = !disabled"
    @dragleave="dragging = false"
    @drop.prevent="drop"
  >
    <slot>{{ label }}</slot>
    <AppFileInput
      :aria-label="label"
      :accept="accept"
      :multiple="multiple"
      :disabled="disabled"
      @files="emit('files', $event)"
    />
  </label>
</template>
