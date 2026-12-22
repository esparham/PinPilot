<script setup lang="ts">
defineOptions({ name: 'HelpChapterGroup' })
defineProps<{ slug: string; title: string; children: { slug: string; title: string }[]; sidebar?: boolean }>()
</script>

<template>
  <li>
    <NuxtLink :to="`/help/${slug}`" :class="{ 'help-topic': sidebar }">
      {{ title }}
    </NuxtLink>
    <ul v-if="children.length" :class="{ 'help-subtopics ms-3 mt-1 space-y-0.5 ps-2': sidebar }">
      <li v-for="child in children" :key="child.slug">
        <NuxtLink :to="`/help/${child.slug}`" :class="{ 'help-topic': sidebar }">
          {{ child.title }}
        </NuxtLink>
      </li>
    </ul>
  </li>
</template>

<style scoped>
.help-topic {
  display: block;
  border-radius: .5rem;
  padding: .42rem .55rem;
  color: var(--help-muted);
  font-size: .9rem;
  line-height: 1.45;
}
.help-topic:hover { background: rgb(var(--overlay-rgb) / .08); color: var(--page-ink); }
.help-topic[aria-current="page"] { background: rgb(var(--accent-rgb) / .1); color: var(--active-ink); font-weight: 650; }
.help-subtopics { border-inline-start: 1px solid var(--help-rule); }
</style>
