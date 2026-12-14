<script setup lang="ts">
import type { HardwareInterface } from '~/composables/usePinpilot'
import { snippetCompletion, type CompletionSource } from '@codemirror/autocomplete'
import { isPythonBindings, isPythonIdentifier, pluginTemplate, pythonBindings, pythonBindingsFile, updatePythonBindings, type PluginDraft, type PluginDraftFile } from '~/utils/pluginDevelopment'

import { pluginPanelTemplate } from '~/utils/pluginPanelTemplate'
import { pluginPanelPreview } from '~/utils/pluginPanelPreview'

type Issue = { message: string; file?: string; line?: number }
type TestResult = { inputs: unknown; result: unknown; state: unknown; events: unknown[]; logs: string; error: string | null }
type Device = {
  kind: string; name: string; category?: string; panels?: Record<string, string>; pin_roles?: string[]; hardware_interface?: HardwareInterface
  options?: { name: string }[]; outputs?: { name: string }[]
  actions?: { name: string; label?: string }[]; events?: { name: string }[]
}

const { t } = useI18n()
const { ask } = useAppConfirm()
const store = usePinpilot()
const drafts = ref<PluginDraft[]>([])
const pendingDraft = useState<PluginDraft | null>('pending-plugin-draft', () => null)
const selected = ref('')
const draft = computed(() => drafts.value.find(item => item.id === selected.value))
const file = ref('plugin.json')
const issue = ref<Issue>()
const storageError = ref(false)
const status = ref('')
const busy = ref(false)
const editor = ref<{ goToLine: (line: number) => void }>()
const kind = ref('')
type PanelMode = 'setup' | 'live' | 'source'
const panelMode = ref<PanelMode>('live')
const panelFramework = ref('vue')
const previewOpen = ref(false)
const preview = shallowRef<{ srcdoc: string; options: Record<string, unknown>; kind: string; mode: PanelMode }>()
const previewError = ref('')
const previewVersion = ref(0)
const operation = ref('action')
const capability = ref('')
const action = ref('')
const resolved = ref<Device>()
const previous = ref('')
const pins = ref('')
const options = ref('{}')
const parameters = ref('{}')
const test = ref<TestResult>()
const buttonClass = 'rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm font-medium hover:bg-white/10 disabled:opacity-40'
const primaryClass = 'rounded-lg bg-emerald-300 px-3 py-2 text-sm font-semibold text-slate-950 hover:bg-emerald-200 disabled:opacity-40'
const storageKey = computed(() => store.user ? `pinpilot.plugin-drafts.${store.user.id}` : '')
const metadataFields = [
  { key: 'author', label: 'author' },
  { key: 'author_url', label: 'authorPage' },
  { key: 'repository_url', label: 'repository' },
] as const

function readManifest(files: Record<string, PluginDraftFile>) {
  const content = files['plugin.json']
  if (typeof content !== 'string') return null
  try {
    const value = JSON.parse(content)
    if (value && typeof value === 'object' && !Array.isArray(value)) return value
  } catch {}
  return null
}

const manifest = computed(() => draft.value && readManifest(draft.value.files))
const overwritesOriginal = computed(() => !!draft.value?.originalPluginId && manifest.value?.plugin_id === draft.value.originalPluginId)
const devices = computed<Device[]>(() => Array.isArray(manifest.value?.devices)
  ? manifest.value.devices.filter((item: Device) => typeof item?.kind === 'string') : [])
