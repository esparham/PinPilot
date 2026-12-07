<script setup lang="ts">
const { t } = useI18n()
const props = defineProps<{ label: string; placeholder?: string; describedBy?: string; maxLength?: number; rows?: number; language?: 'javascript' | 'python' | 'json' }>()
const emit = defineEmits<{ cursor: [prefix: string] }>()
const code = defineModel<string>({ required: true })
const textarea = ref<HTMLTextAreaElement | null>(null)
const highlightLayer = ref<HTMLElement | null>(null)
const formatting = ref(false)
const formatError = ref('')
const caret = ref<number | null>(null)
const lineCount = computed(() => code.value.split('\n').length)
const isPython = computed(() => props.language === 'python')
const indent = computed(() => isPython.value ? '    ' : '  ')

function reportCursor() {
  const element = textarea.value
  if (!element) return
  const { selectionStart, selectionEnd } = element
  caret.value = selectionStart === selectionEnd ? selectionStart : null
  emit('cursor', element.value.slice(0, selectionStart))
}

function insertCompletion(value: string, replace: number) {
  const element = textarea.value
  if (!element) return
  const start = element.selectionStart - replace
  let end = element.selectionEnd
  if (end === element.selectionStart && replace) {
    const opening = code.value[start]
    const suffix = code.value.slice(end)
    const rest = /^[\w-]*/.exec(suffix)?.[0].length || 0
    end += rest
    if ((opening === '"' || opening === "'") && code.value[end] === opening) end++
  }
  applyValue(code.value.slice(0, start) + value + code.value.slice(end), start + value.length)
  element.focus()
}

function goToLine(line: number) {
  const element = textarea.value
  if (!element) return
  const lines = code.value.split('\n').slice(0, line - 1)
  const start = lines.reduce((length, content) => length + content.length + 1, 0)
  element.focus()
  const end = code.value.indexOf('\n', start)
  element.setSelectionRange(start, end < 0 ? code.value.length : end)
  const lineHeight = parseFloat(getComputedStyle(element).lineHeight)
  element.scrollTop = Math.max(0, (line - 3) * lineHeight)
  syncScroll()
  reportCursor()
}

defineExpose({ focus: () => textarea.value?.focus(), insertCompletion, goToLine })

watch(code, () => { formatError.value = '' })

