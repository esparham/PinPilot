<script setup lang="ts">
import { computed, useId } from 'vue'

const props = defineProps<{ label: string; tabs: { value: string; label: string }[] }>()
const value = defineModel<string>({ required: true })
const id = useId()
const active = computed(() => Math.max(0, props.tabs.findIndex(tab => tab.value === value.value)))

function move(event: KeyboardEvent, index: number) {
  const count = props.tabs.length
  const rtl = getComputedStyle(event.currentTarget as HTMLElement).direction === 'rtl'
  const next = {
    ArrowLeft: (index + (rtl ? 1 : count - 1)) % count,
    ArrowRight: (index + (rtl ? count - 1 : 1)) % count,
    Home: 0,
    End: count - 1,
  }[event.key]
  if (next === undefined) return
  event.preventDefault()
  value.value = props.tabs[next]!.value
  document.getElementById(`${id}-tab-${next}`)?.focus()
}
</script>

<template>
  <div>
    <div class="app-tab-list" role="tablist" :aria-label="label">
      <button v-for="(tab, index) in tabs" :id="`${id}-tab-${index}`" :key="tab.value"
        type="button" class="device-action" role="tab" :aria-selected="index === active"
        :aria-controls="`${id}-panel-${index}`" :tabindex="index === active ? 0 : -1"
        @click="value = tab.value" @keydown="move($event, index)">
        {{ tab.label }}
      </button>
      <div v-if="$slots.actions" class="app-tab-actions">
        <slot name="actions" />
      </div>
    </div>
    <div v-for="(tab, index) in tabs" v-show="index === active" :id="`${id}-panel-${index}`" :key="tab.value"
      role="tabpanel" :aria-labelledby="`${id}-tab-${index}`" tabindex="0">
      <slot :name="tab.value" />
    </div>
  </div>
</template>
