<script setup lang="ts">
withDefaults(
  defineProps<{
    min?: number;
    max?: number;
    step?: number;
    lowerLabel: string;
    upperLabel: string;
    disabled?: boolean;
  }>(),
  { min: 0, max: 100, step: 1 },
);
const range = defineModel<[number, number]>({ required: true });

function update(index: 0 | 1, event: Event) {
  const input = event.target as HTMLInputElement;
  const next = input.valueAsNumber;
  const [lower, upper] = range.value;
  const clamped = index === 0 ? Math.min(next, upper) : Math.max(next, lower);
  if (next !== clamped) input.valueAsNumber = clamped;
  range.value = index === 0 ? [clamped, upper] : [lower, clamped];
}
</script>

<template>
  <div class="app-range-slider">
    <label>
      {{ lowerLabel }}
      <output>{{ range[0] }}</output>
      <input
        type="range"
        :min="min"
        :max="max"
        :step="step"
        :disabled="disabled"
        :value="range[0]"
        :aria-label="lowerLabel"
        @input="update(0, $event)"
      />
    </label>
    <label>
      {{ upperLabel }}
      <output>{{ range[1] }}</output>
      <input
        type="range"
        :min="min"
        :max="max"
        :step="step"
        :disabled="disabled"
        :value="range[1]"
        :aria-label="upperLabel"
        @input="update(1, $event)"
      />
    </label>
  </div>
</template>
