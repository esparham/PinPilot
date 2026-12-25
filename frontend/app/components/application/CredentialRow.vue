<script setup lang="ts">
defineOptions({ name: 'CredentialRow' });
defineProps<{ name: string; busy: boolean }>();
const emit = defineEmits<{ edit: []; remove: [] }>();
</script>

<template>
  <li
    class="flex flex-wrap items-center justify-between gap-x-5 gap-y-2 px-4 py-3"
  >
    <span class="min-w-0 flex-[1_1_12rem] wrap-anywhere text-sm font-medium">
      {{ name }}
    </span>
    <div class="ml-auto flex flex-wrap justify-end gap-2">
      <AppButton type="button" :disabled="busy" @click="emit('edit')">
        {{ $t('edit') }}
      </AppButton>
      <AppButton
        variant="plain"
        type="button"
        class="app-button border-transparent bg-transparent hover:border-rose-400/40"
        :disabled="busy"
        @click="emit('remove')"
      >
        {{ $t('remove') }}
      </AppButton>
    </div>
  </li>
</template>
