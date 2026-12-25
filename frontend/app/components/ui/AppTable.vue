<script lang="ts">
export type TableColumn = {
  key?: string;
  field?: string;
  label: string;
  sortable?: boolean;
};
export type TableRow = {
  id?: string | number;
  cells?: Record<string, unknown>;
  [key: string]: unknown;
};
export type TableSort = { key: string; descending: boolean };
</script>

<script setup lang="ts">
import { computed } from 'vue';
import AppTableHeaderCell from './AppTableHeaderCell.vue';

const props = defineProps<{
  caption?: string;
  columns?: TableColumn[];
  rows?: TableRow[];
  sort?: TableSort;
  sortable?: boolean;
  emptyText?: string;
  variant?: 'plain';
}>();
const resolvedColumns = computed(() =>
  (props.columns ?? []).map((column) => ({
    ...column,
    key: column.key ?? column.field ?? column.label,
  })),
);
function cell(row: TableRow, key: string) {
  return row.cells ? row.cells[key] : row[key];
}
const emit = defineEmits<{ sort: [column: TableColumn] }>();
</script>

<template>
  <table :class="variant !== 'plain' && 'app-table'">
    <caption v-if="caption || $slots.caption">
      <slot name="caption">{{ caption }}</slot>
    </caption>
    <template v-if="columns">
      <thead>
        <tr>
          <AppTableHeaderCell
            v-for="column in resolvedColumns"
            :key="column.key"
            :column="column"
            :sortable="sortable"
            :sort="sort"
            @sort="emit('sort', column)"
          >
            <template v-if="$slots['header-' + column.key]" #default>
              <slot
                :name="'header-' + column.key"
                :column="column"
                :sort="sort"
              />
            </template>
          </AppTableHeaderCell>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, index) in rows" :key="row.id ?? index">
          <td v-for="column in resolvedColumns" :key="column.key">
            <slot
              :name="'cell-' + column.key"
              :value="cell(row, column.key)"
              :row="row"
              :column="column"
            >
              <slot
                name="cell"
                :value="cell(row, column.key)"
                :row="row"
                :column="column"
              >
                {{ cell(row, column.key) }}
              </slot>
            </slot>
          </td>
        </tr>
        <tr
          v-if="!rows?.length && columns.length && (emptyText || $slots.empty)"
        >
          <td :colspan="columns.length">
            <slot name="empty">{{ emptyText }}</slot>
          </td>
        </tr>
      </tbody>
    </template>
    <slot v-else />
    <tfoot v-if="$slots.footer">
      <slot name="footer" />
    </tfoot>
  </table>
</template>