const device = computed(() => devices.value.find(item => item.kind === kind.value))
const panelModes = computed<PanelMode[]>(() => device.value?.category === 'source' ? ['live', 'setup', 'source'] : ['live', 'setup'])
const panelPath = computed(() => {
  const path = device.value?.panels?.[panelMode.value]
  return typeof path === 'string' && path ? 'web/' + path : ''
})
const panelHtml = computed(() => panelPath.value && draft.value?.files[panelPath.value])
const interfaceCapabilities = computed(() => {
  const endpoints = device.value?.hardware_interface?.endpoints
  return Array.isArray(endpoints) ? [...new Set(endpoints.flatMap(endpoint =>
    Array.isArray(endpoint?.capabilities) ? endpoint.capabilities.filter(value => typeof value === 'string') : []))] : []
})
const actions = computed(() => {
  const items = resolved.value?.actions ?? device.value?.actions ?? []
  return Array.isArray(items) ? items.filter(item => typeof item?.name === 'string') : []
})
const fileNames = computed(() => ['plugin.json', ...Object.keys(draft.value?.files || {}).filter(name => name !== 'plugin.json')])
const entryFile = computed(() => {
  const entry = manifest.value?.entry
  return typeof entry === 'string' ? entry.split('/').filter(part => part && part !== '.').join('/') : 'plugin.py'
})
const fileIndex = computed({
  get: () => fileNames.value.indexOf(file.value),
  set: (index: number) => { file.value = fileNames.value[index] || 'plugin.json' },
})
const activeFile = computed(() => draft.value?.files[file.value])
const isBinaryFile = computed(() => !!activeFile.value && typeof activeFile.value !== 'string')
const expectedBindings = computed(() => pythonBindings(manifest.value))
const source = computed({
  get: () => typeof activeFile.value === 'string' ? activeFile.value : '',
  set: (value: string) => {
    if (draft.value) draft.value.files[file.value] = value
  },
})

onMounted(() => watch(storageKey, (key) => {
  drafts.value = []
  selected.value = ''
  if (!key) return
  try {
    const saved = JSON.parse(localStorage.getItem(key) || '[]')
    if (Array.isArray(saved)) drafts.value = saved
    selected.value = drafts.value[0]?.id || ''
  } catch { storageError.value = true }
  if (pendingDraft.value) {
    drafts.value.unshift(pendingDraft.value)
    selected.value = pendingDraft.value.id
    pendingDraft.value = null
  }
}, { immediate: true }))

watch(drafts, (value) => {
  if (!storageKey.value) return
  try {
    localStorage.setItem(storageKey.value, JSON.stringify(value))
    storageError.value = false
  } catch { storageError.value = true }
}, { deep: true })

watch(selected, () => {
  previewOpen.value = false
  file.value = 'plugin.json'
  issue.value = undefined
  status.value = ''
  options.value = parameters.value = '{}'
  pins.value = ''
  operation.value = devices.value.some(item => item.hardware_interface) ? 'exchange' : 'action'
  previous.value = ''
})
watch(devices, (items) => {
  if (!items.some(item => item.kind === kind.value)) kind.value = items[0]?.kind || ''
}, { immediate: true })
watch([selected, kind, () => !!device.value?.hardware_interface], () => {
  if (device.value?.hardware_interface) {
    operation.value = 'exchange'
    capability.value = interfaceCapabilities.value[0] || ''
  } else if (operation.value === 'exchange') {
    operation.value = 'action'
  }
})
watch(kind, () => {
  if (!Array.isArray(device.value?.pin_roles) || !device.value.pin_roles.length) pins.value = ''
  else if (device.value.pin_roles.length === 1) pins.value = '17'
})
watch(actions, items => {
  if (!items.some(item => item.name === action.value)) action.value = items[0]?.name || ''
}, { immediate: true })
watch([selected, kind, () => device.value?.category], () => {
  panelMode.value = panelModes.value.find(mode => device.value?.panels?.[mode]) || 'live'
})
watch([drafts, selected, kind, options], () => { resolved.value = undefined }, { deep: true, flush: 'sync' })
watch([drafts, selected, kind, options, operation, capability, action, parameters, pins, previous], () => {
  test.value = undefined
  issue.value = undefined
  status.value = ''
}, { deep: true, flush: 'sync' })

async function importDraft(event: Event) {
  const input = event.target as HTMLInputElement
  const archive = input.files?.[0]
  if (!archive || busy.value) return
  busy.value = true
  try {
    const item = await $fetch<PluginDraft>('/api/plugin-development/import', { method: 'POST', body: archive })
    drafts.value.unshift(item)
    selected.value = item.id
  } catch (error: any) {
    issue.value = { message: error?.data?.detail?.message || t('pluginDevelopment.failed') }
  } finally {
    busy.value = false
    input.value = ''
  }
}

