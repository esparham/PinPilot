<script setup lang="ts">
import {
  bindingKey,
  bindingValue,
  readDraggedOutput,
  type Binding,
  type FieldChoice,
} from '~/utils/workflow';

const { t } = useI18n();

const props = defineProps<{
  field: any;
  choices: FieldChoice[];
  picked?: Binding | null;
  bindingLabel?: (binding: Binding) => string | undefined;
  depth?: number;
  path?: string;
  error?: string;
  embedded?: boolean;
  native?: boolean;
  compact?: boolean;
  clearable?: boolean;
  preferObject?: boolean;
  resolveSample?: (binding: Binding) => unknown;
}>();
const model = defineModel<any>();
type ValueMode = 'fixed' | 'reference' | 'object';
function containsBinding(value: unknown): boolean {
  return (
    bindingValue(value) ||
    (!!value &&
      typeof value === 'object' &&
      Object.values(value).some(containsBinding))
  );
}
const depth = computed(() => props.depth || 0);
const type = computed(() => props.field.type || 'json');
const canBuild = computed(
  () => depth.value < 8 && ['json', 'object'].includes(type.value),
);
const isObject = computed(
  () =>
    type.value !== 'secret' &&
    model.value &&
    !Array.isArray(model.value) &&
    typeof model.value === 'object' &&
    !bindingValue(model.value),
);
const mode = ref<ValueMode>(
  bindingValue(model.value)
    ? 'reference'
    : isObject.value &&
        (props.preferObject || !props.native || containsBinding(model.value))
      ? 'object'
      : 'fixed',
);
const entries = computed(() =>
  isObject.value ? Object.entries(model.value) : [],
);
const renamedRows = new Map<string, symbol>();
const draftName = ref('');
const fixedInput = ref<Pick<HTMLTextAreaElement, 'focus'>>();
const fixedDraft = ref<string>();
const fixedText = computed(
  () =>
    fixedDraft.value ??
    (model.value === undefined ? '' : JSON.stringify(model.value, null, 2)),
);
const message = ref('');
const binding = computed(() =>
  bindingValue(model.value) ? bindingKey(model.value) : '',
);
const currentBindingLabel = computed(() =>
  bindingValue(model.value) ? props.bindingLabel?.(model.value) : undefined,
);
const sample = computed(() =>
  bindingValue(model.value) ? props.resolveSample?.(model.value) : undefined,
);
const fieldPath = computed(
  () => props.path || props.field.label || props.field.name,
);
const modes = computed(() => [
  { value: 'fixed', label: t('fixedValue') },
  {
    value: 'reference',
    label: t('fromPreviousStep'),
    disabled: !props.choices.length,
  },
  ...(canBuild.value || mode.value === 'object'
    ? [{ value: 'object', label: t('buildObject') }]
    : []),
]);

watch(
  () => model.value,
  (value) => {
    if (bindingValue(value)) mode.value = 'reference';
    else if (
      (mode.value === 'reference' && value !== undefined) ||
      (mode.value === 'object' && !isObject.value)
    )
      mode.value = 'fixed';
  },
);

function switchMode(next: ValueMode) {
  if (next === 'fixed') nextTick(() => fixedInput.value?.focus());
  if (next === mode.value) return;
  const picked = props.picked;
  if (
    props.compact &&
    next === 'reference' &&
    picked &&
    props.choices.some((choice) => choice.value === bindingKey(picked))
  ) {
    applyBinding(picked);
    return;
  }
  mode.value = next;
  fixedDraft.value = undefined;
  message.value = '';
  if (
    isObject.value &&
    (next === 'object' || (next === 'fixed' && !containsBinding(model.value)))
  )
    return;
  model.value = next === 'object' ? {} : undefined;
}

function updateFixedText(text: string) {
  fixedDraft.value = text;
  if (!text.trim()) {
    model.value = undefined;
    return;
  }
  try {
    model.value = JSON.parse(text);
  } catch {
    model.value = text;
  }
}

function select(key: string) {
  model.value = props.choices.find((option) => option.value === key)?.binding;
}

function applyBinding(value: Binding) {
  if (!props.choices.some((option) => option.value === bindingKey(value))) {
    message.value = t('chooseAFieldFromPreviousStep');
    return;
  }
  message.value = '';
  mode.value = 'reference';
  model.value = value;
}

