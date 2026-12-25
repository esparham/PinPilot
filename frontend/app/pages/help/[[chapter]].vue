<script setup lang="ts">
import type { ShjLanguage } from '@speed-highlight/core';
import { chapters, searchGuide } from '~/help/guide';

definePageMeta({
  layout: 'bare',
  validate: (route) =>
    !route.params.chapter ||
    chapters.some((chapter) => chapter.slug === route.params.chapter),
});

const { t } = useI18n();
const route = useRoute();
const appMark = useAppMark();
const query = ref('');
const chapter = computed(() =>
  chapters.find((item) => item.slug === route.params.chapter),
);
const searching = computed(() => !!query.value.trim());
const results = computed(() => searchGuide(query.value));
const article = useTemplateRef<HTMLElement>('article');

watch(
  [article, chapter],
  async ([content], _, onCleanup) => {
    const blocks = content?.querySelectorAll<HTMLElement>('code[data-grammar]');
    if (!blocks?.length) return;

    let cancelled = false;
    onCleanup(() => {
      cancelled = true;
    });
    try {
      const { highlightText } = await import('@speed-highlight/core');
      await Promise.all(
        [...blocks].map(async (block) => {
          const code = await highlightText(
            block.textContent || '',
            block.dataset.grammar as ShjLanguage,
            false,
          );
          if (!cancelled) block.innerHTML = code;
        }),
      );
    } catch {
      // The renderer provides readable plain code before the highlighter loads.
    }
  },
  { flush: 'post' },
);

watch(
  () => route.fullPath,
  () => {
    query.value = '';
  },
);
useHead(() => ({
  title: `${chapter.value?.title || t('helpGuide.title')} · PinPilot`,
}));
</script>

<template>
  <div class="help-guide mx-auto max-w-[88rem] px-4 pb-16 sm:px-8">
    <header
      class="help-header flex flex-wrap items-center justify-between gap-3 border-b py-4 sm:py-5"
    >
      <NuxtLink
        to="/help"
        class="flex items-center gap-3 text-lg font-semibold"
      >
        <img :src="appMark" alt="" class="size-8" />
        {{ $t('helpGuide.title') }}
      </NuxtLink>
      <NuxtLink to="/overview" class="help-open-app">
        {{ $t('helpGuide.openApp') }}
      </NuxtLink>
    </header>

    <div
      class="grid min-w-0 items-start gap-6 pt-6 sm:pt-8 lg:grid-cols-[14rem_minmax(0,1fr)] lg:gap-10"
    >
      <aside
        class="help-sidebar min-w-0 space-y-5 lg:sticky lg:top-4 lg:max-h-[calc(100dvh-2rem)] lg:overflow-y-auto"
      >
        <AppText variant="plain" as="label" class="block text-sm font-medium">
          {{ $t('helpGuide.search') }}
          <AppInput
            variant="plain"
            v-model="query"
            type="search"
            class="field-control"
            :placeholder="$t('helpGuide.placeholder')"
          />
        </AppText>
        <details v-if="chapter" class="help-mobile-topics lg:hidden">
          <summary>{{ $t('helpGuide.topics') }}</summary>
          <nav :aria-label="$t('helpGuide.topics')">
            <HelpChapterList sidebar class="mt-2 grid gap-1 sm:grid-cols-2" />
          </nav>
        </details>
        <nav
          v-if="chapter"
          :aria-label="$t('helpGuide.topics')"
          class="hidden lg:block"
        >
          <AppText variant="plain" class="help-nav-label">
            {{ $t('helpGuide.topics') }}
          </AppText>
          <HelpChapterList sidebar />
        </nav>
      </aside>

      <main class="min-w-0">
        <section
          class="mb-6 max-w-[54rem] rounded-lg border border-amber-400/30 p-4 text-sm leading-relaxed"
        >
          <AppText variant="plain" as="h2" class="mb-2 font-semibold">
            {{ $t('safetyDisclaimerTitle') }}
          </AppText>
          <AppText variant="plain">{{ $t('safetyDisclaimer') }}</AppText>
        </section>
        <section v-if="searching" class="help-surface help-search">
          <AppText variant="plain" as="h1" class="help-title">
            {{ $t('helpGuide.results') }}
          </AppText>
          <AppText
            variant="plain"
            class="help-muted mt-3 text-sm"
            role="status"
          >
            {{
              results.length
                ? $t('helpGuide.matches', results.length)
                : $t('helpGuide.noMatches')
            }}
          </AppText>
          <ul v-if="results.length" lang="en" class="help-results mt-5">
            <HelpSearchResult
              v-for="result in results"
              :key="result.href"
              :href="result.href"
              :heading="result.heading"
              :title="result.title"
              :snippet="result.snippet"
              @select="query = ''"
            />
          </ul>
        </section>

        <div v-else-if="chapter" class="help-chapter">
          <div class="help-surface help-reading">
            <AppText
              variant="plain"
              as="h1"
              :id="chapter.titleAnchor"
              lang="en"
              class="help-title"
            >
              {{ chapter.title }}
            </AppText>
            <details
              v-if="chapter.outline.length"
              class="help-outline-compact xl:hidden"
            >
              <summary>{{ $t('helpGuide.onPage') }}</summary>
              <ul lang="en">
                <li v-for="heading in chapter.outline" :key="heading.anchor">
                  <AppLink
                    variant="plain"
                    class="help-link"
                    :href="`#${heading.anchor}`"
                  >
                    {{ heading.title }}
                  </AppLink>
                </li>
              </ul>
            </details>
            <article
              ref="article"
              lang="en"
              :aria-labelledby="chapter.titleAnchor"
              class="guide-article"
              v-html="chapter.html"
            />
          </div>
          <nav
            v-if="chapter.outline.length"
            class="help-outline hidden xl:block"
            :aria-label="$t('helpGuide.onPage')"
          >
            <AppText variant="plain" class="help-nav-label">
              {{ $t('helpGuide.onPage') }}
            </AppText>
            <ul lang="en">
              <li v-for="heading in chapter.outline" :key="heading.anchor">
                <AppLink variant="plain" :href="`#${heading.anchor}`">
                  {{ heading.title }}
                </AppLink>
              </li>
            </ul>
          </nav>
        </div>

        <div
          v-else
          lang="en"
          class="help-surface help-reading guide-article help-index"
        >
          <AppText variant="plain" as="h1" class="help-title">
            PinPilot Help
          </AppText>
          <AppText variant="plain">
            Set up your first automation, look up a workspace feature, or build
            your own plugin.
          </AppText>
          <HelpChapterList />
        </div>
      </main>
    </div>
  </div>
