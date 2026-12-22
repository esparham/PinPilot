<script setup lang="ts">
defineOptions({ name: 'CredentialRow' })
defineProps<{ name: string; busy: boolean }>()
const emit = defineEmits<{ edit: []; remove: [] }>()
</script>

<template>
  <li class="flex flex-wrap items-center justify-between gap-3 py-3">
    <span class="min-w-0 wrap-anywhere text-sm">{{ name }}</span>
    <div class="flex gap-2">
      <AppButton variant="plain" type="button" class="device-action" :disabled="busy" @click="emit('edit')">{{ $t('edit') }}</AppButton>
      <AppButton variant="plain" type="button" class="device-action" :disabled="busy" @click="emit('remove')">{{ $t('remove') }}</AppButton>
    </div>
  </li>
</template>
