<script setup lang="ts">
const { t } = useI18n();

/**
 * One node of the response tree, recursing into children.
 *
 * A separate component rather than a render function inside JsonTree: templates
 * can reference themselves by filename, which keeps this readable and avoids the
 * dual-script-block trick that Nuxt's SFC compiler handles badly.
 *
 * Two ways to pick a node. Click the key for that exact value (``users[0].name``),
 * or click "each" for the wildcard form (``users[*].name``), which is the shape
 * most APIs actually return and the one an automation usually wants. The
 * wildcard is carried down the tree as ``wildcardBase``, so a field nested three
 * levels inside an array still resolves to a single fan-out path.
 */
const props = withDefaults(
  defineProps<{
    parentPath: string;
    nodeKey: string | number;
    value: any;
    isIndex?: boolean;
    depth?: number;
    mapped?: string[];
    expanded?: Record<string, boolean>;
    /** Wildcard path of the nearest enclosing array, e.g. ``users[*]``. */
    wildcardBase?: string;
  }>(),
  {
    isIndex: false,
    depth: 0,
    mapped: () => [],
    expanded: () => ({}),
    wildcardBase: '',
  },
);

const emit = defineEmits<{
  pick: [path: string, value: any, type: string];
  toggle: [path: string, depth: number];
}>();

const path = computed(() => {
  if (props.isIndex) return `${props.parentPath}[${props.nodeKey}]`;
  const safe = /^[A-Za-z_][A-Za-z0-9_]*$/.test(String(props.nodeKey));
  return safe
    ? props.parentPath
      ? `${props.parentPath}.${props.nodeKey}`
      : String(props.nodeKey)
    : `${props.parentPath}[${JSON.stringify(props.nodeKey)}]`;
});

const type = computed(() => {
  const value = props.value;
  if (value === null) return 'null';
  if (Array.isArray(value)) return 'array';
  if (typeof value === 'object') return 'object';
  if (typeof value === 'number')
    return Number.isInteger(value) ? 'integer' : 'number';
  return typeof value;
});

const expandable = computed(
  () => props.value !== null && typeof props.value === 'object',
);
const open = computed(() => {
  // Keyed by this node's own path. ``props.path`` does not exist (the prop is
  // ``parentPath``), so reading it made every toggle a no-op past the default
  // expand depth.
  const explicit = props.expanded[path.value];
  return explicit !== undefined ? explicit : props.depth < 2;
});
const isMapped = computed(() => (props.mapped || []).includes(path.value));

/**
 * This node's fan-out path, or '' when there is nothing to fan out over.
 *
 * An array fans out over its own items. A scalar only has a wildcard form when
 * it sits inside an array, where the wildcard comes from the enclosing array.
 */
const wildcardPath = computed(() => {
  if (Array.isArray(props.value)) return `${path.value}[*]`;
  if (!props.wildcardBase) return '';
  if (props.isIndex) return props.wildcardBase;
  const safe = /^[A-Za-z_][A-Za-z0-9_]*$/.test(String(props.nodeKey));
  return safe
    ? `${props.wildcardBase}.${props.nodeKey}`
    : `${props.wildcardBase}[${JSON.stringify(props.nodeKey)}]`;
});

const wildcardMapped = computed(
  () =>
    !!wildcardPath.value && (props.mapped || []).includes(wildcardPath.value),
);

/** What children inherit so the wildcard survives nesting. */
const childWildcardBase = computed(() => {
  if (Array.isArray(props.value)) return `${path.value}[*]`;
  return wildcardPath.value || props.wildcardBase;
});

const children = computed(() => {
  if (!expandable.value) return [];
  if (Array.isArray(props.value)) {
    return props.value
      .slice(0, 8)
      .map((item, index) => ({ key: index, value: item, isIndex: true }));
  }
  return Object.entries(props.value).map(([key, item]) => ({
    key,
    value: item,
    isIndex: false,
  }));
});

const preview = computed(() => {
  const value = props.value;
  if (type.value === 'array') return `[${t('itemCount', value.length)}]`;
  if (type.value === 'object') {
    const keys = Object.keys(value);
    return `{${t('fieldCount', keys.length)}}`;
  }
  if (type.value === 'string')
    return value.length > 60 ? `"${value.slice(0, 60)}…"` : `"${value}"`;
  if (type.value === 'null') return 'null';
  return String(value);
});
</script>

<template>
  <div class="json-node">
    <div
      class="json-row"
      :class="(isMapped || wildcardMapped) && 'json-row-mapped'"
    >
      <AppButton
        variant="plain"
        type="submit"
        v-if="expandable"
        class="json-caret"
        :class="open && 'json-caret-open'"
        :aria-label="open ? $t('collapse') : $t('expand')"
        @click.stop="emit('toggle', path, depth)"
      >
        ▸
      </AppButton>
      <span v-else class="json-caret" />
      <AppButton
        variant="plain"
        type="submit"
        class="json-pick"
        :title="$t('useValue', [path])"
        @click="emit('pick', path, value, type)"
      >
        <span class="json-key">{{ nodeKey }}</span>
        <span class="json-type" :class="`json-type-${type}`">{{ type }}</span>
        <span class="json-preview">{{ preview }}</span>
      </AppButton>
      <AppButton
        variant="plain"
        type="submit"
        v-if="wildcardPath && wildcardPath !== path"
        class="json-fanout"
        :class="wildcardMapped && 'json-fanout-mapped'"
        :title="$t('useEveryItemValue', [wildcardPath])"
        @click.stop="emit('pick', wildcardPath, value, 'array')"
      >
        {{ $t('each') }}
      </AppButton>
      <span v-if="isMapped || wildcardMapped" class="json-mapped-flag">
        {{ $t('mapped') }}
      </span>
    </div>
    <div v-if="expandable && open" class="json-children">
      <JsonNode
        v-for="child in children"
        :key="String(child.key)"
        :parent-path="path"
        :node-key="child.key"
        :value="child.value"
        :is-index="child.isIndex"
        :depth="depth + 1"
        :mapped="mapped"
        :expanded="expanded"
        :wildcard-base="childWildcardBase"
        @pick="(p, v, t) => emit('pick', p, v, t)"
        @toggle="(p, d) => emit('toggle', p, d)"
      />
    </div>
  </div>
</template>
