<script setup lang="ts">
import MarkdownIt from 'markdown-it';
import gpioZeroLicenseText from '~/assets/licenses/gpiozero.txt?raw';

interface GitHubRelease {
  tag_name: string;
  published_at: string;
  body: string | null;
}

const { locale } = useI18n();
const appMark = useAppMark();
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
  <div class="about-page space-y-4">
    <header class="panel about-hero flex flex-col gap-5 @sm:flex-row @sm:items-start">
      <div class="grid size-16 shrink-0 place-items-center rounded-2xl border border-(--about-border) bg-panel">
        <img :src="appMark" alt="" width="44" height="44" />
      </div>
      <div class="min-w-0">
        <h2 class="text-2xl font-semibold">{{ $t('aboutPinPilot') }}</h2>
        <p
          v-if="health?.version"
          class="mt-2 inline-block max-w-full rounded-lg border border-(--about-border) bg-panel px-2.5 py-1 text-xs font-medium wrap-anywhere"
        >
          {{
            sourceCommit
              ? $t('aboutSourceCommit', { commit: sourceCommit })
              : $t('aboutPinPilotVersion', { version: health.version })
          }}
        </p>
        <p class="mt-3 max-w-prose text-sm leading-relaxed text-slate-400">
          {{ $t('aboutPinPilotDescription') }}
        </p>
        <div class="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-sm">
          <AppLink
            variant="plain"
            :href="releaseTag ? releaseUrl(releaseTag) : releasesUrl"
            class="rounded-lg border border-(--about-border) bg-panel px-3 py-2 font-semibold hover:bg-control"
          >
            {{
              releaseTag
                ? $t('aboutLatestPublishedRelease', { tag: releaseTag })
                : $t('aboutGitHubReleases')
            }}
          </AppLink>
          <AppLink
            v-if="/^https?:\/\//i.test(repositoryUrl)"
            variant="plain"
            :href="repositoryUrl"
            class="underline underline-offset-4"
          >
            {{ $t('sourceRepository') }}
          </AppLink>
        </div>
      </div>
    </header>

    <section aria-labelledby="about-changelog" class="panel">
      <h3 id="about-changelog" class="font-semibold">{{ $t('aboutChangelog') }}</h3>
      <div v-if="changelog.length" class="mt-3 divide-y divide-(--about-border)">
        <details
          v-for="release in changelog"
          :key="release.tag"
          class="py-2.5 text-sm"
        >
          <summary class="cursor-pointer rounded-sm py-1 hover:text-(--brand)">
            <span class="font-semibold">{{ release.tag }}</span>
            <time :datetime="release.publishedAt" class="ms-2 text-slate-400">
              {{ release.date }}
            </time>
            <span
              v-if="health?.version === release.tag.replace(/^v/, '')"
              class="ms-2 font-semibold text-(--brand)"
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
      <p v-else class="mt-3 text-sm text-slate-400" role="status">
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

    <section aria-labelledby="about-licenses" class="panel">
      <h3 id="about-licenses" class="font-semibold">{{ $t('aboutLicenses') }}</h3>
      <p class="mt-1 text-sm leading-relaxed text-slate-400">
        {{ $t('aboutPinPilotLicense') }}
      </p>
      <details class="mt-3 border-t border-(--about-border) pt-3 text-sm">
        <summary class="cursor-pointer rounded-sm font-medium hover:text-(--brand)">MIT License</summary>
        <pre
          class="mt-3 max-h-56 overflow-auto whitespace-pre-wrap wrap-anywhere text-xs leading-relaxed"
          tabindex="0"
        >{{ licenseText }}</pre>
      </details>
      <details class="mt-3 border-t border-(--about-border) pt-3 text-sm">
        <summary class="cursor-pointer rounded-sm font-medium hover:text-(--brand)">
          {{ $t('aboutThirdPartyLicenses') }}
        </summary>
        <div class="mt-3 space-y-3 ps-4">
          <AppText variant="plain" class="text-sm leading-relaxed text-slate-400">
            {{ $t('aboutThirdPartyDescription') }}
          </AppText>
          <ul class="grid gap-2 text-sm @md:grid-cols-2">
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
        </div>
      </details>
    </section>

    <section aria-labelledby="about-safety" class="panel about-safety flex items-start gap-3">
      <AppIcon name="info" class="shrink-0" />
      <div>
        <h3 id="about-safety" class="font-semibold">{{ $t('safetyDisclaimerTitle') }}</h3>
        <p class="mt-1 text-sm leading-relaxed text-slate-400">{{ $t('safetyDisclaimer') }}</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.about-page {
  --about-border: rgb(var(--overlay-rgb) / 0.14);
}

.about-hero {
  padding: clamp(1rem, 5cqi, 2rem);
  background: linear-gradient(125deg, color-mix(in srgb, var(--brand) 13%, var(--color-panel)), var(--color-panel) 75%);
}

.about-safety {
  border-inline-start: 3px solid var(--color-amber-500);
}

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
