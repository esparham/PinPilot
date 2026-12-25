<script setup lang="ts">
import { useId } from 'vue';
import { localizePluginMetadata } from '~/utils/pinpilot/pluginText';

const { t, locale } = useI18n();
const fieldId = useId();
const props = defineProps<{
  schema: any[];
  editorRows?: number;
  compactJsonLabel?: string;
  configuredSecrets?: string[];
}>();
const model = defineModel<Record<string, any>>({ required: true });
const errors = ref<Record<string, string>>({});
const fields = computed(() =>
  localizePluginMetadata(props.schema, locale.value),
);
const visibleFields = computed(() => fields.value.filter(shown));

function set(name: string, selected: any) {
  const next = { ...model.value };
  if (selected === undefined) delete next[name];
  else next[name] = selected;
  for (const editor of props.schema.filter(
    (field) => field.editor_runtime === name && field.inactive_code_field,
  )) {
    const enteringPython = selected === 'python';
    if (enteringPython === (editorLanguage(editor) === 'python')) continue;
    const inactive = editor.inactive_code_field;
    next[editor.name] =
      model.value[inactive] ??
      (enteringPython ? editor.python_default : editor.default);
    next[inactive] = value(editor);
  }
  model.value = next;
}

function value(field: any) {
  return Object.hasOwn(model.value, field.name)
    ? model.value[field.name]
    : field.default;
}
function editorLanguage(field: any) {
  return field.editor_runtime && model.value[field.editor_runtime] === 'python'
    ? 'python'
    : 'javascript';
}
function scriptRuntime(field: any): string {
  return model.value[field.editor_runtime] ?? 'quickjs';
}
function shown(field: any) {
  return (
    !field.hidden &&
    (!field.show_if ||
      (model.value[field.show_if.field] ??
        props.schema.find((item) => item.name === field.show_if.field)
          ?.default) === field.show_if.equals)
  );
}
function changeJson(field: any, input: HTMLTextAreaElement) {
  try {
    set(field.name, input.value.trim() ? JSON.parse(input.value) : undefined);
    delete errors.value[field.name];
    input.setCustomValidity('');
  } catch {
    if (field.raw_text) {
      set(field.name, input.value);
      return;
    }
    errors.value[field.name] = t('enterValidJson');
    input.setCustomValidity(errors.value[field.name]!);
  }
}
function changeInput(field: any, input: HTMLInputElement) {
  set(
    field.name,
    input.value === ''
      ? undefined
      : input.type === 'number'
        ? input.valueAsNumber
        : input.value,
  );
}
</script>

<template>
  <div class="grid gap-3">
    <PluginField
      v-for="field in visibleFields"
      :key="field.name"
      :field="field"
      :model-value="value(field)"
      :field-id="fieldId"
      :editor-rows="editorRows"
      :compact-json-label="compactJsonLabel"
      :configured-secret="!!configuredSecrets?.includes(field.name)"
      :runtime="scriptRuntime(field)"
      :language="editorLanguage(field)"
      :helper-files="
        field.helper_files_field ? model[field.helper_files_field] : undefined
      "
      :error="errors[field.name]"
      @set="set"
      @json="changeJson(field, $event)"
      @input="changeInput(field, $event)"
    >
      <template v-if="$slots[field.name]" #default>
        <slot
          :name="field.name"
          :value="value(field)"
          :set-value="(selected) => set(field.name, selected)"
        />
      </template>
      <template #editor-actions><slot name="editor-actions" /></template>
      <template v-if="$slots['editor-feedback']" #editor-feedback>
        <slot name="editor-feedback" />
      </template>
    </PluginField>
  </div>
</template>