function drop(event: DragEvent) {
  if (mode.value === 'object') return;
  try {
    const binding = readDraggedOutput(event);
    if (binding) applyBinding(binding);
  } catch {
    message.value = t('couldNotReadThisOutputBinding');
  }
}

function availableName(key: string) {
  if (!key || Object.hasOwn(model.value ?? {}, key)) {
    message.value = t('enterAUniqueFieldName');
    return false;
  }
  message.value = '';
  return true;
}

function add() {
  const key = draftName.value.trim();
  if (!availableName(key)) return;
  model.value = { ...model.value, [key]: '' };
  draftName.value = '';
}

function rename(key: string, input: HTMLInputElement) {
  if (input.value === key) return;
  const name = input.value.trim();
  if (name === key || !availableName(name)) {
    input.value = key;
    return;
  }
  renamedRows.set(name, renamedRows.get(key) ?? Symbol());
  renamedRows.delete(key);
  model.value = Object.fromEntries(
    entries.value.map(([entry, value]) => [
      entry === key ? name : entry,
      value,
    ]),
  );
}

function remove(key: string) {
  renamedRows.delete(key);
  model.value = Object.fromEntries(
    entries.value.filter(([name]) => name !== key),
  );
  message.value = '';
}
</script>

<template>
  <div
    class="min-w-0"
    :class="[
      compact ? 'space-y-1' : 'space-y-2',
      embedded || native
        ? ''
        : [
            'rounded-lg border p-3',
            error ? 'border-rose-500/60' : 'border-slate-700/60',
          ],
    ]"
    @dragover.prevent
    @drop.stop.prevent="drop"
  >
    <div
      v-if="
        !native ||
        choices.length ||
        mode !== 'fixed' ||
        (canBuild && field.bind_entries)
      "
      class="flex flex-wrap items-center gap-2"
      :class="{ 'compact-value-heading': compact }"
    >
      <slot name="heading">
        <span
          v-if="!native || mode !== 'fixed' || preferObject"
          class="min-w-0 flex-1 text-xs font-medium text-slate-200"
          :class="compact && 'line-clamp-2'"
          :title="compact ? fieldPath : undefined"
        >
          {{
            embedded && !compact ? $t('valueSource') : field.label || field.name
          }}
        </span>
      </slot>
      <AppSelect
        class="value-source-select"
        :label="$t('valueSourceForValue', [fieldPath])"
        :model-value="mode"
        :options="modes"
        @update:model-value="switchMode($event as ValueMode)"
      />
      <slot name="field-actions" />
    </div>
    <template v-if="mode === 'reference'">
      <AppSelect
        :class="{ 'compact-value-reference': compact }"
        :label="$t('outputFieldForValue', [fieldPath])"
        :model-value="binding"
        :options="choices"
        :disabled="!choices.length"
        :placeholder="
          currentBindingLabel ||
          (choices.length
            ? $t('chooseAnOutputField')
            : $t('noPreviousStepOutputs'))
        "
        @update:model-value="select"
      />
      <ResultValue
        v-if="sample !== undefined && type !== 'secret'"
        :value="sample"
      />
      <AppText
        variant="plain"
        v-if="
          binding &&
          !currentBindingLabel &&
          !choices.some((item) => item.value === binding)
        "
        class="text-xs text-amber-200"
      >
        {{ $t('thisBindingIsUnavailableInTheCurrent') }}
      </AppText>
    </template>
    <template v-else-if="mode === 'object'">
      <div
        class="space-y-2 rounded-lg border border-slate-700/60 bg-well p-2"
        role="group"
        :aria-label="fieldPath"
      >
        <WorkflowObjectEntry
          v-for="[key, value] in entries"
          :key="renamedRows.get(key) ?? key"
          :name="key"
          :value="value"
          :choices="choices"
          :picked="compact ? null : picked"
          :binding-label="bindingLabel"
          :resolve-sample="resolveSample"
          :depth="depth + 1"
          :path="`${fieldPath}.${key}`"
          @update:value="model = { ...model, [key]: $event }"
          @rename="rename(key, $event)"
          @remove="remove(key)"
        />
        <div class="flex flex-wrap gap-2">
          <AppInput
            variant="plain"
            v-model="draftName"
            class="field-control object-key"
            :aria-label="$t('newFieldForValue', [fieldPath])"
            :placeholder="$t('fieldName')"
            autocomplete="off"
            spellcheck="false"
            @input="message = ''"
            @keydown.enter.prevent="add"
          />
          <AppButton
            variant="plain"
            type="button"
            class="device-action min-h-8 shrink-0"
            @click="add"
          >
            {{ $t('addField') }}
          </AppButton>
        </div>
      </div>
    </template>
    <template v-else>
      <slot name="fixed">
        <AppText
          variant="plain"
          as="label"
          v-if="type === 'json' && field.raw_text"
          class="field-label"
        >
          <span v-if="!compact">{{ $t('fixedValue') }}</span>
          <AppTextarea
            variant="plain"
            ref="fixedInput"
            class="field-control font-mono font-normal leading-relaxed"
            :class="compact && 'compact-value-control'"
            :rows="compact ? 1 : 2"
            :aria-label="
              compact ? fieldPath : $t('fixedValueForField', [fieldPath])
            "
            :value="fixedText"
            @input="
              updateFixedText(($event.target as HTMLTextAreaElement).value)
            "
            @blur="fixedDraft = undefined"
          />
        </AppText>
        <PluginFields
          v-else-if="type !== 'secret'"
          :schema="[
            {
              ...field,
              label: native ? field.label : $t('value'),
              help: undefined,
            },
          ]"
          :compact-json-label="
            depth
              ? $t('fixedValueForField', [fieldPath])
              : preferObject
                ? fieldPath
                : undefined
          "
          :model-value="model === undefined ? {} : { [field.name]: model }"
          @update:model-value="
            model =
              depth && !Object.hasOwn($event, field.name)
                ? ''
                : $event[field.name]
          "
        />
        <CredentialPicker
          v-else
          :label="$t('savedCredentialForField', [fieldPath])"
          :model-value="model?.credential_id"
          @update:model-value="
            model = $event ? { credential_id: $event } : undefined
          "
        />
      </slot>
    </template>
    <AppButton
      variant="plain"
      v-if="
        !compact &&
        mode !== 'object' &&
        picked &&
        choices.some((option) => option.value === bindingKey(picked))
      "
      type="button"
      class="device-action text-xs"
      @click="applyBinding(picked)"
    >
      {{ $t('useSelectedOutput') }}
    </AppButton>
    <AppButton
      variant="plain"
      v-if="clearable && model !== undefined"
      type="button"
      class="device-action text-xs"
      @click="
        model = undefined;
        mode = 'fixed';
        message = '';
      "
    >
      {{ $t('resetInput') }}
    </AppButton>
    <AppText
      variant="plain"
      v-if="message || error"
      role="alert"
      class="text-xs text-rose-300"
    >
      {{ message || error }}
    </AppText>
    <AppText
      variant="plain"
      v-else-if="field.help"
      class="text-[11px] text-slate-400"
    >
      {{ field.help }}
    </AppText>
  </div>
