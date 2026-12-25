<script setup lang="ts">
import { formatCode as formatSource } from '../../utils/formatCode';
import { basicSetup } from 'codemirror';
import {
  completeFromList,
  ifNotIn,
  type CompletionSource,
} from '@codemirror/autocomplete';
import { indentWithTab } from '@codemirror/commands';
import { css } from '@codemirror/lang-css';
import { html } from '@codemirror/lang-html';
import {
  HighlightStyle,
  indentUnit,
  language,
  matchBrackets,
  syntaxHighlighting,
  syntaxTree,
} from '@codemirror/language';
import { javascript, javascriptLanguage } from '@codemirror/lang-javascript';
import { json, jsonLanguage } from '@codemirror/lang-json';
import { python } from '@codemirror/lang-python';
import { vue } from '@codemirror/lang-vue';
import {
  Annotation,
  Compartment,
  EditorState,
  Transaction,
} from '@codemirror/state';
import { Decoration, EditorView, keymap, placeholder } from '@codemirror/view';
import { tags } from '@lezer/highlight';

const { t } = useI18n();
const props = withDefaults(
  defineProps<{
    label: string;
    placeholder?: string;
    describedBy?: string;
    maxLength?: number;
    rows?: number;
    language?:
      | 'javascript'
      | 'typescript'
      | 'html'
      | 'css'
      | 'vue'
      | 'python'
      | 'json'
      | 'text';
    runtime?: string;
    complete?: CompletionSource;
  }>(),
  { language: 'javascript' },
);
const code = defineModel<string>({ required: true });
const host = useTemplateRef<HTMLElement>('host');
const formatting = ref(false);
const formatError = ref('');
const formatLabels: Partial<Record<typeof props.language, string>> = {
  javascript: 'formatJavascript',
  typescript: 'formatTypescript',
  python: 'formatPython',
  json: 'formatJson',
};
const canFormat = computed(() => !!formatLabels[props.language]);
const formatLabel = computed(() =>
  t(formatting.value ? 'formatting' : (formatLabels[props.language] ?? '')),
);
const lineCount = computed(() => code.value.split(/\r\n?|\n/).length);
const configuration = new Compartment();
const external = Annotation.define<boolean>();
let view: EditorView | undefined;

const highlighting = HighlightStyle.define([
  { tag: [tags.keyword, tags.atom], color: 'var(--color-violet-300)' },
  { tag: [tags.string, tags.regexp], color: 'var(--syntax-string)' },
  { tag: [tags.number, tags.bool, tags.null], color: 'var(--syntax-number)' },
  { tag: tags.comment, color: 'var(--syntax-comment)' },
  {
    tag: [tags.propertyName, tags.attributeName],
    color: 'var(--color-amber-300)',
  },
  { tag: [tags.tagName, tags.typeName], color: 'var(--color-sky-300)' },
  {
    tag: [tags.function(tags.variableName), tags.definition(tags.className)],
    color: 'var(--color-sky-300)',
  },
]);

const matchingBracketMark = Decoration.mark({ class: 'cm-matchingBracket' });

function selectedBracket(state: EditorState) {
  const { from, to } = state.selection.main;
  if (to - from !== 1) return '';
  const character = state.sliceDoc(from, to);
  return '()[]{}'.includes(character) ? character : '';
}

const selectedBracketMatching = [
  EditorView.decorations.compute(['doc', 'selection', language], (state) => {
    const bracket = selectedBracket(state);
    if (!bracket) return Decoration.none;
    const { from, to } = state.selection.main;
    const match = '([{'.includes(bracket)
      ? matchBrackets(state, from, 1)
      : matchBrackets(state, to, -1);
    return match?.matched && match.end
      ? Decoration.set(
          [
            matchingBracketMark.range(from, to),
            matchingBracketMark.range(match.end.from, match.end.to),
          ],
          true,
        )
      : Decoration.none;
  }),
  EditorView.editorAttributes.compute(['doc', 'selection'], (state) =>
    selectedBracket(state) ? { class: 'cm-bracketSelected' } : {},
  ),
  EditorView.theme({
    '&.cm-bracketSelected .cm-selectionMatch': {
      backgroundColor: 'transparent',
    },
  }),
];

const scriptSuggestions = {
  quickjs: [
    'JSON',
    'Math',
    'Object',
    'Array',
    'Number',
    'String',
    'Date',
    'Map',
    'Set',
  ],
  node: [
    'JSON',
    'Math',
    'Object',
    'Array',
    'console',
    'require',
    'process',
    'Buffer',
    'URL',
    'URLSearchParams',
    'setTimeout',
  ],
};
const completeScript: CompletionSource = (context) => {
  const names =
    scriptSuggestions[props.runtime as keyof typeof scriptSuggestions];
  const from = context.matchBefore(/[\w$]*/)?.from ?? context.pos;
  if (!names || context.state.sliceDoc(Math.max(0, from - 1), from) === '.')
    return null;
  return completeFromList(names.map((label) => ({ label, type: 'variable' })))(
    context,
  );
};

const complete: CompletionSource = (context) =>
  props.complete?.(context) ?? null;
const jsonValues = completeFromList(
  ['true', 'false', 'null'].map((label) => ({ label, type: 'keyword' })),
);
const completeJsonValue: CompletionSource = (context) => {
  const node = syntaxTree(context.state).resolveInner(context.pos, -1);
  const container =
    node.type.isError || ['[', ',', ':'].includes(node.name)
      ? node.parent
      : node;
  if (!container || !['JsonText', 'Property', 'Array'].includes(container.name))
    return null;

  const result = jsonValues(context);
  if (!result) return null;
  const before = context.state.sliceDoc(container.from, result.from).trimEnd();
  return !before ||
    ['[', ',', ':'].some((separator) => before.endsWith(separator))
    ? result
    : null;
};

