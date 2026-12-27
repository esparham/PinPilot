<script setup lang="ts">
import MarkdownIt from 'markdown-it';
import gpioZeroLicenseText from '~/assets/licenses/gpiozero.txt?raw';

interface GitHubRelease {
  tag_name: string;
  published_at: string;
  body: string | null;
}

const { locale } = useI18n();
const { repositoryUrl, licenseText } = useAppConfig();
const { data: health } = useLazyFetch<{ version?: string }>('/api/health', {
  server: false,
});
const releasesUrl = 'https://github.com/esparham/PinPilot/releases';
const { data: releases, status: releasesStatus } = useLazyFetch<GitHubRelease[]>(
  'https://api.github.com/repos/esparham/PinPilot/releases?per_page=10',
  { server: false, credentials: 'omit', timeout: 5000, retry: 0 },
);
const releaseTag = computed(() => releases.value?.[0]?.tag_name);
const markdown = new MarkdownIt({ html: false, linkify: true }).disable('image');
markdown.validateLink = (url) => /^https:\/\//i.test(url);

function releaseUrl(tag: string) {
  return `${releasesUrl}/tag/${encodeURIComponent(tag)}`;
}

const changelog = computed(() => {
  const dateFormat = new Intl.DateTimeFormat(locale.value, {
    dateStyle: 'medium',
    timeZone: 'UTC',
  });
  return (releases.value ?? []).map((release) => ({
    tag: release.tag_name,
    publishedAt: release.published_at,
    date: dateFormat.format(new Date(release.published_at)),
    notes: markdown.render(release.body?.trim() ?? ''),
    url: releaseUrl(release.tag_name),
  }));
});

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
        :href="releaseTag ? releaseUrl(releaseTag) : releasesUrl"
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
    <section aria-labelledby="about-changelog" class="space-y-2">
      <AppText id="about-changelog" variant="plain" as="h4" class="font-semibold">
        {{ $t('aboutChangelog') }}
      </AppText>
      <div v-if="changelog.length" class="divide-y divide-white/10">
        <details
          v-for="(release, index) in changelog"
          :key="release.tag"
          :open="index === 0"
          class="py-2 text-sm"
        >
          <summary class="cursor-pointer rounded-sm">
            <span class="font-semibold">{{ release.tag }}</span>
            <time :datetime="release.publishedAt" class="ms-2 text-slate-400">
              {{ release.date }}
            </time>
            <span
              v-if="health?.version === release.tag.replace(/^v/, '')"
              class="ms-2 text-slate-300"
            >
              {{ $t('aboutChangelogInstalled') }}
            </span>
          </summary>
          <div class="mt-2 space-y-2 ps-4">
            <div v-if="release.notes" class="release-notes" v-html="release.notes" />
            <AppLink v-else variant="plain" :href="release.url" class="underline">
              {{ $t('aboutChangelogViewOnGitHub', { tag: release.tag }) }}
            </AppLink>
          </div>
        </details>
      </div>
      <p v-else class="text-sm text-slate-400" role="status">
        {{
          $t(
            releasesStatus === 'error'
              ? 'aboutChangelogUnavailable'
              : releasesStatus === 'success'
                ? 'aboutChangelogEmpty'
                : 'aboutChangelogLoading',
          )
        }}
      </p>
    </section>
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

<style scoped>
.release-notes {
  overflow-wrap: anywhere;
}

.release-notes :deep(> * + *) {
  margin-block-start: 0.5rem;
}

.release-notes :deep(:is(h1, h2, h3, h4, h5, h6)) {
  font-weight: 600;
}

.release-notes :deep(ul),
.release-notes :deep(ol) {
  padding-inline-start: 1.25rem;
}

.release-notes :deep(ul) {
  list-style: disc;
}

.release-notes :deep(ol) {
  list-style: decimal;
}

.release-notes :deep(a) {
  text-decoration: underline;
}

.release-notes :deep(pre) {
  overflow-x: auto;
}
</style>
