<script setup lang="ts">
const props = defineProps<{ operation: string }>()
const inputs = defineModel<Record<string, any>>({ required: true })
const failed = ref(false)

async function loadFiles(event: Event) {
  const files = Array.from((event.target as HTMLInputElement).files ?? [])
  inputs.value = {}
  failed.value = false
  if (!files.length) return
  try {
    if (files.reduce((size, file) => size + file.size, 0) > 8900) throw new Error()
    const decoder = new TextDecoder('utf-8', { fatal: true })
    const entries = await Promise.all(files.map(async file => [
      file.webkitRelativePath.split('/').slice(1).join('/'),
      decoder.decode(await file.arrayBuffer()),
    ]))
    inputs.value = { source: props.operation === 'mount' ? JSON.stringify(Object.fromEntries(entries)) : entries[0]![1] }
  } catch {
    failed.value = true
  }
}
</script>

<template>
  <div class="space-y-3">
    <p class="text-sm text-amber-300">{{ $t('picoCommands.warning') }}</p>
    <label v-if="operation === 'run' || operation === 'mount'" class="field-label">
      {{ $t('picoCommands.' + operation) }}
      <input type="file" class="block w-full" :webkitdirectory="operation === 'mount' ? '' : undefined"
        :accept="operation === 'run' ? '.py' : undefined" @change="loadFiles">
    </label>
    <ErrorNotice v-if="failed" :message="$t('picoCommands.invalid')" />
    <label class="field-label">
      {{ operation === 'mount' ? $t('picoCommands.preview') : 'MicroPython' }}
      <textarea v-model="inputs.source" required :rows="operation === 'eval' ? 2 : 6"
        spellcheck="false" class="w-full rounded-lg border border-white/10 bg-transparent p-2 font-mono" />
    </label>
    <label v-if="operation === 'exec'" class="flex items-center gap-2">
      <input v-model="inputs.no_follow" type="checkbox">
      {{ $t('picoCommands.noFollow') }}
    </label>
  </div>
</template>
