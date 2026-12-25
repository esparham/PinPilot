<script setup lang="ts">
import { usePinpilot } from '~/composables/usePinpilot';

const { t } = useI18n();

/**
 * Custom JavaScript transform editor.
 *
 * The escape hatch for responses the field mapper cannot express: group, filter,
 * reshape, compute. Runs in the backend's quickjs sandbox (8 MB heap, 1 s
 * interrupt), so a runaway loop fails here instead of wedging the GPIO service.
 */
const props = withDefaults(
  defineProps<{
    modelValue: string;
    /** The response body to evaluate against. */
    data?: any;
    /** Ports produced by the field mappings, shown alongside. */
    mappedPorts?: Record<string, any>;
  }>(),
  { mappedPorts: () => ({}) },
);

const emit = defineEmits<{
  'update:modelValue': [value: string];
  /** Emitted with the ports this transform produces, so the Publish step can
   *  show the real merged port list instead of only the mapped fields. */
  result: [ports: Record<string, any>];
  pending: [value: boolean];
  invalidNames: [value: boolean];
}>();
const outputNames = defineModel<Record<string, string>>('outputNames', {
  default: () => ({}),
});

const store = usePinpilot();
const running = ref(false);
const result = ref<{
  ok: boolean;
  ports: Record<string, any>;
  error: string | null;
} | null>(null);
const codeEditor = ref<{ focus: () => void } | null>(null);
let debounce: ReturnType<typeof setTimeout> | null = null;
let evaluation = 0;

const STARTER = `// \`response\` is the parsed response body.
// Each key in the returned object identifies an output.
function transform(response) {
  return { transformed: response };
}`;

const code = computed({
  get: () => props.modelValue,
  set: (value: string) => emit('update:modelValue', value),
});

const hasData = computed(() => props.data !== undefined);
watch(running, (value) => emit('pending', value));

async function evaluate() {
  if (debounce) clearTimeout(debounce);
  if (!code.value.trim() || !hasData.value) return;
  const id = ++evaluation;
  running.value = true;
  try {
    const evaluated = await store.evaluateTransform(code.value, props.data);
    if (id === evaluation) result.value = evaluated;
  } catch (error: any) {
    if (id === evaluation) {
      result.value = {
        ok: false,
        ports: {},
        error:
          error?.data?.detail ||
          error?.message ||
          t('couldNotEvaluateThisTransform'),
      };
    }
  } finally {
    if (id === evaluation) {
      running.value = false;
    }
  }
}

watch(
  [code, () => props.data],
  () => {
    evaluation++;
    if (debounce) clearTimeout(debounce);
    result.value = null;
    running.value = Boolean(code.value.trim()) && hasData.value;
    if (running.value) debounce = setTimeout(evaluate, 500);
  },
  { immediate: true },
);
onBeforeUnmount(() => {
  evaluation++;
  if (debounce) clearTimeout(debounce);
  emit('pending', false);
});

function insertStarter() {
  code.value = STARTER;
  nextTick(() => codeEditor.value?.focus());
}

const portEntries = computed(() => Object.entries(result.value?.ports || {}));
function nameOverride(key: string) {
  return Object.hasOwn(outputNames.value, key)
    ? outputNames.value[key]
    : undefined;
}

const namedPorts = computed(() =>
  portEntries.value.map(
    ([key, value]) => [nameOverride(key)?.trim() || key, value] as const,
  ),
);
const duplicateName = computed(() => {
  const seen = new Set<string>();
  for (const [name] of namedPorts.value) {
    if (seen.has(name)) return name;
    seen.add(name);
  }
  return undefined;
});
watch(
  [namedPorts, duplicateName],
  ([ports, duplicate]) => {
    emit('invalidNames', duplicate !== undefined);
    emit('result', duplicate === undefined ? Object.fromEntries(ports) : {});
  },
  { immediate: true },
);
</script>

<template>
  <div class="space-y-3">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div>
        <AppText variant="plain" class="text-sm font-semibold text-slate-100">
          {{ $t('customJavascriptTransform') }}
        </AppText>
        <AppText
          variant="plain"
          class="mt-1 text-xs leading-relaxed text-slate-500"
        >
          {{ $t('useTheOutputNameFieldsBelowTo') }}
        </AppText>
      </div>
      <div class="flex items-center gap-2">
        <AppButton
          variant="plain"
          type="submit"
          v-if="!code.trim()"
          class="rounded-lg border border-white/10 px-3 py-1.5 text-xs text-slate-300 hover:border-emerald-300/30 hover:text-emerald-200"
          @click="insertStarter"
        >
          {{ $t('insertStarter') }}
        </AppButton>
        <AppButton
          variant="plain"
          type="submit"
          class="rounded-lg border border-violet-200/20 bg-violet-200/[.08] px-3 py-1.5 text-xs font-semibold text-violet-50 disabled:opacity-40"
          :disabled="running || !code.trim() || !hasData"
          @click="evaluate"
        >
          {{ running ? $t('running2') : $t('run') }}
        </AppButton>
      </div>
    </div>

    <JsCodeEditor
      ref="codeEditor"
      v-model="code"
      :label="$t('customJavascriptTransform')"
      :placeholder="'function transform(response) {\n  return { transformed: response };\n}'"
    />

    <AppText
      variant="plain"
      v-if="!hasData"
      class="rounded-lg border border-amber-300/15 bg-amber-300/[.04] p-3 text-[11px] text-amber-100/70"
    >
      {{ $t('testTheRequestFirstTheTransformNeeds') }}
    </AppText>

    <div
      v-else-if="result"
      class="rounded-xl border p-3"
      :class="
        result.ok
          ? 'border-emerald-300/20 bg-emerald-300/[.04]'
          : 'border-rose-400/25 bg-rose-400/[.05]'
      "
    >
      <AppText
        variant="plain"
        v-if="result.error"
        class="text-xs text-rose-200"
      >
        {{ result.error }}
      </AppText>
      <template v-else>
        <AppText
          variant="plain"
          class="text-[10px] font-semibold uppercase tracking-wider text-emerald-100/70"
        >
          {{ $t('javascriptPortCount', portEntries.length) }}
        </AppText>
        <AppText
          variant="plain"
          v-if="duplicateName !== undefined"
          role="alert"
          class="mt-2 text-xs text-rose-200"
        >
          {{ $t('duplicateJavascriptOutput', [duplicateName]) }}
        </AppText>
        <div class="mt-2 space-y-3">
          <TransformOutputRow
            v-for="[key, value] in portEntries"
            :key="key"
            :output-key="key"
            :value="value"
            :name-override="nameOverride(key)"
            @rename="outputNames = { ...outputNames, [key]: $event }"
          />
        </div>
      </template>
    </div>

    <AppText
      variant="plain"
      v-if="Object.keys(mappedPorts).length"
      class="text-[11px] text-slate-500"
    >
      {{
        $t('javascriptOverridesMappedPorts', [
          Object.keys(mappedPorts).join(', '),
        ])
      }}
    </AppText>
  </div>
</template>