function addDraft(hardware: boolean, hardwareInterface = false) {
  const item = pluginTemplate(hardware)
  if (hardwareInterface) {
    const manifest = readManifest(item.files)!
    manifest.name = 'Example hardware interface'
    manifest.plugin_id = `hardware-interface-${item.id}`
    manifest.devices = [{
      kind: `hardware_interface_${item.id}`, name: manifest.name, category: 'hardware', direction: 'bus',
      hardware_interface: {
        layout: 'block',
        pins: [{ id: 'Q0', label: 'Q0', position: 1, role: 'digital_write' }],
        endpoints: [{ id: 'Q0', pin: 'Q0', capabilities: ['digital_write'] }],
      },
    }]
    item.files['plugin.json'] = JSON.stringify(manifest, null, 2) + '\n'
    delete item.files[pythonBindingsFile]
    delete item.files['requirements.txt']
    item.files[manifest.entry] = `class ExampleInterface:
    def __init__(self):
        self.outputs = {}

    def exchange(self, capability, values):
        if capability != "digital_write" or any(type(value) is not bool for value in values.values()):
            raise ValueError("Expected boolean output values")
        self.outputs.update(values)
        return self.outputs


def open_device(kind, options, context):
    return ExampleInterface()
`
  }
  drafts.value.unshift(item)
  selected.value = item.id
}

async function deleteDraft() {
  const id = selected.value
  if (!await ask({ title: t('pluginDevelopment.deleteDraft'), action: t('pluginDevelopment.deleteDraft') })) return
  drafts.value = drafts.value.filter(item => item.id !== id)
  selected.value = drafts.value[0]?.id || ''
}

function editAttribution(field: typeof metadataFields[number]['key'], event: Event) {
  if (!draft.value || !manifest.value) return
  const value = (event.target as HTMLInputElement).value
  draft.value.files['plugin.json'] = JSON.stringify({ ...manifest.value, [field]: value }, null, 2) + '\n'
}

function addPanel() {
  const files = draft.value?.files
  const metadata = manifest.value
  const target = device.value
  if (!files || !metadata || !target) return
  const mode = panelMode.value
  if (mode === 'source' && target.category !== 'source') return
  const existing = target.panels?.[mode]
  if (existing && Object.hasOwn(files, 'web/' + existing)) {
    file.value = 'web/' + existing
    return
  }
  let name = mode + '-panel'
  const occupied = (path: string) => Object.keys(files).some(key =>
    key === path || key.startsWith(path + '/') || path.startsWith(key + '/'))
  if (Object.hasOwn(files, 'web')) return
  for (let suffix = 2; occupied('web/' + name + '.html') || occupied('web/' + name + '.js'); suffix++) {
    name = mode + '-panel-' + suffix
  }
  const html = name + '.html'
  const js = name + '.js'
  const starter = pluginPanelTemplate(mode, panelFramework.value === 'vue', js)
  files['web/' + html] = starter.html
  files['web/' + js] = starter.js
  files['plugin.json'] = JSON.stringify({
    ...metadata,
    devices: metadata.devices.map((item: Device) => item.kind === target.kind
      ? { ...item, panels: { ...item.panels, [mode]: html } } : item),
  }, null, 2) + '\n'
  file.value = 'web/' + js
}

function addFile() {
  const files = draft.value?.files
  if (!files) return
  let number = 1
  while (Object.hasOwn(files, `helper${number}.py`)) number++
  file.value = `helper${number}.py`
  files[file.value] = ''
}

function renameFile(name: string) {
  const item = draft.value
  const previous = file.value
  if (!item || previous === 'plugin.json') return
  issue.value = undefined
  const metadata = manifest.value
  if (!metadata) {
    issue.value = { message: t('pluginDevelopment.fixManifestBeforeRename'), file: 'plugin.json' }
    return
  }
  const isEntry = previous === entryFile.value
  if (isEntry && !name.endsWith('.py')) {
    issue.value = { message: t('pluginDevelopment.entryNeedsPythonExtension') }
    return
  }
  const files = item.files
  if (name.length > 160 || !name.split('/').every(part =>
    /^[a-zA-Z0-9_.-]+$/.test(part) && !['.', '..', '.venv', '__pycache__'].includes(part))) {
    issue.value = { message: t('pluginDevelopment.invalidFile') }
    return
  }
  if (Object.hasOwn(files, name) || Object.keys(files).some(path => path.startsWith(name + '/') || name.startsWith(path + '/'))) {
    issue.value = { message: t('pluginDevelopment.fileExists') }
    return
  }
  const updated = Object.fromEntries(Object.entries(files).map(([path, content]) => [
    path === previous ? name : path, content,
  ]))
  if (isEntry) updated['plugin.json'] = JSON.stringify({ ...metadata, entry: name }, null, 2) + '\n'
  item.files = updated
  file.value = name
}

