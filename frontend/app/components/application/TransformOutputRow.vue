<script setup lang="ts">
defineOptions({ name: 'TransformOutputRow' });
defineProps<{ outputKey: string; value: unknown; nameOverride?: string }>();
const emit = defineEmits<{ rename: [name: string] }>();
</script>

<template>
  <div class="min-w-0 space-y-2">
    <AppText variant="plain" as="label" class="field-label max-w-sm">
      {{ $t('outputName') }}
      <AppInput
        variant="plain"
        type="text"
        class="field-control font-mono"
        :aria-label="$t('outputNameForValue', [outputKey])"
        :value="nameOverride ?? outputKey"
        :placeholder="outputKey"
        @input="emit('rename', ($event.target as HTMLInputElement).value)"
      />
    </AppText>
    <AppText
      variant="plain"
      v-if="nameOverride?.trim() && nameOverride?.trim() !== outputKey"
      class="wrap-anywhere text-[11px] text-slate-400"
    >
      {{ $t('javascriptKey') }}
      <code>{{ outputKey }}</code>
    </AppText>
    <ResultValue :value="value" class="max-h-40 wrap-anywhere" />
  </div>
</template>
