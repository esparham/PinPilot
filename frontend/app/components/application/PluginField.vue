<script setup lang="ts">
import type { PluginFieldDefinition } from '~/types/pluginCapability';

defineOptions({ name: 'PluginField' });
const props = defineProps<{
  field: PluginFieldDefinition;
  modelValue: any;
  fieldId: string;
  editorRows?: number;
  compactJsonLabel?: string;
  configuredSecret: boolean;
  runtime: string;
  language: 'python' | 'javascript';
  helperFiles?: Record<string, any>;
  error?: string;
}>();
const emit = defineEmits<{
  set: [name: string, value: any];
  json: [input: HTMLTextAreaElement];
  input: [input: HTMLInputElement];
}>();

const items = computed<any[]>(() => props.modelValue || []);
function changeItem(index: number, item: any) {
  const next = [...items.value];
  next[index] = item;
  emit('set', props.field.name, next);
}
</script>

<template>
  <div class="min-w-0">
    <slot v-if="$slots.default" />
    <fieldset
      v-else-if="field.type === 'object' && field.fields"
      class="rounded-lg border border-white/10 p-3"
    >
      <legend class="px-1 text-xs">{{ field.label || field.name }}</legend>
      <PluginFields
        :schema="field.fields"
        :model-value="modelValue || {}"
        @update:model-value="emit('set', field.name, $event)"
      />
    </fieldset>
    <fieldset
      v-else-if="field.type === 'array' && field.items"
      class="space-y-2 rounded-lg border border-white/10 p-3"
    >
      <legend class="px-1 text-xs">{{ field.label || field.name }}</legend>
      <div
        v-for="(item, index) in items"
        :key="index"
        class="flex items-start gap-2"
      >
        <PluginFields
          class="flex-1"
          :schema="[
            {
              ...field.items,
              name: 'item',
              label: field.items.label || 'Item',
            },
          ]"
          :model-value="{ item }"
          @update:model-value="changeItem(index, $event.item)"
        />
        <AppButton
          variant="plain"
          type="button"
          class="device-action"
          @click="
            emit(
              'set',
              field.name,
              items.filter((_, n) => n !== index),
            )
          "
        >
          {{ $t('remove') }}
        </AppButton>
      </div>
      <AppButton
        variant="plain"
        type="button"
        class="device-action"
        @click="
          emit('set', field.name, [
            ...items,
            field.items.default ??
              (
                {
                  object: {},
                  array: [],
                  boolean: false,
                  number: 0,
                  integer: 0,
                } as Record<string, any>
              )[field.items.type] ??
              '',
          ])
        "
      >
        {{ $t('addItem') }}
      </AppButton>
      <AppText variant="plain" v-if="field.help" class="text-xs text-slate-400">
        {{ field.help }}
      </AppText>
    </fieldset>
    <CredentialPicker
      v-else-if="field.saved_credential"
      :label="field.label"
      :model-value="modelValue"
      @update:model-value="emit('set', field.name, $event)"
    />
    <div v-else-if="field.type === 'secret'" class="space-y-2">
      <CredentialPicker
        :label="$t('savedCredentialForField', [field.label || field.name])"
        :model-value="modelValue?.credential_id"
        @update:model-value="
          emit('set', field.name, $event ? { credential_id: $event } : '')
        "
      />
      <label v-if="!modelValue?.credential_id" class="field-label">
        {{ field.label || field.name }}
        <AppInput
          variant="plain"
          type="password"
          :value="modelValue ?? ''"
          :required="field.required && (!configuredSecret || modelValue === '')"
          class="field-control"
          autocomplete="off"
          @input="
            emit(
              'set',
              field.name,
              ($event.target as HTMLInputElement).value ||
                (configuredSecret ? undefined : ''),
            )
          "
        />
      </label>
      <AppText
        v-if="configuredSecret && modelValue === undefined"
        variant="plain"
        class="text-xs text-slate-400"
      >
        {{ $t('keepSavedSecret') }}
      </AppText>
      <AppText v-if="field.help" variant="plain" class="text-xs text-slate-400">
        {{ field.help }}
      </AppText>
    </div>
    <div
      v-else-if="field.options?.length"
      class="field-label"
      :class="{ 'max-w-md': editorRows }"
    >
      {{ field.label || field.name }}
      <AppSelect
        :label="field.label || field.name"
        :required="field.required"
        :model-value="
          String(
            field.options.findIndex(
              (choice: any) => choice.value === modelValue,
            ),
          )
        "
        :options="
          field.options.map((choice: any, index: number) => ({
            value: String(index),
            label: choice.label,
            disabled: choice.disabled,
          }))
        "
        @update:model-value="
          emit('set', field.name, field.options[Number($event)]?.value)
        "
      />
      <AppText variant="plain" v-if="field.help" class="mt-1 text-slate-400">
        {{ field.help }}
      </AppText>
    </div>
    <ScriptFilesEditor
      v-else-if="field.helper_files_field"
      :key="runtime"
      :runtime="runtime"
      :language="language"
      :max-length="field.max_length"
      :rows="editorRows"
      :model-value="modelValue ?? ''"
      :files="helperFiles?.[runtime] ?? []"
      @update:model-value="emit('set', field.name, $event)"
      @update:files="
        emit('set', field.helper_files_field, {
          ...helperFiles,
          [runtime]: $event,
        })
      "
    />
    <JsCodeEditor
      v-else-if="field.type === 'text' && field.editor === 'javascript'"
      :key="language"
      :label="language === 'python' ? 'Python' : field.label || field.name"
      :language="language"
      :model-value="modelValue ?? ''"
      :max-length="field.max_length"
      :rows="editorRows"
      @update:model-value="emit('set', field.name, $event)"
    >
      <template #actions><slot name="editor-actions" /></template>
      <template v-if="$slots['editor-feedback']" #feedback>
        <slot name="editor-feedback" />
      </template>
    </JsCodeEditor>
    <div v-else-if="field.type === 'boolean'" class="field-label">
      <AppText variant="plain" as="label" :for="`${fieldId}-${field.name}`">
        {{ field.label || field.name }}
      </AppText>
      <AppSwitch
        :id="`${fieldId}-${field.name}`"
        :label="field.label || field.name"
        :model-value="modelValue === true"
        @update:model-value="emit('set', field.name, $event)"
      />
      <AppText
        variant="plain"
        v-if="field.help"
        class="mt-1 font-normal text-slate-400"
      >
        {{ field.help }}
      </AppText>
    </div>
    <AppText variant="plain" as="label" v-else class="field-label">
      <span v-if="!compactJsonLabel">{{ field.label || field.name }}</span>
      <AppTextarea
        variant="plain"
        v-if="field.multiline"
        class="field-control font-normal leading-relaxed"
        rows="3"
        :value="modelValue ?? ''"
        @input="
          emit('set', field.name, ($event.target as HTMLTextAreaElement).value)
        "
      />
      <AppTextarea
        variant="plain"
        v-else-if="['json', 'array', 'object'].includes(field.type)"
        class="field-control font-mono font-normal leading-relaxed"
        :aria-label="compactJsonLabel"
        :class="
          compactJsonLabel && 'mt-0! min-h-9! py-1.5! [field-sizing:content]'
        "
        :rows="compactJsonLabel ? 1 : editorRows ? 8 : undefined"
        :value="
          modelValue === undefined ? '' : JSON.stringify(modelValue, null, 2)
        "
        @change="emit('json', $event.target as HTMLTextAreaElement)"
      />
      <AppInput
        variant="plain"
        v-else
        :type="['integer', 'number'].includes(field.type) ? 'number' : 'text'"
        :min="field.min"
        :max="field.max"
        :step="field.step ?? (field.type === 'integer' ? 1 : 'any')"
        :value="modelValue ?? ''"
        :required="field.required"
        class="field-control"
        autocomplete="off"
        @input="emit('input', $event.target as HTMLInputElement)"
      />
      <span v-if="error" class="text-rose-300">{{ error }}</span>
      <span v-if="field.help" class="mt-1 block font-normal text-slate-400">
        {{ field.help }}
      </span>
    </AppText>
  </div>
</template>
