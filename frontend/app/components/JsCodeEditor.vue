<script setup lang="ts">
const { t } = useI18n()
const props = defineProps<{ label: string; placeholder?: string; describedBy?: string; maxLength?: number; rows?: number; language?: 'javascript' | 'python' }>()
const code = defineModel<string>({ required: true })
const textarea = ref<HTMLTextAreaElement | null>(null)
const highlightLayer = ref<HTMLElement | null>(null)
const formatting = ref(false)
const formatError = ref('')
const lineCount = computed(() => code.value.split('\n').length)
const isPython = computed(() => props.language === 'python')
const indent = computed(() => isPython.value ? '    ' : '  ')

defineExpose({ focus: () => textarea.value?.focus() })

watch(code, () => { formatError.value = '' })

async function formatCode() {
  const source = code.value
  formatting.value = true
  formatError.value = ''
  try {
    const [{ parse }, { generate }] = await Promise.all([import('@babel/parser'), import('@babel/generator')])
    const formatted = generate(parse(source)).code
    if (props.maxLength && formatted.length > props.maxLength) {
      throw new Error(t('formattedCodeExceedsValueCharacters', [props.maxLength]))
    }
    if (code.value === source) code.value = formatted
  } catch (error) {
    if (code.value === source) formatError.value = error instanceof Error ? error.message : t('couldNotFormatJavascript')
  } finally {
    formatting.value = false
  }
}

/* ---------------------------------------------------------------- highlight */

const KEYWORDS = new Set([
  'function', 'return', 'if', 'else', 'for', 'while', 'do', 'const', 'let', 'var',
  'new', 'typeof', 'instanceof', 'of', 'in', 'true', 'false', 'null', 'undefined',
  'try', 'catch', 'finally', 'throw', 'switch', 'case', 'break', 'continue',
  'async', 'await', 'class', 'this', 'delete', 'void', 'yield',
])
const PYTHON_KEYWORDS = new Set([
  'def', 'return', 'if', 'elif', 'else', 'for', 'while', 'in', 'is', 'not', 'and', 'or',
  'True', 'False', 'None', 'try', 'except', 'finally', 'raise', 'break', 'continue',
  'async', 'await', 'class', 'del', 'yield', 'import', 'from', 'as', 'with', 'lambda',
  'match', 'case', 'pass', 'assert', 'global', 'nonlocal',
])

