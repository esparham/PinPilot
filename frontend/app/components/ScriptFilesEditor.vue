<script setup lang="ts">
type HelperFile = { name: string; code: string }

const props = defineProps<{
  runtime: string
  language: 'javascript' | 'python'
  maxLength?: number
  rows?: number
}>()
const main = defineModel<string>({ required: true })
const files = defineModel<HelperFile[]>('files', { required: true })
const selected = ref(-1)
const activeFile = computed(() => files.value[selected.value])
const renaming = ref(false)
const filename = useTemplateRef<HTMLInputElement[]>('filename')

function addFile() {
  const extension = props.runtime === 'python' ? 'py' : props.runtime === 'node' ? 'mjs' : 'js'
  const names = new Set(files.value.map(file => file.name.toLowerCase()))
  let number = 1
  while (names.has(`helper${number}.${extension}`)) number++
  selected.value = files.value.length
  files.value = [...files.value, { name: `helper${number}.${extension}`, code: '' }]
  void renameFile()
}

async function renameFile() {
  renaming.value = true
  await nextTick()
  filename.value?.[0]?.focus()
  filename.value?.[0]?.select()
}

function finishRename(input: HTMLInputElement) {
  if (!renaming.value) return
  const name = input.value.trim()
  if (name) editFile({ name })
  renaming.value = false
}

function editFile(patch: Partial<HelperFile>) {
  files.value = files.value.map((file, index) => index === selected.value ? { ...file, ...patch } : file)
}

function removeFile() {
  const index = selected.value
  renaming.value = false
  selected.value = index - 1
  files.value = files.value.filter((_, position) => position !== index)
}
</script>

<template>
  <div class="grid min-w-0 gap-3">
    <div role="group" :aria-label="$t('scriptFiles.title')" class="flex flex-wrap items-center gap-x-1 border-b border-white/10">
      <button type="button" class="rounded-t-md border-b-2 px-3 py-2 text-xs" :aria-pressed="!activeFile"
        :class="activeFile ? 'border-transparent text-slate-400 hover:text-white' : 'border-emerald-300 bg-emerald-300/10 text-emerald-200'"
        @click="selected = -1">
        {{ $t('scriptFiles.main') }}
      </button>
      <div v-for="(file, index) in files" :key="index"
        class="flex max-w-full items-center rounded-t-md border-b-2"
        :class="selected === index ? 'border-emerald-300 bg-emerald-300/10 text-emerald-200' : 'border-transparent text-slate-400'">
        <input v-if="selected === index && renaming" ref="filename" class="mx-2 w-32 min-w-0 rounded bg-well px-1 font-mono text-xs"
          :value="file.name" maxlength="100" :aria-label="$t('scriptFiles.fileName')"
          @blur="finishRename($event.target as HTMLInputElement)"
          @keydown.enter.prevent="($event.target as HTMLInputElement).blur()"
          @keydown.esc.stop.prevent="renaming = false">
        <button v-else type="button" class="min-w-0 truncate px-3 py-2 font-mono text-xs hover:text-white"
          :aria-pressed="selected === index" :title="file.name" @click="selected = index">
          {{ file.name || $t('scriptFiles.fileName') }}
        </button>
        <template v-if="selected === index">
          <button v-if="!renaming" type="button" class="rounded px-1.5 hover:bg-white/10"
            :aria-label="$t('scriptFiles.rename')" :title="$t('scriptFiles.rename')" @click="renameFile">✎</button>
          <button type="button" class="mr-1 rounded px-1.5 hover:bg-white/10"
            :aria-label="$t('scriptFiles.remove')" :title="$t('scriptFiles.remove')"
            @mousedown="renaming && $event.preventDefault()" @click="removeFile">×</button>
        </template>
      </div>
      <button type="button" class="rounded-md px-3 py-1 text-base text-slate-300 hover:bg-white/10 disabled:opacity-40" :disabled="files.length >= 10"
        :aria-label="$t('scriptFiles.add')" :title="$t('scriptFiles.add')" @click="addFile">+</button>
    </div>
    <template v-if="activeFile">
      <p class="text-xs text-slate-400">{{ $t('scriptFiles.' + runtime) }}</p>
      <JsCodeEditor :key="selected" :label="$t('scriptFiles.code')" :language="language"
        :model-value="activeFile.code" :max-length="maxLength" :rows="rows"
        @update:model-value="editFile({ code: $event })" />
    </template>
    <JsCodeEditor v-else v-model="main" :label="$t('scriptFiles.main')" :language="language"
      :max-length="maxLength" :rows="rows" />
  </div>
</template>
