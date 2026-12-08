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
const { t } = useI18n()
const formatTarget = useTemplateRef<HTMLElement>('formatTarget')
const selected = ref(0)
const activeFile = computed(() => files.value[selected.value - 1])
const mainLabel = computed(() => t('scriptFiles.main'))

function addFile() {
  const extension = props.runtime === 'python' ? 'py' : props.runtime === 'node' ? 'mjs' : 'js'
  const names = new Set(files.value.map(file => file.name.toLowerCase()))
  let number = 1
  while (names.has(`helper${number}.${extension}`)) number++
  const updated = [...files.value, { name: `helper${number}.${extension}`, code: '' }]
  files.value = updated
  selected.value = updated.length
}

function editFile(patch: Partial<HelperFile>) {
  files.value = files.value.map((file, index) => index === selected.value - 1 ? { ...file, ...patch } : file)
}

function removeFile() {
  const index = selected.value - 1
  selected.value--
  files.value = files.value.filter((_, position) => position !== index)
}
</script>

<template>
  <div class="grid min-w-0 gap-3">
    <EditorFileTabs v-model="selected" :files="[mainLabel, ...files.map(file => file.name)]" :locked="[0]" :limit="11"
      @add="addFile" @rename="editFile({ name: $event })" @remove="removeFile">
      <template #actions><div ref="formatTarget" class="ml-auto empty:hidden" /></template>
    </EditorFileTabs>
    <template v-if="activeFile">
      <p class="text-xs text-slate-400">{{ $t('scriptFiles.' + runtime) }}</p>
      <JsCodeEditor :key="selected" :label="$t('scriptFiles.code')" :language="language" :runtime="runtime"
        :model-value="activeFile.code" :max-length="maxLength" :rows="rows" :format-target="formatTarget"
        @update:model-value="editFile({ code: $event })" />
    </template>
    <JsCodeEditor v-else v-model="main" :label="mainLabel" :language="language" :runtime="runtime"
      :max-length="maxLength" :rows="rows" :format-target="formatTarget" />
  </div>
</template>