function escapeHtml(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

function span(kind: string, text: string): string {
  return `<span class="js-${kind}">${escapeHtml(text)}</span>`
}

/**
 * Tokenise source into highlighted HTML.
 *
 * Hand-rolled rather than a highlighter dependency: this needs to colour a few
 * hundred lines of user code, and a scanner this small has no bundle cost and no
 * way to execute anything it reads.
 */
function highlight(source: string, python: boolean): string {
  const keywords = python ? PYTHON_KEYWORDS : KEYWORDS
  let out = ''
  let index = 0
  const length = source.length
  while (index < length) {
    const char = source[index]

    // Comments
    if (python ? char === '#' : source.startsWith('//', index)) {
      let end = source.indexOf('\n', index)
      if (end < 0) end = length
      out += span('comment', source.slice(index, end))
      index = end
      continue
    }
    if (!python && source.startsWith('/*', index)) {
      let end = source.indexOf('*/', index + 2)
      end = end < 0 ? length : end + 2
      out += span('comment', source.slice(index, end))
      index = end
      continue
    }

    // Strings and template literals
    if (char === '"' || char === "'" || (!python && char === '`')) {
      const delimiter = python && source.startsWith(char.repeat(3), index) ? char.repeat(3) : char
      let end = index + delimiter.length
      while (end < length) {
        if (source[end] === '\\') { end += 2; continue }
        if (source.startsWith(delimiter, end)) { end += delimiter.length; break }
        end += 1
      }
      out += span('string', source.slice(index, end))
      index = end
      continue
    }

    // Numbers (not part of an identifier)
    if (/[0-9]/.test(char) && !/[A-Za-z0-9_$]/.test(source[index - 1] || '')) {
      let end = index
      while (end < length && /[0-9._]/.test(source[end])) end += 1
      out += span('number', source.slice(index, end))
      index = end
      continue
    }

    // Identifiers, keywords and calls
    if (/[A-Za-z_$]/.test(char)) {
      let end = index
      while (end < length && /[A-Za-z0-9_$]/.test(source[end])) end += 1
      const word = source.slice(index, end)
      if (keywords.has(word)) out += span('keyword', word)
      else if (source[end] === '(') out += span('call', word)
      else out += escapeHtml(word)
      index = end
      continue
    }

    out += escapeHtml(char)
    index += 1
  }
  return out
}

const highlighted = computed(() => highlight(code.value || '', isPython.value))

/** Keep the highlight layer scrolled with the textarea. */
function syncScroll() {
  if (!textarea.value || !highlightLayer.value) return
  highlightLayer.value.scrollTop = textarea.value.scrollTop
  highlightLayer.value.scrollLeft = textarea.value.scrollLeft
}

/* -------------------------------------------------------------- indentation */

function applyValue(next: string, caret: number) {
  code.value = next
  nextTick(() => {
    if (!textarea.value) return
    textarea.value.selectionStart = textarea.value.selectionEnd = caret
  })
}

function onKeydown(event: KeyboardEvent) {
  const element = event.target as HTMLTextAreaElement
  const value = element.value
  const start = element.selectionStart
  const end = element.selectionEnd
  const spaces = indent.value

  if (event.key === 'Tab') {
    if (event.shiftKey) {
      onOutdent(event)
      return
    }
    event.preventDefault()
    if (start === end) {
      applyValue(value.slice(0, start) + spaces + value.slice(end), start + spaces.length)
      return
    }
    // Indent every line the selection touches.
    const lineStart = value.lastIndexOf('\n', start - 1) + 1
    const block = value.slice(lineStart, end)
    const indented = block.split('\n').map(line => spaces + line).join('\n')
    const next = value.slice(0, lineStart) + indented + value.slice(end)
    code.value = next
    nextTick(() => {
      if (!textarea.value) return
      textarea.value.selectionStart = lineStart
      textarea.value.selectionEnd = end + (indented.length - block.length)
    })
    return
  }

  if (event.key === 'Enter') {
    event.preventDefault()
    const lineStart = value.lastIndexOf('\n', start - 1) + 1
    const currentLine = value.slice(lineStart, start)
    const baseIndent = (currentLine.match(/^[ \t]*/) || [''])[0]
    const trimmed = currentLine.trimEnd()
    const opensBlock = isPython.value ? trimmed.endsWith(':') : /[{([]$/.test(trimmed)
    const closesNext = /^[ \t]*[})\]]/.test(value.slice(start))
    const innerIndent = opensBlock ? baseIndent + spaces : baseIndent

    // Typing Enter between a brace pair puts the closing brace on its own line.
    if (!isPython.value && opensBlock && closesNext) {
      const next = `${value.slice(0, start)}\n${innerIndent}\n${baseIndent}${value.slice(end)}`
      applyValue(next, start + 1 + innerIndent.length)
      return
    }
    applyValue(`${value.slice(0, start)}\n${innerIndent}${value.slice(end)}`, start + 1 + innerIndent.length)
    return
  }
}

function onOutdent(event: KeyboardEvent) {
  event.preventDefault()
  const element = event.target as HTMLTextAreaElement
  const value = element.value
  const start = element.selectionStart
  const lineStart = value.lastIndexOf('\n', start - 1) + 1
  const line = value.slice(lineStart, start)
  const removable = Math.min(line.match(/^ */)?.[0].length ?? 0, indent.value.length)
  if (!removable) return
  const next = value.slice(0, lineStart) + value.slice(lineStart + removable)
  applyValue(next, Math.max(lineStart, start - removable))
}
</script>

<template>
  <div class="space-y-2">
    <div class="flex flex-wrap items-center justify-end gap-3">
      <button v-if="!isPython" type="button" class="secondary" :disabled="formatting || !code.trim()" @click="formatCode">
        {{ formatting ? $t('formatting') : $t('formatJavascript') }}
      </button>
      <slot name="actions" />
    </div>
    <div class="@container">
      <div class="grid min-w-0 items-start gap-3" :class="{ '@min-[42rem]:grid-cols-[minmax(0,7fr)_minmax(0,3fr)]': $slots.feedback }">
        <div class="min-w-0 space-y-2">
          <div class="js-editor" :style="{ '--js-rows': rows ?? 10 }">
            <pre ref="highlightLayer" class="js-editor-highlight" aria-hidden="true"><code v-html="highlighted" /></pre>
            <textarea
              ref="textarea"
              v-model="code"
              :rows="rows ?? 10"
              spellcheck="false"
              autocapitalize="off"
              autocomplete="off"
              class="js-editor-input"
              :aria-label="label"
              :aria-describedby="describedBy"
              :maxlength="maxLength"
              :placeholder="placeholder"
              @keydown="onKeydown"
              @scroll="syncScroll"
            />
          </div>
          <p class="text-[10px] text-slate-600">
            {{ $t('tabIndentsShiftTabOutdentsEnterKeeps') }} {{ $t('lineCount', lineCount) }}
          </p>
          <p v-if="!isPython && formatError" role="status" class="break-words text-xs text-rose-300">{{ formatError }}</p>
        </div>
        <div v-if="$slots.feedback" class="min-w-0">
          <slot name="feedback" />
        </div>
      </div>
    </div>
  </div>
</template>
