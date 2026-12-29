<script setup lang="ts">
defineProps<{
  newer: boolean;
  older: boolean;
  browsing: boolean;
  busy: boolean;
}>();
defineEmits<{ navigate: [direction: 'newer' | 'older' | 'latest'] }>();
</script>

<template>
  <div class="flex flex-wrap items-center gap-2 py-2">
    <AppButton class="history-control" :disabled="busy || !newer" @click="$emit('navigate', 'newer')">
      {{ $t('historyNewer') }}
    </AppButton>
    <AppButton class="history-control" :disabled="busy || !older" @click="$emit('navigate', 'older')">
      {{ $t('historyLoadOlder') }}
    </AppButton>
    <AppButton v-if="browsing" class="history-control" :disabled="busy" @click="$emit('navigate', 'latest')">
      {{ $t('historyBackLatest') }}
    </AppButton>
  </div>
</template>
