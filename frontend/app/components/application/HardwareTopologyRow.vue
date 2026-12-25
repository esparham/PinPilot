<script setup lang="ts">
defineOptions({ name: 'HardwareTopologyRow' });
defineProps<{
  name: string;
  rails: boolean[];
  last: boolean;
  selected: boolean;
  interfaceDevice: boolean;
  transport: string;
}>();
const emit = defineEmits<{ select: [] }>();
</script>

<template>
  <li class="topology-row">
    <span
      v-for="(show, index) in rails"
      :key="index"
      class="tree-rail"
      :class="{ 'tree-rail-on': show }"
    />
    <span class="tree-branch" :class="{ 'tree-branch-last': last }" />
    <AppButton
      variant="plain"
      type="button"
      class="wiring-node"
      :aria-pressed="selected"
      @click="emit('select')"
    >
      <span
        class="node-symbol"
        :class="interfaceDevice ? 'node-interface' : 'node-device'"
        aria-hidden="true"
      >
        {{ interfaceDevice ? '▤' : '◇' }}
      </span>
      <span class="min-w-0">
        <span class="block break-words text-sm font-semibold">{{ name }}</span>
        <span class="block text-xs text-slate-400">{{ transport }}</span>
      </span>
    </AppButton>
  </li>
</template>
