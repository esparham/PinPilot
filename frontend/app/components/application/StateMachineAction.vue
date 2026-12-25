<script setup lang="ts">
import type { MachineAction } from '~/utils/stateMachine';
import type { Workflow } from '~/utils/workflow';
const props = defineProps<{ label: string; workflows: Workflow[] }>();
const action = defineModel<MachineAction | null>({ required: true });
const { t } = useI18n();
const emit = defineEmits<{ invalid: [value: boolean] }>();
const invalid = ref(new Set<string>());
const selected = computed(() =>
  props.workflows.find((item) => item.id === action.value?.workflow_id),
);
const options = computed(() => [
  { value: '', label: t('smNoAction') },
  ...props.workflows
    .filter((item) => item.subworkflow)
    .map((item) => ({ value: item.id, label: item.subworkflow!.name })),
]);
const error = ref('');
const values = ref<Record<string, string>>({});
watch(
  () => action.value?.workflow_id,
  () => {
    values.value = Object.fromEntries(
      Object.entries(action.value?.inputs ?? {}).map(([key, value]) => [
        key,
        JSON.stringify(value),
      ]),
    );
    error.value = '';
    invalid.value.clear();
    emit('invalid', false);
  },
  { immediate: true },
);
function change(id: string) {
  action.value = id ? { workflow_id: id, inputs: {} } : null;
}
function input(name: string, value: string) {
  values.value[name] = value;
  if (!action.value) return;
  try {
    if (value.trim()) action.value.inputs[name] = JSON.parse(value);
    else delete action.value.inputs[name];
    invalid.value.delete(name);
  } catch {
    invalid.value.add(name);
  }
  error.value = invalid.value.size ? t('smInvalidJson') : '';
  emit('invalid', !!invalid.value.size);
}
onBeforeUnmount(() => emit('invalid', false));
</script>

<template>
  <div class="machine-field">
    <AppText variant="plain" class="field-label">{{ label }}</AppText>
    <AppSelect
      :label="label"
      :model-value="action?.workflow_id ?? ''"
      :options="options"
      @update:model-value="change"
    />
    <template v-if="action && selected?.subworkflow">
      <AppInput
        v-for="(value, key) in selected.subworkflow.inputs"
        :key="key"
        :label="key"
        :model-value="values[key] ?? ''"
        :placeholder="JSON.stringify(value)"
        @update:model-value="input(key, String($event))"
      />
      <AppText
        v-if="Object.keys(selected.subworkflow.inputs).length"
        variant="plain"
        class="text-xs text-slate-400"
      >
        {{ $t('smBindingHelp') }}
      </AppText>
      <code
        v-if="Object.keys(selected.subworkflow.inputs).length"
        class="block break-all text-xs text-slate-400"
        v-text="
          '{&quot;$ref&quot;:{&quot;step&quot;:&quot;event&quot;,&quot;path&quot;:[&quot;payload&quot;,&quot;value&quot;]}}'
        "
      />
    </template>
    <AppAlert v-if="error" :message="error" urgent />
  </div>
</template>
