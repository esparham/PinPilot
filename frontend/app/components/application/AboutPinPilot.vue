<script setup lang="ts">
import gpioZeroLicenseText from '~/assets/licenses/gpiozero.txt?raw'

const { repositoryUrl, licenseText } = useAppConfig()
const { data: health } = useLazyFetch<{ version?: string }>('/api/health', { server: false })
</script>

<template>
  <div class="space-y-4">
    <header>
      <AppText variant="plain" as="h3" class="section-title">{{ $t('aboutPinPilot') }}</AppText>
      <AppText variant="plain" v-if="health?.version" class="mt-1 text-sm text-slate-400">{{ $t('aboutPinPilotVersion', { version: health.version }) }}</AppText>
    </header>
    <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">{{ $t('aboutPinPilotDescription') }}</AppText>
    <ul class="list-disc space-y-2 pl-5 text-sm leading-relaxed text-slate-400">
      <li>{{ $t('aboutPinPilotHardware') }}</li>
      <li>{{ $t('aboutPinPilotAutomations') }}</li>
    </ul>
    <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">{{ $t('aboutPinPilotLicense') }}</AppText>
    <AppLink variant="plain" v-if="/^https?:\/\//i.test(repositoryUrl)" :href="repositoryUrl" class="secondary inline-flex">
      {{ $t('sourceRepository') }}
    </AppLink>
    <details class="text-sm">
      <summary class="cursor-pointer">MIT License</summary>
      <pre class="mt-3 max-h-56 overflow-auto whitespace-pre-wrap break-words text-xs leading-relaxed" tabindex="0">{{ licenseText }}</pre>
    </details>
    <details class="text-sm">
      <summary class="cursor-pointer">GPIO Zero (BSD-3-Clause)</summary>
      <pre class="mt-3 max-h-56 overflow-auto whitespace-pre-wrap break-words text-xs leading-relaxed" tabindex="0">{{ gpioZeroLicenseText }}</pre>
    </details>
  </div>
</template>
