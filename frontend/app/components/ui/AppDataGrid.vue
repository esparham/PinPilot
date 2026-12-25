<script setup lang="ts">
import { computed, ref } from 'vue';
import AppScrollArea from './AppScrollArea.vue';
import AppTable, {
  type TableColumn,
  type TableRow,
  type TableSort,
} from './AppTable.vue';

const props = defineProps<{
  label?: string;
  columns?: TableColumn[];
  rows?: TableRow[];
  emptyText?: string;
}>();
const columns = computed(() =>
  (props.columns ?? []).map((column) => ({
    ...column,
    key: column.key ?? column.field ?? column.label,
  })),
);
function cell(row: TableRow, key: string) {
  return row.cells ? row.cells[key] : row[key];
}
const order = ref<TableSort>();
const sorted = computed(() => {
  const sort = order.value;
  if (
    !sort ||
    !columns.value.some((column) => column.key === sort.key && column.sortable)
  )
    return props.rows ?? [];
  return [...(props.rows ?? [])].sort((a, b) => {
    const left = cell(a, sort.key);
    const right = cell(b, sort.key);
    if (left == null || right == null)
      return Number(left == null) - Number(right == null);
    const result =
      typeof left === 'number' && typeof right === 'number'
        ? left - right
        : String(left).localeCompare(String(right), undefined, {
            numeric: true,
          });
    return sort.descending ? -result : result;
  });
});

function sortBy(key: string) {
  order.value = {
    key,
    descending: order.value?.key === key && !order.value.descending,
  };
}
</script>

<template>
  <AppScrollArea>
    <AppTable
      :aria-label="label"
      :columns="columns"
      :rows="sorted"
      :sort="order"
      :empty-text="emptyText"
      sortable
      @sort="sortBy($event.key)"
    >
      <template
        v-for="column in columns"
        :key="column.key"
        #[`cell-${column.key}`]="cell"
      >
        <slot :name="column.key" v-bind="cell">
          <slot v-bind="cell">{{ cell.value }}</slot>
        </slot>
      </template>
      <template v-if="$slots.empty" #empty><slot name="empty" /></template>
    </AppTable>
  </AppScrollArea>
</template>
