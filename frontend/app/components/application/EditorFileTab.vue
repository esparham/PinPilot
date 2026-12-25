<script setup lang="ts">
defineOptions({ name: 'EditorFileTab' });
const props = defineProps<{
  file: string;
  selected: boolean;
  renaming: boolean;
  locked: boolean;
  removable: boolean;
  maxLength: number;
}>();
const emit = defineEmits<{
  select: [];
  rename: [];
  cancel: [];
  finish: [input: HTMLInputElement];
  remove: [];
}>();

const filename =
  useTemplateRef<Pick<HTMLInputElement, 'focus' | 'select'>>('filename');
watch(
  () => props.selected && props.renaming,
  async (editing) => {
    if (!editing) return;
    await nextTick();
    filename.value?.focus();
    filename.value?.select();
  },
);
</script>

<template>
  <div
    class="flex max-w-full items-center rounded-t-md border-b-2"
    :class="
      selected
        ? 'border-emerald-300 bg-emerald-300/10 text-emerald-200'
        : 'border-transparent text-slate-400'
    "
  >
    <AppInput
      variant="plain"
      v-if="selected && renaming && !locked"
      ref="filename"
      class="mx-2 w-32 min-w-0 rounded bg-well px-1 font-mono text-xs"
      :value="file"
      :maxlength="maxLength"
      :aria-label="$t('scriptFiles.fileName')"
      @blur="emit('finish', $event.target as HTMLInputElement)"
      @keydown.enter.prevent="($event.target as HTMLInputElement).blur()"
      @keydown.esc.stop.prevent="emit('cancel')"
    />
    <AppButton
      variant="plain"
      v-else
      type="button"
      class="min-w-0 truncate px-3 py-2 font-mono text-xs hover:text-white"
      :aria-pressed="selected"
      :title="file"
      @click="emit('select')"
    >
      {{ file || $t('scriptFiles.fileName') }}
    </AppButton>
    <template v-if="selected && !locked">
      <AppButton
        variant="plain"
        v-if="!renaming"
        type="button"
        class="rounded px-1.5 hover:bg-white/10"
        :aria-label="$t('scriptFiles.rename')"
        :title="$t('scriptFiles.rename')"
        @click="emit('rename')"
      >
        ✎
      </AppButton>
      <AppButton
        variant="plain"
        v-if="removable"
        type="button"
        class="mr-1 rounded px-1.5 hover:bg-white/10"
        :aria-label="$t('scriptFiles.remove')"
        :title="$t('scriptFiles.remove')"
        @mousedown="renaming && $event.preventDefault()"
        @click="emit('remove')"
      >
        ×
      </AppButton>
    </template>
  </div>
</template>
