<script setup lang="ts">
import type { HardwareInterface } from '~/composables/usePinpilot'

const props = defineProps<{
  name: string
  hardware: HardwareInterface
  wires?: Record<string, string>
}>()

const pins = computed(() => Array.isArray(props.hardware.pins)
  ? props.hardware.pins.filter(pin => typeof pin?.id === 'string').sort((a, b) => a.position - b.position) : [])
const dual = computed(() => props.hardware.layout === 'dual_inline')
const sides = computed(() => dual.value
  ? [pins.value.slice(0, pins.value.length / 2), pins.value.slice(pins.value.length / 2).reverse()]
  : [pins.value])
</script>

<template>
  <figure class="rounded-xl border border-white/10 bg-inset/30 p-3">
    <figcaption class="mb-2 text-sm font-semibold">{{ name }}</figcaption>
    <div
      class="grid rounded-lg border border-white/10 bg-well p-2 text-xs"
      :class="dual ? 'grid-cols-2 gap-3' : 'grid-cols-1'"
    >
      <ol v-for="(side, index) in sides" :key="index" class="space-y-1">
        <li
          v-for="pin in side" :key="pin.id" class="flex flex-wrap items-baseline gap-x-2 rounded px-2 py-1"
          :class="wires?.[pin.id] ? 'bg-emerald-500/15 text-emerald-200' : 'text-slate-400'"
        >
          <span class="font-mono">{{ pin.position === 1 && dual ? '● ' : '' }}{{ pin.position }}</span>
          <span class="font-semibold">{{ pin.label }}</span>
          <span>{{ $te(`hardwarePinRoles.${pin.role}`) ? $t(`hardwarePinRoles.${pin.role}`) : pin.role }}</span>
          <span v-if="wires?.[pin.id]" class="w-full break-words">↔ {{ wires[pin.id] }}</span>
        </li>
      </ol>
    </div>
  </figure>
</template>
