<script setup lang="ts">
import type { FieldChoice, Binding } from '~/utils/workflow';
import type { useWorkflowEditorContext } from '~/composables/useWorkflowEditor';
type ComparisonRow = ReturnType<
  typeof useWorkflowEditorContext
>['comparisonRows']['value'][number];

defineOptions({ name: 'WorkflowComparisonRow' });
defineProps<{
  row: ComparisonRow;
  inputs: Record<string, unknown>;
  ruleRemovable: boolean;
  choices: FieldChoice[];
  picked?: Binding | null;
  bindingLabel: (binding: Binding) => string | undefined;
  errors: Record<string, string>;
  comparisonOptions: { value: string; label: string }[];
  caseRemovable: boolean;
}>();
const emit = defineEmits<{
  caseName: [name: string];
  removeCase: [id: string];
  removeRule: [id: string];
  input: [name: string, value: unknown];
  comparison: [value: string];
  invalidate: [];
}>();
</script>

<template>
  <div class="workflow-condition-card">
    <div v-if="row.case || row.rule" class="workflow-comparison-case-header">
      <AppInput
        variant="plain"
        v-if="row.case"
        :model-value="row.case.name"
        class="field-control"
        maxlength="60"
        :aria-label="$t('caseName', [row.number])"
        :placeholder="$t('caseValue', [row.number])"
        @update:model-value="emit('caseName', String($event))"
        @input="emit('invalidate')"
      />
      <span v-else class="text-sm font-medium">
        {{ $t('rule') }} {{ row.number }}
      </span>
      <AppButton
        variant="plain"
        v-if="row.case"
        type="button"
        class="workflow-button workflow-button-danger workflow-comparison-remove"
        :disabled="!caseRemovable"
        :aria-label="$t('removeCaseValue', [row.number])"
        :title="$t('removeCaseValue', [row.number])"
        @click="emit('removeCase', row.case.id)"
      >
        <span aria-hidden="true">×</span>
      </AppButton>
      <AppButton
        variant="plain"
        v-else-if="ruleRemovable"
        type="button"
        class="workflow-button workflow-button-danger workflow-comparison-remove"
        :aria-label="$t('removeRuleValue', [row.number])"
        :title="$t('removeRuleValue', [row.number])"
        @click="emit('removeRule', row.rule.id)"
      >
        <span aria-hidden="true">×</span>
      </AppButton>
    </div>
    <div
      class="workflow-comparison-row"
      :class="{ 'workflow-comparison-row-with-left': row.left }"
    >
      <WorkflowValue
        v-if="row.left"
        embedded
        compact
        :field="row.left"
        :model-value="inputs[row.left.name]"
        :choices="choices"
        :picked="picked"
        :binding-label="bindingLabel"
        :error="errors[row.left.name]"
        @update:model-value="emit('input', row.left.name, $event)"
      />
      <div class="workflow-condition-operator space-y-1">
        <span
          class="flex min-h-8 items-center text-xs font-medium text-slate-200"
        >
          {{ $t('comparison') }}
        </span>
        <AppSelect
          class="workflow-comparison-select"
          :model-value="row.comparison.comparison || 'eq'"
          :label="
            row.case
              ? $t('caseComparison', [row.number])
              : row.rule
                ? $t('ruleValueComparison', [row.number])
                : $t('comparison')
          "
          :options="comparisonOptions"
          @update:model-value="emit('comparison', $event)"
        />
      </div>
      <WorkflowValue
        embedded
        compact
        :field="row.right"
        :model-value="inputs[row.right.name]"
        :choices="choices"
        :picked="picked"
        :binding-label="bindingLabel"
        :error="errors[row.right.name]"
        @update:model-value="emit('input', row.right.name, $event)"
      />
    </div>
  </div>
</template>
