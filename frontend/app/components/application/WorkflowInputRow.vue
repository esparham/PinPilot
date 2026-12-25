<script setup lang="ts">
import {
  bindingKey,
  readDraggedOutput,
  type Binding,
  type FieldChoice,
} from '~/utils/workflow';

const props = defineProps<{
  field: any;
  choices: FieldChoice[];
  picked?: Binding | null;
  bindingLabel?: (binding: Binding) => string | undefined;
  error?: string;
  required?: boolean;
  inherited?: string;
  clearLabel?: string;
  removable?: boolean;
  open: boolean;
}>();
const emit = defineEmits<{ toggle: [event: Event]; remove: [] }>();
const model = defineModel<any>();
const editorRevision = ref(0);

function clearValue() {
  model.value = undefined;
  editorRevision.value++;
}
function drop(event: DragEvent) {
  if (!props.choices.length) return;
  event.preventDefault();
  let binding;
  try {
    binding = readDraggedOutput(event);
  } catch {
    return;
  }
  if (
    !binding ||
    !props.choices.some((item) => item.value === bindingKey(binding))
  )
    return;
  model.value = binding;
  editorRevision.value++;
  const details = (event.currentTarget as HTMLElement)
    .parentElement as HTMLDetailsElement;
  details.open = true;
}
</script>

<template>
  <details class="input-row" :open="open" @toggle="emit('toggle', $event)">
    <summary
      class="input-summary"
      @dragover="choices.length && $event.preventDefault()"
      @drop.stop="drop"
    >
      <span class="min-w-0 break-words">
        {{ field.label || field.name }}
        <span
          v-if="inherited && model === undefined"
          class="mt-0.5 block break-all text-xs text-slate-400"
        >
          {{ inherited }}
        </span>
      </span>
      <span v-if="error" class="input-state text-rose-300">
        {{ $t('error') }}
      </span>
      <span v-else-if="required" class="input-state text-amber-200">
        {{ $t('required') }}
      </span>
      <span v-else class="input-state text-slate-400">
        {{
          model === undefined
            ? inherited === undefined
              ? $t('default')
              : $t('fromSource')
            : $t('configured')
        }}
      </span>
    </summary>
    <div class="space-y-2 border-t border-slate-700/60 px-3 py-3">
      <CredentialPicker
        v-if="field.saved_credential"
        v-model="model"
        :label="field.label"
      />
      <WorkflowValue
        v-else
        :key="editorRevision"
        v-model="model"
        embedded
        :field="field"
        :choices="choices"
        :picked="picked"
        :binding-label="bindingLabel"
        :error="error"
      />
      <AppButton
        variant="plain"
        v-if="(clearLabel || inherited !== undefined) && model !== undefined"
        type="button"
        class="device-action text-xs"
        @click="clearValue"
      >
        {{ clearLabel || $t('useSourceSetting') }}
      </AppButton>
      <AppButton
        variant="plain"
        v-if="removable"
        type="button"
        class="secondary"
        @click="emit('remove')"
      >
        {{ $t('removeField') }}
      </AppButton>
    </div>
  </details>
</template>

<style scoped>
.input-row {
  border: 1px solid rgb(71 85 105 / 0.55);
  border-radius: 0.5rem;
}
.input-row[open] {
  background: rgb(var(--overlay-rgb) / 0.02);
}
.input-summary {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.6rem 0.75rem;
  cursor: pointer;
  font-size: 0.8rem;
}
.input-summary::-webkit-details-marker {
  display: none;
}
.input-summary::after {
  content: '';
  width: 0.38rem;
  height: 0.38rem;
  margin-right: 0.1rem;
  flex: none;
  border-right: 1px solid #94a3b8;
  border-bottom: 1px solid #94a3b8;
  transform: rotate(-45deg);
}
.input-row[open] > .input-summary::after {
  transform: rotate(45deg);
}
.input-state {
  margin-left: auto;
  font-size: 0.7rem;
  white-space: nowrap;
}
</style>