</template>

<style scoped>
.value-source-select {
  width: auto;
  max-width: 100%;
  margin-top: 0;
}
.value-source-select :deep(.app-select-trigger) {
  min-height: 2rem;
  padding: 0.25rem 0.5rem;
  font-size: 0.75rem;
}
.compact-value-heading {
  min-height: 2rem;
  flex-wrap: nowrap;
  gap: 0.35rem;
}
.compact-value-heading .value-source-select {
  max-width: 62%;
}
.compact-value-heading :deep(.app-select-trigger),
.compact-value-reference :deep(.app-select-trigger) {
  min-height: 2rem;
  gap: 0.25rem;
  padding: 0.3rem 0.5rem;
  border-color: rgb(var(--overlay-rgb) / 0.2);
  background: var(--color-raised);
}
.compact-value-heading :deep(.app-select-trigger:is(:hover, :focus-visible)),
.compact-value-reference :deep(.app-select-trigger:is(:hover, :focus-visible)) {
  border-color: rgb(var(--accent-rgb) / 0.55);
}
.compact-value-heading :deep(.app-select-trigger > span),
.compact-value-reference :deep(.app-select-trigger > span) {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.compact-value-heading :deep(.app-select-menu[popover]) {
  left: auto;
  right: anchor(right);
  min-width: min(10rem, 45vw);
}
.compact-value-reference,
.compact-value-control {
  margin-top: 0;
}
</style>
