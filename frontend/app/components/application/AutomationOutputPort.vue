<script setup lang="ts">
defineProps<{
  label: string
  available?: boolean
  disabled?: boolean
}>()
</script>

<template>
  <AppButton
    variant="plain"
    class="output-port"
    :class="{ 'port-available': available }"
    :disabled="disabled"
    :aria-label="label"
  >
    <span aria-hidden="true">+</span>
  </AppButton>
</template>

<style scoped>
.output-port {
  position: absolute;
  right: 0;
  top: 50%;
  translate: 50% -50%;
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  pointer-events: auto;
  border-radius: 50%;
  touch-action: none;
  cursor: crosshair;
}
.output-port span {
  display: grid;
  place-items: center;
  width: 17px;
  height: 17px;
  border-radius: 50%;
  border: 1.5px solid var(--color-slate-500);
  background: var(--color-raised);
  color: var(--color-slate-200);
  font-size: 14px;
  line-height: 1;
}
.output-port:hover span,
.output-port:focus-visible span,
.port-available span {
  border-color: var(--color-emerald-300);
  color: var(--color-emerald-300);
}
.output-port:disabled {
  cursor: default;
  opacity: 0.55;
}
</style>
