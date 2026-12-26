<script setup lang="ts">
import gpioZeroLicenseText from '~/assets/licenses/gpiozero.txt?raw';

const { repositoryUrl, licenseText } = useAppConfig();
const { data: health } = useLazyFetch<{ version?: string }>('/api/health', {
  server: false,
});
const releasesUrl = 'https://github.com/esparham/PinPilot/releases';
const { data: releases } = useLazyFetch<{ tag_name: string }[]>(
  'https://api.github.com/repos/esparham/PinPilot/releases?per_page=1',
  { server: false, credentials: 'omit', timeout: 5000, retry: 0 },
);
const releaseTag = computed(() => releases.value?.[0]?.tag_name);
const sourceCommit = computed(
  () => /^\d+\.\d+\.\d+\+git\.([a-f0-9]+)$/.exec(health.value?.version ?? '')?.[1],
);
</script>

<template>
  <div class="space-y-4">
    <header>
      <AppText variant="plain" as="h3" class="section-title">
        {{ $t('aboutPinPilot') }}
      </AppText>
      <AppLink
        variant="plain"
        :href="releaseTag ? `${releasesUrl}/tag/${encodeURIComponent(releaseTag)}` : releasesUrl"
        class="mt-1 inline-block text-sm underline"
      >
        {{
          releaseTag
            ? $t('aboutLatestPublishedRelease', { tag: releaseTag })
            : $t('aboutGitHubReleases')
        }}
      </AppLink>
      <AppText
        variant="plain"
        v-if="health?.version"
        class="mt-1 text-sm text-slate-400"
      >
        {{
          sourceCommit
            ? $t('aboutSourceCommit', { commit: sourceCommit })
            : $t('aboutPinPilotVersion', { version: health.version })
        }}
      </AppText>
    </header>
    <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">
      {{ $t('aboutPinPilotDescription') }}
    </AppText>
    <ul class="list-disc space-y-2 pl-5 text-sm leading-relaxed text-slate-400">
      <li>{{ $t('aboutPinPilotHardware') }}</li>
      <li>{{ $t('aboutPinPilotAutomations') }}</li>
    </ul>
    <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">
      {{ $t('aboutPinPilotLicense') }}
    </AppText>
    <AppLink
      variant="plain"
      v-if="/^https?:\/\//i.test(repositoryUrl)"
      :href="repositoryUrl"
      class="secondary inline-flex"
    >
      {{ $t('sourceRepository') }}
    </AppLink>
    <details class="text-sm">
      <summary class="cursor-pointer">MIT License</summary>
      <pre
        class="mt-3 max-h-56 overflow-auto whitespace-pre-wrap break-words text-xs leading-relaxed"
        tabindex="0"
        >{{ licenseText }}</pre>
    </details>
    <AppText variant="plain" as="h4" class="font-semibold">
      {{ $t('aboutThirdPartyLicenses') }}
    </AppText>
    <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">
      {{ $t('aboutThirdPartyDescription') }}
    </AppText>
    <ul class="list-disc space-y-2 pl-5 text-sm">
      <li>
        <a href="/licenses/frontend-dependencies.txt" class="underline">
          {{ $t('aboutFrontendLicenses') }}
        </a>
      </li>
      <li>
        <a href="/licenses/backend-dependencies.txt" class="underline">
          {{ $t('aboutBackendLicenses') }}
        </a>
      </li>
      <li>
        <a href="/licenses/atkinson-hyperlegible-next.txt" class="underline">
          Atkinson Hyperlegible Next (OFL-1.1)
        </a>
      </li>
      <li>
        <a href="/licenses/ibm-plex-sans.txt" class="underline">
          IBM Plex Sans (OFL-1.1)
        </a>
      </li>
    </ul>
    <details class="text-sm">
      <summary class="cursor-pointer">GPIO Zero (BSD-3-Clause)</summary>
      <pre
        class="mt-3 max-h-56 overflow-auto whitespace-pre-wrap break-words text-xs leading-relaxed"
        tabindex="0"
        >{{ gpioZeroLicenseText }}</pre>
    </details>
    <section
      class="rounded-lg border border-amber-400/30 p-4 text-sm leading-relaxed"
    >
      <AppText variant="plain" as="h4" class="mb-2 font-semibold">
        {{ $t('safetyDisclaimerTitle') }}
      </AppText>
      <AppText variant="plain">{{ $t('safetyDisclaimer') }}</AppText>
    </section>
  </div>
</template>
