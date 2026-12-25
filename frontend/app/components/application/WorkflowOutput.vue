<script setup lang="ts">
import {
  bindingFor,
  bindingKey,
  pathLabel,
  workflowOutputDragType,
  type Binding,
  type OutputPath,
} from '~/utils/workflow';

const { t } = useI18n();

const props = defineProps<{
  step: string;
  value: any;
  path?: OutputPath;
  depth?: number;
  map?: boolean;
  fieldsOnly?: boolean;
  selectedBinding?: string;
}>();
const emit = defineEmits<{ pick: [binding: Binding] }>();
const path = computed(() => props.path || []);
const selected = computed(() =>
  props.selectedBinding === undefined
    ? undefined
    : bindingKey(bindingFor(props.step, path.value)) === props.selectedBinding,
);
const expanded = ref((props.depth || 0) < 2);
const isObject = computed(
  () => props.value !== null && typeof props.value === 'object',
);
const entries = computed(() =>
  !isObject.value
    ? []
    : Array.isArray(props.value)
      ? props.value.slice(0, 100).map((value, index) => [index, value] as const)
      : Object.entries(props.value).slice(0, 100),
);
const label = computed(() =>
  path.value.length ? String(path.value[path.value.length - 1]) : t('output'),
);
const summary = computed(() =>
  isObject.value
    ? Array.isArray(props.value)
      ? `[${t('itemCount', props.value.length)}]`
      : `{${t('fieldCount', Object.keys(props.value).length)}}`
    : typeof props.value === 'string'
      ? props.value.slice(0, 160)
      : String(props.value),
);
function drag(event: DragEvent) {
  event.dataTransfer?.setData(
    workflowOutputDragType,
    JSON.stringify(bindingFor(props.step, path.value)),
  );
}
</script>

<template>
  <div class="min-w-0">
    <div class="flex items-center gap-1 py-0.5 text-xs">
      <AppButton
        variant="plain"
        v-if="isObject"
        type="button"
        class="w-5 shrink-0 text-slate-400"
        :aria-expanded="expanded"
        :aria-label="$t('expandValue', [label])"
        @click="expanded = !expanded"
      >
        {{ expanded ? '▾' : '▸' }}
      </AppButton>
      <span v-else class="w-5 shrink-0" />
      <AppButton
        variant="plain"
        v-if="map"
        type="button"
        class="flex min-w-0 items-center gap-2 rounded px-1 text-left hover:bg-emerald-300/10"
        :aria-pressed="selected"
        :class="{ 'bg-emerald-300/10': selected }"
        :title="$t('useValue', [pathLabel(path) || $t('wholeOutput')])"
        draggable="true"
        @dragstart="drag"
        @click="emit('pick', bindingFor(step, path))"
      >
        <span class="min-w-0 truncate font-medium text-emerald-200">
          {{ label }}
        </span>
        <span
          v-if="!fieldsOnly"
          class="min-w-0 truncate font-mono text-slate-400"
        >
          {{ summary }}
        </span>
      </AppButton>
      <span v-else class="flex min-w-0 gap-2">
        <span
          class="min-w-0 truncate font-medium text-slate-200"
          :title="label"
        >
          {{ label }}
        </span>
        <span class="min-w-0 truncate font-mono text-slate-400">
          {{ summary }}
        </span>
      </span>
    </div>
    <div
      v-if="expanded && (depth || 0) < 16 && entries.length"
      class="ml-2 border-l border-slate-700 pl-1"
    >
      <WorkflowOutput
        v-for="[key, item] in entries"
        :key="key"
        :step="step"
        :value="item"
        :path="[...path, key]"
        :depth="(depth || 0) + 1"
        :map="map"
        :fields-only="fieldsOnly"
        :selected-binding="selectedBinding"
        @pick="emit('pick', $event)"
      />
    </div>
  </div>
</template>