</template>

<style>
.help-guide {
  --help-rule: rgb(var(--overlay-rgb) / 0.16);
  --help-muted: var(--color-slate-400);
  color: var(--page-ink);
}
.help-header {
  border-color: var(--help-rule);
}
.help-open-app {
  border: 1px solid var(--help-rule);
  border-radius: 0.55rem;
  padding: 0.5rem 0.85rem;
  background: var(--color-panel);
  font-size: 0.875rem;
  font-weight: 600;
}
.help-open-app:hover {
  border-color: var(--brand);
}
.help-sidebar {
  font-size: 0.9375rem;
}
.help-sidebar .field-control {
  font-size: 0.9375rem;
}
.help-nav-label {
  margin-bottom: 0.625rem;
  color: var(--help-muted);
  font-size: 0.8125rem;
  font-weight: 700;
}
.help-mobile-topics,
.help-outline-compact {
  border: 1px solid var(--help-rule);
  border-radius: 0.625rem;
  background: var(--color-well);
  padding: 0.65rem 0.85rem;
}
:is(.help-mobile-topics, .help-outline-compact) summary {
  font-size: 0.875rem;
  font-weight: 650;
}
.help-outline-compact {
  margin-bottom: 1.5rem;
}
.help-outline-compact ul {
  margin-top: 0.5rem;
  padding-inline-start: 0.2rem;
}
.help-outline-compact li + li {
  margin-top: 0.35rem;
}
.help-surface {
  min-width: 0;
  border: 1px solid var(--help-rule);
  border-radius: 1rem;
  background: var(--color-panel);
  padding: clamp(1.05rem, 3vw, 2.75rem);
}
.help-search,
.help-reading {
  max-width: 54rem;
}
.help-title {
  color: var(--page-ink);
  font-size: clamp(1.9rem, 1.45rem + 1.6vw, 2.9rem);
  font-weight: 720;
  line-height: 1.12;
  letter-spacing: -0.035em;
}
.help-reading > .help-title {
  margin-bottom: 1.35rem;
}
.help-results li + li {
  border-top: 1px solid var(--help-rule);
}
.help-muted {
  color: var(--help-muted);
}
.help-link,
.guide-article a {
  color: var(--active-ink);
  text-decoration: underline;
  text-underline-offset: 0.21em;
}
:is(.help-link, .guide-article a):hover {
  text-decoration-thickness: 0.14em;
}
.help-outline {
  position: sticky;
  top: 2rem;
  max-height: calc(100dvh - 4rem);
  overflow: auto;
  border-inline-start: 1px solid var(--help-rule);
  padding-inline-start: 1rem;
  font-size: 0.875rem;
  line-height: 1.45;
}
.help-outline a {
  display: block;
  padding-block: 0.3rem;
  color: var(--help-muted);
}
.help-outline a:hover {
  color: var(--active-ink);
}
@media (min-width: 80rem) {
  .help-chapter {
    display: grid;
    grid-template-columns: minmax(0, 54rem) 12rem;
    align-items: start;
    gap: 1.75rem;
  }
}
.guide-article {
  color: var(--field-ink);
  font-size: 1.0625rem;
  line-height: 1.74;
  overflow-wrap: anywhere;
}
.guide-article > * + * {
  margin-top: 1.05rem;
}
.guide-article :is(h2, h3) {
  color: var(--page-ink);
  line-height: 1.24;
  font-weight: 680;
  scroll-margin-top: 1.5rem;
}
.guide-article h2 {
  margin-top: 2.6rem;
  border-top: 1px solid var(--help-rule);
  padding-top: 1.3rem;
  font-size: clamp(1.35rem, 1.2rem + 0.55vw, 1.72rem);
  letter-spacing: -0.017em;
}
.guide-article h3 {
  margin-top: 1.65rem;
  font-size: 1.2rem;
  letter-spacing: -0.01em;
}
.guide-article :is(ul, ol) {
  padding-inline-start: 1.35rem;
}
.guide-article ul {
  list-style: disc;
}
.guide-article ol {
  list-style: decimal;
}
.guide-article li::marker {
  color: var(--help-muted);
}
.guide-article li + li {
  margin-top: 0.43rem;
}
.guide-article li :is(ul, ol) {
  margin-top: 0.35rem;
}
.guide-article li p + p {
  margin-top: 0.5rem;
}
.guide-article code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.guide-article :not(pre) > code {
  border: 1px solid var(--help-rule);
  border-radius: 0.3em;
  background: var(--color-well);
  padding: 0.08em 0.3em;
  color: var(--page-ink);
  font-size: 0.86em;
  overflow-wrap: anywhere;
}
.guide-code {
  overflow: hidden;
  border: 1px solid var(--help-rule);
  border-radius: 0.72rem;
  background: var(--color-code);
}
.guide-code figcaption {
  border-bottom: 1px solid var(--help-rule);
  padding: 0.45rem 0.95rem;
  background: var(--color-well);
  color: var(--help-muted);
  font-size: 0.75rem;
  font-weight: 650;
}
.guide-code pre {
  overflow: auto;
  padding: 0.9rem 1rem;
  color: var(--field-ink);
  font-size: 0.875rem;
  line-height: 1.6;
  tab-size: 4;
  white-space: pre;
}
.guide-code pre:focus-visible {
  outline: 2px solid var(--brand);
  outline-offset: -2px;
}
.guide-code :is(.shj-syn-kwd, .shj-syn-type) {
  color: var(--color-violet-300);
}
.guide-code :is(.shj-syn-var, .shj-syn-class) {
  color: var(--color-amber-300);
}
.guide-code :is(.shj-syn-str, .shj-syn-insert) {
  color: var(--syntax-string);
}
.guide-code :is(.shj-syn-num, .shj-syn-func) {
  color: var(--syntax-number);
}
.guide-code .shj-syn-bool {
  color: var(--color-fuchsia-300);
}
.guide-code .shj-syn-cmnt {
  color: var(--syntax-comment);
}
.guide-code :is(.shj-syn-oper, .shj-syn-esc) {
  color: var(--color-sky-300);
}
.guide-article img {
  width: 100%;
  height: auto;
  border-radius: 0.7rem;
  border: 1px solid var(--help-rule);
}
.guide-article p:has(> img) + p {
  margin-top: 0.55rem;
  color: var(--help-muted);
  font-size: 0.9rem;
}
.help-index > ul {
  margin-top: 1.6rem;
}
</style>
