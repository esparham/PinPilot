<script setup lang="ts">
import type { Binding, FieldChoice } from '~/utils/workflow';
const entryField = { name: 'value', type: 'json', raw_text: true };

defineOptions({ name: 'WorkflowObjectEntry' });
defineProps<{
  name: string;
  value: unknown;
  choices: FieldChoice[];
  picked?: Binding | null;
  bindingLabel?: (binding: Binding) => string | undefined;
  resolveSample?: (binding: Binding) => unknown;
  depth: number;
  path: string;
}>();
const emit = defineEmits<{
  'update:value': [value: unknown];
  rename: [input: HTMLInputElement];
  remove: [];
}>();
</script>

<template>
  <WorkflowValue
    class="rounded-md border border-white/10 bg-inset/20 p-2"
    embedded
    :field="entryField"
    :model-value="value"
    :choices="choices"
    :picked="picked"
    :binding-label="bindingLabel"
    :resolve-sample="resolveSample"
    :depth="depth"
    :path="path"
    @update:model-value="emit('update:value', $event)"
  >
    <template #heading>
      <AppInput
        variant="plain"
        :value="name"
        class="field-control object-key"
        :aria-label="$t('fieldNameForValue', [path])"
        autocomplete="off"
        spellcheck="false"
        @change="emit('rename', $event.target as HTMLInputElement)"
        @keydown.enter.prevent="
          emit('rename', $event.target as HTMLInputElement)
        "
      />
    </template>
    <template #field-actions>
      <AppButton
        variant="plain"
        type="button"
        class="device-action min-h-8 shrink-0 text-sm"
        :aria-label="$t('removeValue2', [name])"
        :title="$t('removeValue2', [name])"
        @click="emit('remove')"
      >
        ×
      </AppButton>
    </template>
  </WorkflowValue>
</template>

<style scoped>
.object-key {
  flex: 1 1 7rem;
  width: auto;
  min-width: 0;
  min-height: 2rem;
  margin-top: 0;
  padding: 0.25rem 0.5rem;
  font-family: var(--font-mono);
}
</style>