async function formatCode() {
  const source = code.value
  formatting.value = true
  formatError.value = ''
  try {
    let formatted: string
    if (props.language === 'json') {
      formatted = JSON.stringify(JSON.parse(source), null, 2)
    } else {
      const [{ parse }, { generate }] = await Promise.all([import('@babel/parser'), import('@babel/generator')])
      formatted = generate(parse(source)).code
    }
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

const JAVASCRIPT_KEYWORDS = new Set([
  'function', 'return', 'if', 'else', 'for', 'while', 'do', 'const', 'let', 'var',
  'new', 'typeof', 'instanceof', 'of', 'in',
  'try', 'catch', 'finally', 'throw', 'switch', 'case', 'break', 'continue',
  'async', 'await', 'class', 'this', 'super', 'delete', 'void', 'yield', 'import', 'export', 'from', 'extends', 'default',
])
const PYTHON_KEYWORDS = new Set([
  'def', 'return', 'if', 'elif', 'else', 'for', 'while', 'in', 'is', 'not', 'and', 'or',
  'try', 'except', 'finally', 'raise', 'break', 'continue',
  'async', 'await', 'class', 'del', 'yield', 'import', 'from', 'as', 'with', 'lambda',
  'match', 'case', 'pass', 'assert', 'global', 'nonlocal',
])
const JAVASCRIPT_LITERALS = new Set(['true', 'false', 'null', 'undefined'])
const PYTHON_LITERALS = new Set(['True', 'False', 'None'])
const CLOSING = new Map([[')', '('], [']', '['], ['}', '{']])
const OPENING = new Set(CLOSING.values())
const NUMBER = /(?:0[xX][\da-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?[\d_]+)?)[nj]?/y
const NEXT_COLON = /\s*:/y
const NEXT_CALL = /[ \t]*\(/y
const JAVASCRIPT_REGEX = /\/(?:\\[^\r\n]|\[(?:\\[^\r\n]|[^\]\\\r\n])*\]|[^/\\[\r\n])+\/[a-z]*/iy
const REGEX_START = new Set(['', '(', '[', '{', ':', ',', ';', '=', '!', '?', '&', '|', 'return', 'throw', 'case', 'yield'])

type Bracket = { index: number; char: string; depth: number; partner?: number }

function escapeHtml(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

function span(kind: string, text: string): string {
  return `<span class="js-${kind}">${escapeHtml(text)}</span>`
}

function scan(source: string, language: 'python' | 'javascript' | 'json') {
  const python = language === 'python'
  const keywords = python ? PYTHON_KEYWORDS : JAVASCRIPT_KEYWORDS
  const literals = python ? PYTHON_LITERALS : JAVASCRIPT_LITERALS
  const brackets = new Map<number, Bracket>()
  const stack: Bracket[] = []
  const chunks: (string | Bracket)[] = []
  let previous = ''
  let out = ''
  let index = 0
  const length = source.length
  while (index < length) {
    const char = source[index]

    // Comments
    if (python ? char === '#' : language === 'javascript' && source.startsWith('//', index)) {
      let end = source.indexOf('\n', index)
      if (end < 0) end = length
      out += span('comment', source.slice(index, end))
      index = end
      continue
    }
    if (language === 'javascript' && source.startsWith('/*', index)) {
      let end = source.indexOf('*/', index + 2)
      end = end < 0 ? length : end + 2
      out += span('comment', source.slice(index, end))
      index = end
      continue
    }

    if (language === 'javascript' && char === '/' && REGEX_START.has(previous)) {
      JAVASCRIPT_REGEX.lastIndex = index
      const regex = JAVASCRIPT_REGEX.exec(source)
      if (regex) {
        out += span('string', regex[0])
        index = JAVASCRIPT_REGEX.lastIndex
        previous = 'value'
        continue
      }
    }

    // Strings and template literals
    if (char === '"' || (language !== 'json' && char === "'") || (language === 'javascript' && char === '`')) {
      const delimiter = python && source.startsWith(char.repeat(3), index) ? char.repeat(3) : char
      let end = index + delimiter.length
      while (end < length) {
        if (source[end] === '\\') { end += 2; continue }
        if (source.startsWith(delimiter, end)) { end += delimiter.length; break }
        if (delimiter.length === 1 && delimiter !== '`' && source[end] === '\n') break
        end += 1
      }
      NEXT_COLON.lastIndex = end
      const key = (language === 'json' || previous === '{' || previous === ',') && NEXT_COLON.test(source)
      out += span(key ? 'key' : 'string', source.slice(index, end))
      index = end
      previous = 'value'
      continue
    }

    // Numbers (not part of an identifier)
    if (/[\d.]/.test(char) && !/[\w$]/.test(source[index - 1] || '')) {
      NUMBER.lastIndex = index
      const number = NUMBER.exec(source)
      if (number) {
        out += span('number', number[0])
        index = NUMBER.lastIndex
        previous = 'value'
        continue
      }
    }

    // Identifiers, keywords and calls
    if (/[A-Za-z_$]/.test(char)) {
      let end = index
      while (end < length && /[A-Za-z0-9_$]/.test(source[end])) end += 1
      const word = source.slice(index, end)
      NEXT_CALL.lastIndex = end
      if (literals.has(word) && (language !== 'json' || word !== 'undefined')) out += span('literal', word)
      else if (language !== 'json' && keywords.has(word)) out += span('keyword', word)
      else if (language !== 'json' && NEXT_CALL.test(source)) out += span('call', word)
      else out += escapeHtml(word)
      index = end
      previous = word
      continue
    }

    if (OPENING.has(char) || CLOSING.has(char)) {
      const bracket: Bracket = { index, char, depth: stack.length }
      if (OPENING.has(char)) stack.push(bracket)
      else {
        const opening = stack.at(-1)
        if (opening && opening.char === CLOSING.get(char)) {
          stack.pop()
          bracket.depth = opening.depth
          bracket.partner = opening.index
          opening.partner = index
        }
      }
      brackets.set(index, bracket)
      chunks.push(out, bracket)
      out = ''
    } else {
      out += escapeHtml(char)
    }
    if (char.trim()) previous = char
    index += 1
  }
  chunks.push(out)
  return { chunks, brackets }
}

const syntax = computed(() => scan(code.value || '', props.language ?? 'javascript'))
const activeBracket = computed(() => {
  if (caret.value === null) return undefined
  const { brackets } = syntax.value
  return brackets.get(caret.value - 1) ?? brackets.get(caret.value)
})
const highlighted = computed(() => {
  const active = activeBracket.value
  return syntax.value.chunks.map(chunk => {
    if (typeof chunk === 'string') return chunk
    let style = `bracket js-bracket-${chunk.depth % 3}`
    if (chunk.index === active?.index || chunk.index === active?.partner) {
      style += chunk.partner === undefined ? ' js-bracket-unmatched' : ' js-bracket-match'
    }
    return span(style, chunk.char)
  }).join('')
})
watch(highlighted, syncScroll, { flush: 'post' })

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
    reportCursor()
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
      <button v-if="!isPython" type="button"
        class="rounded-lg border border-white/10 bg-white/5 px-3 py-1.5 text-sm font-medium hover:bg-white/10 disabled:opacity-40"
        :disabled="formatting || !code.trim()" @click="formatCode">
        {{ formatting ? $t('formatting') : $t(language === 'json' ? 'pluginDevelopment.formatJson' : 'formatJavascript') }}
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
              @focus="reportCursor"
              @blur="caret = null"
              @input="reportCursor"
              @click="reportCursor"
              @keyup="reportCursor"
              @select="reportCursor"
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
