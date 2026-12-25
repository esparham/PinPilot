<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    files: string[];
    limit: number;
    locked?: number[];
    nonRemovable?: number[];
    maxLength?: number;
  }>(),
  { locked: () => [], nonRemovable: () => [], maxLength: 100 },
);
const selected = defineModel<number>({ required: true });
const emit = defineEmits<{ add: []; rename: [name: string]; remove: [] }>();
const renaming = ref(false);

watch(selected, () => {
  renaming.value = false;
});

const fileKeys = ref(props.files.map(() => Symbol()));
watch(
  () => [...props.files],
  (files, previous) => {
    const remaining = previous.map((name, index) => ({
      name,
      key: fileKeys.value[index]!,
    }));
    const matched = files.map((name) => {
      const index = remaining.findIndex((file) => file.name === name);
      return index === -1 ? undefined : remaining.splice(index, 1)[0]!.key;
    });
    // Renaming keeps the tab mounted, even though its filename changes.
    fileKeys.value = matched.map(
      (key) =>
        key ??
        (files.length === previous.length
          ? remaining.shift()?.key
          : undefined) ??
        Symbol(),
    );
  },
);

async function rename() {
  await nextTick();
  renaming.value = true;
}

function finishRename(input: HTMLInputElement) {
  if (!renaming.value) return;
  const name = input.value.trim();
  if (name && name !== props.files[selected.value]) emit('rename', name);
  renaming.value = false;
}
</script>

<template>
  <div
    role="group"
    :aria-label="$t('scriptFiles.title')"
    class="flex flex-wrap items-center gap-x-1 border-b border-white/10"
  >
    <EditorFileTab
      v-for="(file, index) in files"
      :key="fileKeys[index]"
      :file="file"
      :selected="selected === index"
      :renaming="renaming"
      :locked="locked.includes(index)"
      :removable="!nonRemovable.includes(index)"
      :max-length="maxLength"
      @select="selected = index"
      @rename="rename"
      @cancel="renaming = false"
      @finish="finishRename"
      @remove="((renaming = false), emit('remove'))"
    />
    <AppButton
      variant="plain"
      type="button"
      class="rounded-md px-3 py-1 text-base text-slate-300 hover:bg-white/10 disabled:opacity-40"
      :disabled="files.length >= limit"
      :aria-label="$t('scriptFiles.add')"
      :title="$t('scriptFiles.add')"
      @click="(emit('add'), rename())"
    >
      +
    </AppButton>
  </div>
</template>
