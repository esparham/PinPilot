<script setup lang="ts">
const props = withDefaults(defineProps<{
  files: string[]
  limit: number
  locked?: number[]
  nonRemovable?: number[]
  maxLength?: number
}>(), { locked: () => [], nonRemovable: () => [], maxLength: 100 })
const selected = defineModel<number>({ required: true })
const emit = defineEmits<{ add: []; rename: [name: string]; remove: [] }>()
const renaming = ref(false)
const filename = useTemplateRef<Pick<HTMLInputElement, 'focus' | 'select'>[]>('filename')

watch(selected, () => { renaming.value = false })

async function rename() {
  await nextTick()
  renaming.value = true
  await nextTick()
  filename.value?.[0]?.focus()
  filename.value?.[0]?.select()
}

function finishRename(input: HTMLInputElement) {
  if (!renaming.value) return
  const name = input.value.trim()
  if (name && name !== props.files[selected.value]) emit('rename', name)
  renaming.value = false
}
</script>

<template>
  <div role="group" :aria-label="$t('scriptFiles.title')" class="flex flex-wrap items-center gap-x-1 border-b border-white/10">
    <div v-for="(file, index) in files" :key="index"
      class="flex max-w-full items-center rounded-t-md border-b-2"
      :class="selected === index ? 'border-emerald-300 bg-emerald-300/10 text-emerald-200' : 'border-transparent text-slate-400'">
      <AppInput variant="plain" v-if="selected === index && renaming && !locked.includes(index)" ref="filename"
        class="mx-2 w-32 min-w-0 rounded bg-well px-1 font-mono text-xs"
        :value="file" :maxlength="maxLength" :aria-label="$t('scriptFiles.fileName')"
        @blur="finishRename($event.target as HTMLInputElement)"
        @keydown.enter.prevent="($event.target as HTMLInputElement).blur()"
        @keydown.esc.stop.prevent="renaming = false" />
      <AppButton variant="plain" v-else type="button" class="min-w-0 truncate px-3 py-2 font-mono text-xs hover:text-white"
        :aria-pressed="selected === index" :title="file" @click="selected = index">
        {{ file || $t('scriptFiles.fileName') }}
      </AppButton>
      <template v-if="selected === index && !locked.includes(index)">
        <AppButton variant="plain" v-if="!renaming" type="button" class="rounded px-1.5 hover:bg-white/10"
          :aria-label="$t('scriptFiles.rename')" :title="$t('scriptFiles.rename')" @click="rename">✎</AppButton>
        <AppButton variant="plain" v-if="!nonRemovable.includes(index)" type="button" class="mr-1 rounded px-1.5 hover:bg-white/10"
          :aria-label="$t('scriptFiles.remove')" :title="$t('scriptFiles.remove')"
          @mousedown="renaming && $event.preventDefault()" @click="renaming = false; emit('remove')">×</AppButton>
      </template>
    </div>
    <AppButton variant="plain" type="button" class="rounded-md px-3 py-1 text-base text-slate-300 hover:bg-white/10 disabled:opacity-40"
      :disabled="files.length >= limit" :aria-label="$t('scriptFiles.add')" :title="$t('scriptFiles.add')"
      @click="emit('add'); rename()">+</AppButton>
  </div>
</template>
