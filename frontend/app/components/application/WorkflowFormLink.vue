<script setup lang="ts">
const props = defineProps<{ path: string; label: string }>();
const inputId = useId();
const origin = ref('');
const copied = ref(false);
const input = ref<{ select: () => void }>();
const url = computed(() => props.path.startsWith('/') ? origin.value + props.path : props.path);
onMounted(() => { origin.value = window.location.origin; });
watch(url, () => { copied.value = false; });
async function copy() {
  try {
    await navigator.clipboard.writeText(url.value);
    copied.value = true;
  } catch {
    input.value?.select();
  }
}
</script>

<template>
  <div class="workflow-toolbar form-link">
    <label :for="inputId" class="field-label">{{ label }}</label>
    <div class="form-link-controls">
      <AppInput ref="input" :id="inputId" :value="url" readonly @focus="input?.select()" />
      <div class="flex flex-wrap gap-2">
        <a class="workflow-button" :href="path" target="_blank" rel="noopener noreferrer">{{ $t('forms.open') }}</a>
        <AppButton type="button" class="workflow-button" @click="copy">{{ $t(copied ? 'forms.copied' : 'forms.copy') }}</AppButton>
      </div>
    </div>
  </div>
</template>

<style scoped>
.form-link {
  display: block;
}
.form-link-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem 1rem;
  margin-block-start: 0.45rem;
}
.form-link-controls :deep(.field-control) {
  flex: 1 1 14rem;
  min-inline-size: min(100%, 14rem);
  margin-block-start: 0;
}
</style>