function extensions() {
  const attributes: Record<string, string> = {
    'aria-label': props.label,
    spellcheck: 'false',
    autocapitalize: 'off',
    autocomplete: 'off',
  };
  if (props.describedBy) attributes['aria-describedby'] = props.describedBy;
  const support = {
    javascript,
    typescript: () => javascript({ typescript: true }),
    html,
    css,
    vue,
    python,
    json,
    text: () => [],
  }[props.language];
  return [
    support(),
    indentUnit.of(props.language === 'python' ? '    ' : '  '),
    EditorView.contentAttributes.of(attributes),
    props.placeholder ? placeholder(props.placeholder) : [],
  ];
}

onMounted(() => {
  view = new EditorView({
    parent: host.value!,
    state: EditorState.create({
      doc: code.value,
      extensions: [
        basicSetup,
        selectedBracketMatching,
        keymap.of([indentWithTab]),
        syntaxHighlighting(highlighting),
        configuration.of(extensions()),
        EditorState.languageData.of(() => [{ autocomplete: complete }]),
        javascriptLanguage.data.of({
          autocomplete: ifNotIn(
            [
              'String',
              'TemplateString',
              'LineComment',
              'BlockComment',
              'RegExp',
            ],
            completeScript,
          ),
        }),
        jsonLanguage.data.of({ autocomplete: completeJsonValue }),
        EditorState.transactionFilter.of((transaction) => {
          const limit = props.maxLength;
          if (
            !limit ||
            !transaction.docChanged ||
            transaction.annotation(external)
          )
            return transaction;
          return transaction.newDoc.length <=
            Math.max(limit, transaction.startState.doc.length)
            ? transaction
            : [];
        }),
        EditorView.updateListener.of((update) => {
          if (
            update.docChanged &&
            update.transactions.some(
              (transaction) => !transaction.annotation(external),
            )
          ) {
            code.value = update.state.doc.toString();
          }
        }),
      ],
    }),
  });
});
onBeforeUnmount(() => {
  view?.destroy();
  view = undefined;
});

watch(
  () => [props.language, props.label, props.describedBy, props.placeholder],
  () => {
    view?.dispatch({ effects: configuration.reconfigure(extensions()) });
  },
);

watch(code, (value) => {
  formatError.value = '';
  if (!view) return;
  const current = view.state.doc.toString();
  const next = value.replace(/\r\n?/g, '\n');
  if (next === current) return;
  view.dispatch({
    changes: { from: 0, to: current.length, insert: next },
    annotations: [external.of(true), Transaction.addToHistory.of(false)],
  });
});

function goToLine(number: number) {
  if (!view) return;
  const line = view.state.doc.line(
    Math.min(Math.max(1, number), view.state.doc.lines),
  );
  view.dispatch({
    selection: { anchor: line.from, head: line.to },
    effects: EditorView.scrollIntoView(line.from, { y: 'center' }),
  });
  view.focus();
}

defineExpose({ focus: () => view?.focus(), goToLine });

async function formatCode() {
  const source = code.value;
  const language = props.language;
  formatting.value = true;
  formatError.value = '';
  try {
    const formatted = await formatSource(source, language);
    if (props.maxLength && formatted.length > props.maxLength) {
      throw new Error(
        t('formattedCodeExceedsValueCharacters', [props.maxLength]),
      );
    }
    if (
      view &&
      props.language === language &&
      code.value === source &&
      formatted !== source
    ) {
      view.dispatch({
        changes: { from: 0, to: view.state.doc.length, insert: formatted },
        userEvent: 'input.format',
      });
    }
  } catch (error) {
    if (props.language === language && code.value === source) {
      formatError.value =
        error instanceof Error ? error.message : t('couldNotFormatCode');
    }
  } finally {
    formatting.value = false;
  }
}
</script>

<template>
  <div class="space-y-2">
    <div
      v-if="$slots.actions"
      class="empty:hidden flex flex-wrap items-center justify-end gap-3"
    >
      <slot name="actions" />
    </div>
    <div class="@container">
      <div
        class="grid min-w-0 items-start gap-3"
        :class="{
          '@min-[42rem]:grid-cols-[minmax(0,7fr)_minmax(0,3fr)]':
            $slots.feedback,
        }"
      >
        <div class="min-w-0 space-y-2">
          <div class="relative">
            <div
              ref="host"
              class="js-editor"
              :class="{ 'pr-10': canFormat }"
              :style="{ '--js-rows': rows ?? 10 }"
            />
            <AppButton
              variant="plain"
              v-if="canFormat"
              type="button"
              class="absolute right-1 top-1 inline-grid size-8 place-items-center rounded-md text-[var(--field-ink)] hover:bg-white/10 disabled:opacity-40"
              :aria-label="formatLabel"
              :title="formatLabel"
              :disabled="formatting || !code.trim()"
              @click="formatCode"
            >
              <svg
                aria-hidden="true"
                class="size-4"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.75"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <path d="M4 5h16M9 10h11M9 15h11M4 20h16M4 10l2 2.5L4 15" />
              </svg>
            </AppButton>
          </div>
          <AppText variant="plain" class="text-[10px] text-slate-600">
            {{ $t('codeEditorShortcuts') }} {{ $t('lineCount', lineCount) }}
          </AppText>
          <AppText
            variant="plain"
            v-if="formatError"
            role="status"
            class="break-words text-xs text-rose-300"
          >
            {{ formatError }}
          </AppText>
        </div>
        <div v-if="$slots.feedback" class="min-w-0">
          <slot name="feedback" />
        </div>
      </div>
    </div>
  </div>
</template>
