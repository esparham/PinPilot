<script setup lang="ts">
import AppButton from './AppButton.vue';
import type { TableColumn, TableSort } from './AppTable.vue';

defineOptions({ name: 'AppTableHeaderCell' });
defineProps<{
  column: TableColumn & { key: string };
  sortable?: boolean;
  sort?: TableSort;
}>();
const emit = defineEmits<{ sort: [] }>();
</script>

<template>
  <th
    scope="col"
    :aria-sort="
      sortable && column.sortable && sort?.key === column.key
        ? sort.descending
          ? 'descending'
          : 'ascending'
        : undefined
    "
  >
    <slot>
      <AppButton
        v-if="sortable && column.sortable"
        variant="ghost"
        @click="emit('sort')"
      >
        {{ column.label }}
        <span v-if="sort?.key === column.key" aria-hidden="true">
          {{ sort.descending ? '↓' : '↑' }}
        </span>
      </AppButton>
      <template v-else>{{ column.label }}</template>
    </slot>
  </th>
</template>