async function deleteFile() {
  const item = draft.value
  const name = file.value
  if (!item || name === 'plugin.json' || name === entryFile.value
    || !await ask({ title: t('pluginDevelopment.deleteFile', [name]), action: t('remove') })) return
  delete item.files[name]
  file.value = 'plugin.json'
}

function generateBindings() {
  const files = draft.value?.files
  if (!files) return
  if (!expectedBindings.value) {
    issue.value = { message: t('pluginDevelopment.bindingsManifest'), file: 'plugin.json' }
    return
  }
  if (entryFile.value === pythonBindingsFile
    || Object.keys(files).some(path => path.startsWith(pythonBindingsFile + '/'))
    || (Object.hasOwn(files, pythonBindingsFile) && !isPythonBindings(files[pythonBindingsFile]))) {
    issue.value = { message: t('pluginDevelopment.bindingsConflict', [pythonBindingsFile]) }
    return
  }
  const current = files[pythonBindingsFile]
  const bindings = isPythonBindings(current) ? updatePythonBindings(current, expectedBindings.value) : expectedBindings.value
  if (bindings === null) {
    issue.value = { message: t('pluginDevelopment.bindingsTableMissing'), file: pythonBindingsFile }
    return
  }
  files[pythonBindingsFile] = bindings
  issue.value = undefined
  file.value = pythonBindingsFile
  status.value = t('pluginDevelopment.bindingsGenerated')
}

