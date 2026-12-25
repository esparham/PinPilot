<script setup lang="ts">
import { errorHelpKind } from '~/utils/errorHelp';

const props = defineProps<{ message: string }>();
const kind = computed(() => errorHelpKind(props.message));
const docs = computed(() =>
  kind.value === 'pull'
    ? 'https://gpiozero.readthedocs.io/en/stable/api_pins.html'
    : ['i2c', 'spi', 'wiring'].includes(kind.value)
      ? 'https://www.raspberrypi.com/documentation/computers/configuration.html'
      : '',
);
</script>

<template>
  <div role="alert" class="min-w-0 wrap-anywhere text-sm text-rose-200">
    <p class="whitespace-pre-wrap">{{ message }}</p>
    <details class="mt-2 text-slate-300">
      <summary class="cursor-pointer text-emerald-300">
        {{ $t('errorHelp.title') }}
      </summary>
      <p class="mt-2 whitespace-pre-wrap">{{ $t(`errorHelp.${kind}`) }}</p>
      <pre
        v-if="kind === 'i2c' || kind === 'spi'"
        class="mt-2 overflow-x-auto rounded bg-inset/40 p-2 text-xs"
      ><code>sudo raspi-config</code></pre>
      <a
        v-if="docs"
        :href="docs"
        target="_blank"
        rel="noopener noreferrer"
        class="mt-2 block text-emerald-300 underline"
      >
        {{ $t('errorHelp.documentation') }}
      </a>
      <NuxtLink
        to="/diagnostics"
        class="mt-2 inline-block text-emerald-300 underline"
      >
        {{ $t('errorHelp.diagnostics') }}
      </NuxtLink>
    </details>
  </div>
</template>
