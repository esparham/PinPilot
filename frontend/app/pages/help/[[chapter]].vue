<script setup lang="ts">
import { chapters, searchGuide } from '~/help/guide'

definePageMeta({
  layout: 'bare',
  validate: route => !route.params.chapter || chapters.some(chapter => chapter.slug === route.params.chapter),
})

const { t } = useI18n()
const route = useRoute()
const appMark = useAppMark()
const query = ref('')
const chapter = computed(() => chapters.find(item => item.slug === route.params.chapter))
const searching = computed(() => !!query.value.trim())
const results = computed(() => searchGuide(query.value))
watch(() => route.fullPath, () => { query.value = '' })
useHead(() => ({ title: `${chapter.value?.title || t('helpGuide.title')} · PinPilot` }))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 pb-14 sm:px-7">
    <header class="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 py-4">
      <NuxtLink to="/help" class="flex items-center gap-2 font-semibold">
        <img :src="appMark" alt="" class="size-8">
        {{ $t('helpGuide.title') }}
      </NuxtLink>
      <NuxtLink to="/" class="secondary">{{ $t('helpGuide.openApp') }}</NuxtLink>
    </header>

    <div class="grid min-w-0 items-start gap-8 pt-6 lg:grid-cols-[15rem_minmax(0,1fr)]">
      <aside class="min-w-0 space-y-5 lg:sticky lg:top-4 lg:max-h-[calc(100dvh-2rem)] lg:overflow-y-auto">
        <label class="block text-sm font-medium">
          {{ $t('helpGuide.search') }}
          <input v-model="query" type="search" class="field-control" :placeholder="$t('helpGuide.placeholder')">
        </label>
        <details v-if="chapter" class="detail lg:hidden">
          <summary class="text-sm font-semibold">{{ $t('helpGuide.topics') }}</summary>
          <nav :aria-label="$t('helpGuide.topics')" lang="en" class="mt-2 grid gap-1 sm:grid-cols-2">
            <NuxtLink v-for="item in chapters" :key="item.slug" :to="`/help/${item.slug}`" class="help-topic">
              {{ item.title }}
            </NuxtLink>
          </nav>
        </details>
        <nav v-if="chapter" :aria-label="$t('helpGuide.topics')" class="hidden lg:block">
          <p class="mb-2 text-sm font-semibold">{{ $t('helpGuide.topics') }}</p>
          <ul lang="en" class="space-y-1">
            <li v-for="item in chapters" :key="item.slug">
              <NuxtLink :to="`/help/${item.slug}`" class="help-topic">{{ item.title }}</NuxtLink>
            </li>
          </ul>
        </nav>
      </aside>

      <main class="panel min-w-0">
        <section v-if="searching">
          <h1 class="text-2xl font-semibold">{{ $t('helpGuide.results') }}</h1>
          <p class="mt-4 text-sm text-slate-400" role="status">
            {{ results.length ? $t('helpGuide.matches', results.length) : $t('helpGuide.noMatches') }}
          </p>
          <ul v-if="results.length" lang="en" class="mt-4 divide-y divide-white/10">
            <li v-for="result in results" :key="result.href" class="py-3">
              <NuxtLink :to="result.href" class="help-link font-semibold" @click="query = ''">
                {{ result.title }}<template v-if="result.heading"> › {{ result.heading }}</template>
              </NuxtLink>
              <p v-if="result.snippet" class="mt-1 text-sm leading-relaxed text-slate-400">{{ result.snippet }}</p>
            </li>
          </ul>
        </section>

        <template v-else-if="chapter">
          <nav v-if="chapter.outline.length" class="mb-6 rounded-xl border border-white/10 p-4" :aria-label="$t('helpGuide.onPage')">
            <p class="mb-2 text-sm font-semibold">{{ $t('helpGuide.onPage') }}</p>
            <ul lang="en" class="flex flex-wrap gap-x-4 gap-y-2 text-sm">
              <li v-for="heading in chapter.outline" :key="heading.anchor">
                <a class="help-link" :href="`#${heading.anchor}`">{{ heading.title }}</a>
              </li>
            </ul>
          </nav>
          <article lang="en" class="guide-article" v-html="chapter.html" />
        </template>

        <div v-else lang="en" class="guide-article">
          <h1>PinPilot Help</h1>
          <p>Set up your first automation, look up a workspace feature, or build your own plugin.</p>
          <ul>
            <li v-for="item in chapters" :key="item.slug"><NuxtLink :to="`/help/${item.slug}`">{{ item.title }}</NuxtLink></li>
          </ul>
        </div>
      </main>
    </div>
  </div>
</template>

<style>
.help-topic { display: block; border-radius: .5rem; padding: .35rem .5rem; font-size: .875rem; }
.help-topic:hover, .help-topic[aria-current="page"] { background: rgb(var(--overlay-rgb) / .08); }
.help-link, .guide-article a { color: var(--active-ink); text-decoration: underline; text-underline-offset: .2em; }
.guide-article { line-height: 1.65; overflow-wrap: anywhere; }
.guide-article > * + * { margin-top: 1rem; }
.guide-article :is(h1, h2, h3) { line-height: 1.25; font-weight: 650; scroll-margin-top: 1rem; }
.guide-article h1 { font-size: clamp(1.65rem, 3vw, 2.25rem); }
.guide-article h2 { margin-top: 2rem; font-size: 1.4rem; }
.guide-article h3 { margin-top: 1.4rem; font-size: 1.15rem; }
.guide-article :is(ul, ol) { padding-inline-start: 1.5rem; }
.guide-article ul { list-style: disc; }
.guide-article ol { list-style: decimal; }
.guide-article li + li { margin-top: .3rem; }
.guide-article li p + p { margin-top: .4rem; }
.guide-article code { border-radius: .25rem; background: var(--color-control); padding: .1rem .25rem; font-size: .9em; }
.guide-article pre { overflow-x: auto; border-radius: .65rem; background: var(--color-control); padding: .85rem; }
.guide-article pre code { padding: 0; }
.guide-article img { width: 100%; height: auto; border-radius: .7rem; border: 1px solid rgb(var(--overlay-rgb) / .18); }
.guide-article p:has(> img) + p { margin-top: .5rem; font-size: .875rem; }
</style>
