<script setup lang="ts">
import {
  onMounted,
  onBeforeUnmount,
  ref,
  watch,
  getCurrentInstance,
} from 'vue';
import { minimalSetup } from 'codemirror';
import { HighlightStyle, syntaxHighlighting } from '@codemirror/language';
import { tags } from '@lezer/highlight';
import { Compartment, Transaction } from '@codemirror/state';
import { EditorView } from '@codemirror/view';
import { javascript } from '@codemirror/lang-javascript';
import AppButton from './AppButton.vue';
import { python } from '@codemirror/lang-python';

const props = withDefaults(
  defineProps<{
    label: string;
    language?: 'javascript' | 'python';
    formatLabel?: string;
  }>(),
  {
    language: 'javascript',
  },
);
const code = defineModel<string>({ default: '' });
const translate = getCurrentInstance()?.appContext.config.globalProperties.$t;
const formatting = ref(false);
const formatError = ref('');
async function format() {
  const source = code.value;
  const language = props.language;
  formatting.value = true;
  formatError.value = '';
  try {
    const { formatCode } = await import('../../utils/formatCode');
    const result = await formatCode(source, language);
    if (view && code.value === source && props.language === language) {
      view.dispatch({
        changes: { from: 0, to: view.state.doc.length, insert: result },
        userEvent: 'input.format',
      });
    }
  } catch (error) {
    if (props.language === language && code.value === source)
      formatError.value =
        error instanceof Error ? error.message : String(error);
  } finally {
    formatting.value = false;
  }
}
defineExpose({ focus: () => view?.focus() });
const host = ref<HTMLElement | null>(null);
const highlighting = HighlightStyle.define([
  { tag: [tags.keyword, tags.atom], color: 'var(--app-accent)' },
  {
    tag: [tags.string, tags.regexp],
    color: 'var(--syntax-string, var(--field-ink))',
  },
  {
    tag: [tags.number, tags.bool, tags.null],
    color: 'var(--syntax-number, var(--app-accent))',
  },
  { tag: tags.comment, color: 'var(--syntax-comment, var(--field-label))' },
  { tag: [tags.propertyName, tags.attributeName], color: 'var(--field-ink)' },
]);
const configuration = new Compartment();
let view: EditorView | undefined;

function extensions() {
  return [
    props.language === 'python' ? python() : javascript(),
    EditorView.contentAttributes.of({
      'aria-label': props.label,
      spellcheck: 'false',
    }),
  ];
}

onMounted(() => {
  view = new EditorView({
    parent: host.value!,
    doc: code.value,
    extensions: [
      minimalSetup,
      syntaxHighlighting(highlighting),
      configuration.of(extensions()),
      EditorView.updateListener.of((update) => {
        if (update.docChanged) {
          const value = update.state.doc.toString();
          if (value !== code.value.replace(/\r\n?/g, '\n')) code.value = value;
        }
      }),
    ],
  });
});
watch(
  () => [props.language, props.label],
  () => {
    view?.dispatch({ effects: configuration.reconfigure(extensions()) });
  },
);
watch(code, (value) => {
  formatError.value = '';
  if (!view) return;
  const next = value.replace(/\r\n?/g, '\n');
  if (next === view.state.doc.toString()) return;
  view.dispatch({
    changes: { from: 0, to: view.state.doc.length, insert: next },
    annotations: Transaction.addToHistory.of(false),
  });
});
onBeforeUnmount(() => {
  view?.destroy();
  view = undefined;
});
</script>

<template>
  <div class="app-code-editor">
    <div class="app-code-toolbar">
      <span>{{ label }}</span>
      <AppButton
        variant="ghost"
        :disabled="formatting || !code.trim()"
        @click="format"
      >
        {{
          formatLabel ??
          translate?.(
            formatting
              ? 'formatting'
              : language === 'python'
                ? 'formatPython'
                : 'formatJavascript',
          ) ??
          (formatting ? 'Formatting…' : 'Format')
        }}
      </AppButton>
    </div>
    <div ref="host" />
    <p v-if="formatError" role="status" class="app-code-error">
      {{ formatError }}
    </p>
  </div>
</template>
