<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref, watch } from 'vue'
import { minimalSetup } from 'codemirror'
import { Compartment, Transaction } from '@codemirror/state'
import { EditorView } from '@codemirror/view'
import { javascript } from '@codemirror/lang-javascript'
import { python } from '@codemirror/lang-python'

const props = withDefaults(defineProps<{ label: string; language?: 'javascript' | 'python' }>(), {
  language: 'javascript',
})
const code = defineModel<string>({ required: true })
const host = ref<HTMLElement | null>(null)
const configuration = new Compartment()
let view: EditorView | undefined

function extensions() {
  return [
    props.language === 'python' ? python() : javascript(),
    EditorView.contentAttributes.of({ 'aria-label': props.label, spellcheck: 'false' }),
  ]
}

onMounted(() => {
  view = new EditorView({
    parent: host.value!,
    doc: code.value,
    extensions: [
      minimalSetup,
      configuration.of(extensions()),
      EditorView.updateListener.of(update => {
        if (update.docChanged) {
          const value = update.state.doc.toString()
          if (value !== code.value.replace(/\r\n?/g, '\n')) code.value = value
        }
      }),
    ],
  })
})
watch(() => [props.language, props.label], () => {
  view?.dispatch({ effects: configuration.reconfigure(extensions()) })
})
watch(code, value => {
  if (!view) return
  const next = value.replace(/\r\n?/g, '\n')
  if (next === view.state.doc.toString()) return
  view.dispatch({
    changes: { from: 0, to: view.state.doc.length, insert: next },
    annotations: Transaction.addToHistory.of(false),
  })
})
onBeforeUnmount(() => view?.destroy())
</script>

<template>
  <div ref="host" class="app-code-editor" />
</template>
