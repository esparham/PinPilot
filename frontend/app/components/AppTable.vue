<script lang="ts">
export type TableColumn = { key: string; label: string; sortable?: boolean }
export type TableRow = { id: string | number; cells: Record<string, string | number | boolean | null> }
export type TableSort = { key: string; descending: boolean }
</script>

<script setup lang="ts">
import AppButton from './AppButton.vue'

defineProps<{
  caption?: string
  columns?: TableColumn[]
  rows?: TableRow[]
  sort?: TableSort
  sortable?: boolean
  emptyText?: string
  variant?: 'plain'
}>()
const emit = defineEmits<{ sort: [column: TableColumn] }>()
</script>

<template>
  <table :class="variant !== 'plain' && 'app-table'">
    <caption v-if="caption || $slots.caption"><slot name="caption">{{ caption }}</slot></caption>
    <template v-if="columns">
      <thead>
        <tr>
          <th v-for="column in columns" :key="column.key" scope="col"
            :aria-sort="sortable && column.sortable && sort?.key === column.key ? (sort.descending ? 'descending' : 'ascending') : undefined">
            <slot :name="'header-' + column.key" :column="column" :sort="sort">
              <AppButton v-if="sortable && column.sortable" variant="ghost" @click="emit('sort', column)">
                {{ column.label }}
                <span v-if="sort?.key === column.key" aria-hidden="true">{{ sort.descending ? '↓' : '↑' }}</span>
              </AppButton>
              <template v-else>{{ column.label }}</template>
            </slot>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="row.id">
          <td v-for="column in columns" :key="column.key">
            <slot :name="'cell-' + column.key" :value="row.cells[column.key]" :row="row" :column="column">
              <slot name="cell" :value="row.cells[column.key]" :row="row" :column="column">{{ row.cells[column.key] }}</slot>
            </slot>
          </td>
        </tr>
        <tr v-if="!rows?.length && columns.length && (emptyText || $slots.empty)">
          <td :colspan="columns.length"><slot name="empty">{{ emptyText }}</slot></td>
        </tr>
      </tbody>
    </template>
    <slot v-else />
    <tfoot v-if="$slots.footer"><slot name="footer" /></tfoot>
  </table>
</template>