const complete: CompletionSource = ({ state, pos }) => {
  const line = state.doc.lineAt(pos)
  const beforeCursor = state.sliceDoc(line.from, pos)
  const token = beforeCursor.match(/["']?[\w-]*$/)?.[0] || ''
  const before = beforeCursor.slice(0, beforeCursor.length - token.length)
  const delimiter = /^["']/.test(token) ? token[0] : ''
  if (editorLanguage.value === 'python' && !before.trim() && token.startsWith('pp_')) {
    const snippets = {
      pp_import: 'from plugin_generated import run_action',
      pp_open: 'def open_device(kind, options, context):\n\treturn ${Device}(kind, options, context)',
      pp_action: 'def action_${name}(self, parameters):\n\traise NotImplementedError',
      pp_dispatch: 'def run(self, name, parameters):\n\treturn run_action(self, self.kind, name, parameters)',
      pp_publish: 'self.context.publish(${values})',
      pp_emit: 'self.context.emit("${event}", ${payload})',
      pp_close: 'def close(self):\n\tself.${resource}.close()',
    }
    const declaredActions = device.value?.actions
    const handlerSnippets = (Array.isArray(declaredActions) ? declaredActions : [])
      .filter(item => isPythonIdentifier(item?.name))
      .map(({ name }) => snippetCompletion(
        `def action_${name}(self, parameters):\n\traise NotImplementedError`,
        { label: `pp_action_${name}`, type: 'text' },
      ))
    return {
      from: pos - token.length,
      to: pos + (state.sliceDoc(pos, line.to).match(/^\w*/)?.[0].length || 0),
      options: [
        ...Object.entries(snippets).map(([label, code]) => snippetCompletion(code, { label, type: 'text' })),
        ...handlerSnippets,
      ],
    }
  }
  let values: string[] = []
  let quote = true
  function names(items: unknown) {
    return Array.isArray(items) ? items.flatMap(item => typeof item?.name === 'string' ? [item.name] : []) : []
  }
  if (file.value === 'plugin.json' && /"type":\s*$/.test(before)) {
    values = ['boolean', 'integer', 'number', 'text', 'string', 'array', 'object', 'json', 'secret']
  } else if (file.value === 'plugin.json' && /"category":\s*$/.test(before)) {
    values = ['hardware', 'source']
  } else if (file.value.endsWith('.py')) {
    if (/\boptions\[\s*$/.test(before)) values = names(device.value?.options)
    else if (/context\.emit\(\s*$/.test(before)) values = names(device.value?.events)
    else if (/context\.publish(?:_reading)?\(\{\s*$/.test(before)) values = names(device.value?.outputs)
    else if (/\bname\s*==\s*$/.test(before)) values = names(device.value?.actions)
    else if (/context\.$/.test(before)) {
      values = ['publish', 'publish_reading', 'emit', 'mock', 'pins', 'resources', 'instance_id']
      quote = false
    }
  }
  if (!values.length) return null
  const rest = state.sliceDoc(pos, line.to).match(/^[\w-]*/)?.[0].length || 0
  const closing = delimiter && state.sliceDoc(pos + rest, pos + rest + 1) === delimiter
  const mark = delimiter || '"'
  return {
    from: pos - token.length + delimiter.length,
    to: pos + rest,
    options: [...new Set(values)].map(label => ({
      label,
      type: quote ? 'constant' : 'property',
      apply: quote ? (delimiter ? '' : mark) + label + (closing ? '' : mark) : label,
    })),
  }
}

const editorLanguage = computed(() => {
  const extension = file.value.split('.').at(-1)?.toLowerCase()
  if (extension === 'py') return 'python'
  if (extension === 'json') return 'json'
  if (extension === 'js' || extension === 'mjs' || extension === 'cjs') return 'javascript'
  if (extension === 'ts' || extension === 'mts' || extension === 'cts') return 'typescript'
  if (extension === 'html' || extension === 'htm') return 'html'
  if (extension === 'css' || extension === 'vue') return extension
  return 'text'
})

async function jump(location: { file?: string; line?: number }) {
  if (!location.file || !draft.value || !Object.hasOwn(draft.value.files, location.file)) return
  file.value = location.file
  await nextTick()
  editor.value?.goToLine(location.line || 1)
}

const traceLocations = computed(() => {
  const locations = [...(test.value?.logs || '').matchAll(/File "([^"]+)", line (\d+)/g)]
  return locations.filter((match, index) => draft.value && Object.hasOwn(draft.value.files, match[1])
    && locations.findIndex(item => item[1] === match[1] && item[2] === match[2]) === index)
    .map(match => ({ file: match[1], line: Number(match[2]) }))
})

function jsonObject(source: string) {
  try {
    const result = JSON.parse(source)
    if (result && typeof result === 'object' && !Array.isArray(result)) return result
  } catch {}
  throw new Error(t('pluginDevelopment.invalidFixture'))
}

async function compiledPanel(path: string, files: Record<string, PluginDraftFile>) {
  if (!path.endsWith('.html') || !Object.hasOwn(files, path.replace(/\.html$/, '.panel.ts'))) return
  const { buildPluginPanel } = await import('~/utils/pluginPanelBuild')
  return buildPluginPanel(path, files)
}

watch(
  [() => previewOpen.value ? draft.value?.files : undefined, panelPath, kind, panelMode, options],
  ([files, path, currentKind, mode, fixture], _, onCleanup) => {
    previewError.value = ''
    if (!files || !path || typeof files[path] !== 'string') {
      preview.value = undefined
      return
    }
    let cancelled = false
    const timer = setTimeout(async () => {
      const snapshot = { ...files }
      try {
        Object.assign(snapshot, await compiledPanel(path, snapshot))
        if (cancelled) return
      } catch (error) {
        if (cancelled) return
        preview.value = undefined
        previewError.value = String(error)
        return
      }
      let panelOptions = {}
      try { panelOptions = jsonObject(fixture) } catch {}
      const srcdoc = pluginPanelPreview(snapshot[path] as string, path, snapshot, window.location.origin)
      preview.value = { srcdoc, options: panelOptions, kind: currentKind, mode }
      previewVersion.value++
    }, 250)
    onCleanup(() => {
      cancelled = true
      clearTimeout(timer)
    })
  },
  { deep: true },
)

async function execute(task: 'validate' | 'export' | 'test' | 'install' | 'resolve') {
  if (!draft.value || busy.value) return
  if (overwritesOriginal.value && (task === 'export' || task === 'install')) return
  const files = { ...draft.value.files }
  const bindings = files[pythonBindingsFile]
  if (isPythonBindings(bindings) && updatePythonBindings(bindings, expectedBindings.value ?? '') !== bindings) {
    issue.value = { message: t('pluginDevelopment.bindingsStale'), file: 'plugin.json' }
    return
  }
  const id = manifest.value?.plugin_id
  busy.value = true
  issue.value = undefined
  status.value = ''
  test.value = undefined
  try {
    if (task === 'validate' || task === 'export' || task === 'install') {
      const paths = new Set(devices.value.flatMap(item => Object.values(item.panels ?? {})))
      for (const path of paths) {
        if (typeof path === 'string') Object.assign(files, await compiledPanel('web/' + path, files))
      }
    }
    if (task === 'test') {
      const pinList = pins.value.trim() ? pins.value.split(',').map(pin => pin.trim()) : []
      if (pinList.some(pin => !/^\d+$/.test(pin))) throw new Error(t('pluginDevelopment.invalidPins'))
      test.value = await $fetch<TestResult>('/api/plugin-development/test', {
        method: 'POST', body: {
          files, kind: kind.value, operation: operation.value, action: action.value,
          options: jsonObject(options.value), capability: capability.value,
          parameters: operation.value !== 'open' ? jsonObject(parameters.value) : {},
          pins: pinList.map(Number),
          previous: previous.value.trim() ? jsonObject(previous.value) : null,
        },
      })
    } else if (task === 'resolve') {
      resolved.value = await $fetch<Device>('/api/plugin-development/resolve', {
        method: 'POST', body: { files, kind: kind.value, options: jsonObject(options.value) },
      })
    } else if (task === 'validate') {
      await $fetch('/api/plugin-development/validate', { method: 'POST', body: { files } })
      status.value = t('pluginDevelopment.valid')
    } else {
      const blob = await $fetch<Blob>('/api/plugin-development/export', { method: 'POST', body: { files }, responseType: 'blob' })
      const name = `${id}.pinpilot.zip`
      if (task === 'install') {
        await store.installPackage(new File([blob], name, { type: 'application/zip' }))
        status.value = t('pluginInstalled')
      } else {
        const url = URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = name
        link.click()
        setTimeout(() => URL.revokeObjectURL(url), 1000)
      }
    }
  } catch (error: any) {
    let detail = error?.data?.detail
    if (error?.data instanceof Blob) {
      try { detail = JSON.parse(await error.data.text()).detail } catch {}
    }
    issue.value = detail?.message ? detail : { message: typeof detail === 'string' ? detail : error?.message || t('pluginDevelopment.failed') }
  } finally { busy.value = false }
}
</script>

<template>
  <div class="space-y-5">
    <header class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <NuxtLink to="/plugins" class="text-sm text-emerald-200 hover:underline">{{ $t('plugins') }}</NuxtLink>
        <h2 class="mt-1 text-2xl font-semibold">{{ $t('pluginDevelopment.title') }}</h2>
      </div>
      <div class="flex flex-wrap gap-2">
        <button type="button" :class="primaryClass" :disabled="busy" @click="addDraft(false)">{{ $t('pluginDevelopment.newSource') }}</button>
        <button type="button" :class="buttonClass" :disabled="busy" @click="addDraft(true)">{{ $t('pluginDevelopment.newHardware') }}</button>
        <button type="button" :class="buttonClass" :disabled="busy" @click="addDraft(true, true)">{{ $t('hardwareInterfaceDraft') }}</button>
      </div>
      <label class="field-label">
        {{ $t('importPluginDraft') }}
        <input type="file" accept=".zip" :disabled="busy" @change="importDraft">
      </label>
    </header>
    <p v-if="storageError" role="alert" class="text-sm text-rose-300">{{ $t('pluginDevelopment.storageError') }}</p>
    <p v-if="!draft" class="empty-state">{{ $t('pluginDevelopment.empty') }}</p>
    <fieldset v-else :disabled="busy" class="min-w-0 space-y-4">
      <div class="flex flex-wrap items-end gap-3">
        <div class="field-label min-w-48 flex-1">
          {{ $t('pluginDevelopment.draft') }}
          <AppSelect v-model="selected" :label="$t('pluginDevelopment.draft')"
            :options="drafts.map(item => ({ value: item.id, label: readManifest(item.files)?.name || item.id }))" :disabled="busy" />
        </div>
        <button type="button" :class="buttonClass" @click="deleteDraft">{{ $t('pluginDevelopment.deleteDraft') }}</button>
      </div>
      <div class="grid min-w-0 items-start gap-4 xl:grid-cols-[minmax(0,2fr)_minmax(19rem,1fr)]">
        <section class="panel min-w-0 space-y-4">
          <EditorFileTabs :key="selected" v-model="fileIndex" :files="fileNames" :locked="[0]"
            :non-removable="[fileNames.indexOf(entryFile)]" :limit="128" :max-length="160"
            @add="addFile" @rename="renameFile" @remove="deleteFile" />
          <div v-if="file === 'plugin.json' && manifest" class="grid gap-3 sm:grid-cols-3">
            <label v-for="field in metadataFields" :key="field.key" class="field-label min-w-0">
              {{ $t(`pluginDevelopment.${field.label}`) }}
              <input class="field-control" :type="field.key === 'author' ? 'text' : 'url'"
                :maxlength="field.key === 'author' ? 120 : 2048"
                :value="manifest[field.key] || ''" @change="editAttribution(field.key, $event)">
            </label>
          </div>
          <p v-if="isBinaryFile" class="rounded-lg bg-well p-4 text-sm text-slate-400">{{ $t('pluginDevelopment.binaryFile') }}</p>
          <JsCodeEditor v-else :key="selected + ':' + file" ref="editor" v-model="source" :label="file"
            :language="editorLanguage" :complete="complete" :rows="21" />
          <p v-if="editorLanguage === 'python' && !isBinaryFile" class="text-sm text-slate-400">
            {{ $t(isPythonBindings(activeFile) ? 'pluginDevelopment.bindingsEditable' : 'pluginDevelopment.pythonSnippets') }}
          </p>
          <div class="flex flex-wrap gap-2">
            <button type="button" :class="buttonClass" @click="generateBindings">{{ $t('pluginDevelopment.generateBindings') }}</button>
            <button type="button" :class="buttonClass" @click="execute('validate')">{{ $t('pluginDevelopment.validate') }}</button>
            <button type="button" :class="buttonClass" :disabled="overwritesOriginal" @click="execute('export')">{{ $t('pluginDevelopment.download') }}</button>
            <button type="button" :class="primaryClass" :disabled="overwritesOriginal" @click="execute('install')">{{ $t('installPlugin') }}</button>
          </div>
          <p v-if="overwritesOriginal" role="alert" class="text-sm text-rose-300">{{ $t('pluginDevelopment.originalIdRequired') }}</p>
          <p v-if="status" role="status" class="text-sm text-emerald-200">{{ status }}</p>
          <div v-if="issue" role="alert" class="space-y-1 break-words text-sm text-rose-300">
            <p>{{ issue.message }}</p>
            <button v-if="issue.file" type="button" :class="buttonClass" class="font-mono" @click="jump(issue)">{{ issue.file }}{{ issue.line ? `:${issue.line}` : '' }}</button>
          </div>
        </section>

        <section class="panel min-w-0 space-y-3">
          <div class="field-label">
            {{ $t('componentType') }}
            <AppSelect v-model="kind" :label="$t('componentType')" :disabled="busy"
              :options="devices.map(item => ({ value: item.kind, label: item.name || item.kind }))" />
          </div>
          <div v-if="device" class="grid gap-2 sm:grid-cols-2">
            <AppSelect v-model="panelMode" :label="$t('pluginDevelopment.panelMode')" :disabled="busy"
              :options="panelModes.map(value => ({ value, label: $t('pluginDevelopment.panelModes.' + value) }))" />
            <AppSelect v-model="panelFramework" :label="$t('pluginDevelopment.panelFramework')" :disabled="busy"
              :options="[{ value: 'vue', label: 'Vue' }, { value: 'html', label: 'HTML / JavaScript' }]" />
            <AppButton :disabled="busy || (panelMode === 'source' && device.category !== 'source')" @click="addPanel">
              {{ $t('pluginDevelopment.addPanel') }}
            </AppButton>
            <AppButton v-if="panelPath || previewOpen" :disabled="busy" :aria-expanded="previewOpen" @click="previewOpen = !previewOpen">
              {{ $t(previewOpen ? 'pluginDevelopment.hidePanelPreview' : 'pluginDevelopment.previewPanel') }}
            </AppButton>
          </div>
          <template v-if="previewOpen">
            <p v-if="typeof panelHtml !== 'string' || !panelPath" role="status" class="text-sm text-slate-400">
              {{ $t('pluginDevelopment.previewPanelMissing') }}
            </p>
            <template v-else>
              <p class="text-sm text-slate-400">{{ $t('pluginDevelopment.previewPanelHint') }}</p>
              <p v-if="previewError" role="alert" class="whitespace-pre-wrap text-sm text-red-300">{{ previewError }}</p>
              <PluginPanel v-if="preview" :key="previewVersion" :preview="preview" :kind="preview.kind" :mode="preview.mode" />
            </template>
          </template>
          <h3 class="border-t border-white/10 pt-3 font-semibold">{{ $t('pluginDevelopment.testTitle') }}</h3>
          <p class="text-sm text-slate-400">{{ $t('pluginDevelopment.testHint') }}</p>
          <HardwarePinout v-if="device?.hardware_interface" :name="device.name" :hardware="device.hardware_interface" />
          <label v-if="device?.pin_roles?.length" class="field-label">
            {{ $t('pluginDevelopment.pins') }}
            <input v-model="pins" class="field-control font-mono" placeholder="17, 27">
          </label>
          <label class="field-label">
            {{ $t('pluginDevelopment.options') }}
            <textarea v-model="options" class="field-control font-mono" rows="2" spellcheck="false" />
          </label>
          <div class="field-label">
            {{ $t('pluginDevelopment.operation') }}
            <AppSelect v-model="operation" :label="$t('pluginDevelopment.operation')" :disabled="busy"
              :options="(device?.hardware_interface ? ['open', 'exchange', 'action'] : ['open', 'action']).map(value => ({ value, label: value === 'exchange' ? $t('interfaceExchange') : $t(`pluginDevelopment.${value}`) }))" />
          </div>
          <template v-if="operation === 'exchange'">
            <div class="field-label">
              {{ $t('interfaceCapability') }}
              <AppSelect v-model="capability" :label="$t('interfaceCapability')"
                :options="interfaceCapabilities.map(name => ({ value: name, label: name }))" />
            </div>
            <label class="field-label">{{ $t('pluginDevelopment.parameters') }}
              <textarea v-model="parameters" class="field-control font-mono" rows="2" spellcheck="false" placeholder='{"Q0": true}' />
            </label>
          </template>
          <template v-if="operation === 'action'">
            <div class="field-label">
              {{ $t('pluginDevelopment.action') }}
              <AppSelect v-model="action" :label="$t('pluginDevelopment.action')" :disabled="busy"
                :options="actions.map(item => ({ value: item.name, label: item.label || item.name }))" />
              <button type="button" :class="buttonClass" :disabled="busy || !kind"
                @click="execute('resolve')">{{ $t('resolvePluginActions') }}</button>
            </div>
            <label class="field-label">
              {{ $t('pluginPredecessorSample') }}
              <textarea v-model="previous" class="field-control font-mono" rows="2" spellcheck="false" />
            </label>
            <label class="field-label">
              {{ $t('pluginDevelopment.parameters') }}
              <textarea v-model="parameters" class="field-control font-mono" rows="2" spellcheck="false" />
            </label>
          </template>
          <button type="button" :class="primaryClass"
            :disabled="!kind || (operation === 'action' && !action) || (operation === 'exchange' && !capability)" @click="execute('test')">{{ $t('pluginDevelopment.run') }}</button>
          <p v-if="busy" role="status" class="text-sm text-slate-400">{{ $t('working') }}</p>
          <template v-if="test">
            <p v-if="test.error" role="alert" class="break-words text-sm text-rose-300">{{ test.error }}</p>
            <h4 class="text-sm font-medium">{{ $t('pluginDevelopment.testOutput') }}</h4>
            <pre class="max-h-60 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-well p-3 text-xs">{{ JSON.stringify({ [$t('resolvedInputs')]: test.inputs, [$t('pluginDevelopment.result')]: test.result, [$t('pluginDevelopment.publishedState')]: test.state, [$t('pluginDevelopment.events')]: test.events }, null, 2) }}</pre>
            <h4 class="text-sm font-medium">{{ $t('pluginDevelopment.logs') }}</h4>
            <pre class="max-h-60 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-well p-3 text-xs">{{ test.logs || $t('pluginDevelopment.noLogs') }}</pre>
            <button v-for="location in traceLocations" :key="`${location.file}:${location.line}`" type="button"
              :class="buttonClass" class="mr-2 font-mono text-emerald-200" @click="jump(location)">{{ location.file }}:{{ location.line }}</button>
          </template>
        </section>
      </div>
    </fieldset>
  </div>
</template>
