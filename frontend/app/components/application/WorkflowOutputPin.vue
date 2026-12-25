<script setup lang="ts">
const props = defineProps<{
  stepId: string;
  output?: unknown;
  sample?: boolean;
}>();
const { t } = useI18n();
const {
  draft,
  busy,
  stepMap,
  displayedResults,
  declaredOutput,
  pinOutput,
  unpinOutput,
} = useWorkflowEditorContext();
const pinned = computed(() => draft.value?.pins[props.stepId]);
const snapshot = computed(
  () =>
    pinned.value ??
    props.output ??
    displayedResults.value[props.stepId]?.output,
);
function isObject(value: unknown): value is Record<string, unknown> {
  return !!value && typeof value === 'object' && !Array.isArray(value);
}
const step = computed(() => stepMap.value.get(props.stepId));
const eligible = computed(
  () => !!step.value && !['foreach', 'gap'].includes(step.value.kind),
);
const canPin = computed(() => eligible.value && isObject(snapshot.value));
const canUseTemplate = computed(
  () =>
    !!step.value?.capability && ['action', 'trigger'].includes(step.value.kind),
);
const canEdit = computed(
  () => eligible.value && (canPin.value || canUseTemplate.value),
);
const original = ref<Record<string, unknown>>();
const fromTemplate = ref(false);
const editing = ref(false);
const text = ref('');
const error = ref('');
const titleId = useId();
const hintId = useId();
const codeEditor = useTemplateRef('codeEditor');

function toggle() {
  if (pinned.value) unpinOutput(props.stepId);
  else if (isObject(snapshot.value)) pinOutput(props.stepId, snapshot.value);
}
function edit() {
  if (!canEdit.value || busy.value || !step.value) return;
  original.value = isObject(snapshot.value)
    ? snapshot.value
    : declaredOutput(step.value);
  fromTemplate.value = !canPin.value;
  text.value = JSON.stringify(original.value, null, 2);
  error.value = '';
  editing.value = true;
  nextTick(() => codeEditor.value?.focus());
}
function close() {
  editing.value = false;
  error.value = '';
}
function saveOverride() {
  if (busy.value) return;
  let value: unknown;
  try {
    value = JSON.parse(text.value, (_key, item) => {
      if (typeof item === 'number' && !Number.isFinite(item))
        throw new TypeError();
      return item;
    });
  } catch {
    error.value = t('overrideOutputInvalidJson');
    return;
  }
  if (!isObject(value)) {
    error.value = t('overrideOutputObject');
    return;
  }
  if (
    (stepMap.value.get(props.stepId)?.kind === 'trigger' ||
      (isObject(original.value) && Object.hasOwn(original.value, 'payload'))) &&
    !isObject(value.payload)
  ) {
    error.value = t('overrideOutputPayload');
    return;
  }
  if (
    isObject(original.value) &&
    Object.hasOwn(original.value, 'result') &&
    !Object.hasOwn(value, 'result')
  ) {
    error.value = t('overrideOutputResult');
    return;
  }
  pinOutput(props.stepId, value, true);
  close();
}
watch(() => props.stepId, close);
watch(text, () => {
  error.value = '';
});
</script>

<template>
  <div v-if="eligible" class="flex flex-wrap items-center gap-2">
    <AppButton
      v-if="canPin"
      variant="plain"
      type="button"
      class="workflow-secondary"
      :disabled="!!busy"
      @click="toggle"
    >
      {{
        $t(
          pinned
            ? sample
              ? 'unpinSample'
              : 'unpinOutput'
            : sample
              ? 'pinSample'
              : 'pinOutput',
        )
      }}
    </AppButton>
    <AppButton
      variant="plain"
      type="button"
      class="workflow-button workflow-button-accent"
      :disabled="!!busy || !canEdit"
      :title="!canEdit ? $t('noStepOutput') : undefined"
      @click="edit"
    >
      {{ $t('editOutput') }}
    </AppButton>
  </div>
  <AppModalTransition>
    <AppModal
      v-if="editing"
      :aria-labelledby="titleId"
      class="max-h-[calc(100dvh-1.5rem)] w-full max-w-3xl overflow-y-auto rounded-2xl border border-white/10 bg-dialog p-5 shadow-2xl"
      @dismiss="close"
    >
      <AppText variant="plain" as="h3" :id="titleId" class="section-title">
        {{ $t('editOutput') }}
      </AppText>
      <div class="mt-4 space-y-3">
        <AppText variant="plain" :id="hintId" class="text-sm text-slate-400">
          {{ $t(fromTemplate ? 'overrideTemplateHint' : 'overrideOutputHint') }}
        </AppText>
        <JsCodeEditor
          ref="codeEditor"
          v-model="text"
          language="json"
          :label="$t('editOutput')"
          :described-by="hintId"
          :rows="12"
          :max-length="256000"
        />
        <AppText
          variant="plain"
          v-if="error"
          role="alert"
          class="text-sm text-rose-300"
        >
          {{ error }}
        </AppText>
        <div class="flex flex-wrap justify-end gap-2">
          <AppButton
            variant="plain"
            type="button"
            class="device-action"
            @click="close"
          >
            {{ $t('cancel') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="button"
            class="device-action device-action-on"
            :disabled="!!busy"
            @click="saveOverride"
          >
            {{ $t('saveOverride') }}
          </AppButton>
        </div>
      </div>
    </AppModal>
  </AppModalTransition>
</template>
