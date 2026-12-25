<script setup lang="ts">
const { t } = useI18n();

/**
 * Clickable JSON tree. Replaces the flat path dropdown that made picking a
 * response field guesswork: you see the shape, the types, and the array
 * fan-out affordance inline, and clicking a node emits its path.
 */
const props = withDefaults(
  defineProps<{
    data: any;
    /** Paths already mapped, so the tree can mark them. */
    mapped?: string[];
    /** Depth to auto-expand. */
    expandDepth?: number;
  }>(),
  { mapped: () => [], expandDepth: 2 },
);

const emit = defineEmits<{ pick: [path: string, value: any, type: string] }>();

const expanded = ref<Record<string, boolean>>({});

function toggle(path: string, depth: number) {
  const current = expanded.value[path];
  const isOpen = current !== undefined ? current : depth < props.expandDepth;
  expanded.value = { ...expanded.value, [path]: !isOpen };
}

function pick(path: string, value: any, type: string) {
  emit('pick', path, value, type);
}

const rootType = computed(() => {
  const value = props.data;
  if (value === null) return 'null';
  if (Array.isArray(value)) return 'array';
  if (typeof value === 'object') return 'object';
  return typeof value;
});

const rootEntries = computed(() => {
  if (props.data === null || typeof props.data !== 'object') return [];
  if (Array.isArray(props.data)) {
    return props.data
      .slice(0, 8)
      .map((item, index) => ({ key: index, value: item, isIndex: true }));
  }
  return Object.entries(props.data).map(([key, item]) => ({
    key,
    value: item,
    isIndex: false,
  }));
});

const rootPreview = computed(() => {
  const value = props.data;
  if (Array.isArray(value)) return `[${t('itemCount', value.length)}]`;
  if (value !== null && typeof value === 'object') {
    const keys = Object.keys(value);
    return `{${t('fieldCount', keys.length)}}`;
  }
  return String(value);
});
</script>

<template>
  <div class="json-tree">
    <div class="json-row json-row-root">
      <span class="json-caret" />
      <AppButton
        variant="plain"
        type="submit"
        class="json-pick"
        :title="$t('useTheWholeResponse')"
        @click="pick('', data, rootType)"
      >
        <span class="json-key">{{ $t('response') }}</span>
        <span class="json-type" :class="`json-type-${rootType}`">
          {{ rootType }}
        </span>
        <span class="json-preview">{{ rootPreview }}</span>
      </AppButton>
    </div>
    <JsonNode
      v-for="entry in rootEntries"
      :key="String(entry.key)"
      parent-path=""
      :node-key="entry.key"
      :value="entry.value"
      :is-index="entry.isIndex"
      :depth="0"
      :mapped="mapped"
      :expanded="expanded"
      :wildcard-base="Array.isArray(data) ? '[*]' : ''"
      @pick="pick"
      @toggle="toggle"
    />
  </div>
</template>
