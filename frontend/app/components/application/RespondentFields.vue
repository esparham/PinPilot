<script setup lang="ts">
import type { FormDesign, FormField } from '~/utils/forms';

defineProps<{ design: Pick<FormDesign, 'fields'> }>();
const answers = defineModel<Record<string, unknown>>({ required: true });
const prefix = useId();
function options(field: FormField) {
  return field.options.map((value) => ({ value, label: value }));
}
function label(field: FormField, required: string) {
  return field.required ? `${field.label} (${required})` : field.label;
}
</script>

<template>
  <div v-for="field in design.fields" :key="field.key" class="space-y-2">
    <h2 v-if="field.kind === 'heading'" class="text-xl font-semibold">{{ field.label }}</h2>
    <p v-else-if="field.kind === 'paragraph'" class="whitespace-pre-wrap text-sm">{{ field.label }}</p>
    <AppDivider v-else-if="field.kind === 'divider'" />
    <label v-else-if="field.kind === 'checkbox'" class="flex items-start gap-2 text-sm">
      <AppCheckbox
        :model-value="answers[field.key] === true"
        :required="field.required"
        @update:model-value="answers[field.key] = $event"
      />
      {{ label(field, $t('forms.required')) }}
    </label>
    <AppRadioGroup
      v-else-if="field.kind === 'radio'"
      :label="label(field, $t('forms.required'))"
      :options="options(field)"
      :model-value="String(answers[field.key] ?? '')"
      :required="field.required"
      @update:model-value="answers[field.key] = $event"
    />
    <AppCheckboxGroup
      v-else-if="field.kind === 'multiple'"
      :label="label(field, $t('forms.required'))"
      :options="options(field)"
      :model-value="(answers[field.key] as string[] | undefined) ?? []"
      @update:model-value="answers[field.key] = $event"
    />
    <template v-else-if="field.kind === 'select'">
      <div class="field-label">{{ label(field, $t('forms.required')) }}</div>
      <AppSelect
        :label="label(field, $t('forms.required'))"
        :placeholder="$t('forms.chooseAnswer')"
        :options="field.required ? options(field) : [{ value: '', label: $t('forms.noAnswer') }, ...options(field)]"
        :model-value="String(answers[field.key] ?? '')"
        :required="field.required"
        @update:model-value="answers[field.key] = $event"
      />
    </template>
    <template v-else-if="field.kind === 'textarea'">
      <label class="field-label" :for="`${prefix}-${field.key}`">{{ label(field, $t('forms.required')) }}</label>
      <AppTextarea
        :id="`${prefix}-${field.key}`"
        :required="field.required"
        :model-value="String(answers[field.key] ?? '')"
        maxlength="4000"
        rows="4"
        @update:model-value="answers[field.key] = $event"
      />
    </template>
    <AppInput
      v-else
      :label="label(field, $t('forms.required'))"
      :type="field.kind"
      :model-value="(answers[field.key] as string | number | undefined) ?? ''"
      :required="field.required"
      :maxlength="field.kind === 'number' ? undefined : 500"
      :step="field.kind === 'number' ? 'any' : undefined"
      @update:model-value="answers[field.key] = field.kind === 'number' && $event !== '' ? Number($event) : $event"
    />
    <p v-if="field.help" class="whitespace-pre-wrap text-sm text-slate-400">{{ field.help }}</p>
  </div>
</template>
