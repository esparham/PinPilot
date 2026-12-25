<script setup lang="ts">
import { chapterGroups } from '~/help/guide';

defineProps<{ sidebar?: boolean }>();
</script>

<template>
  <ul lang="en" :class="{ 'space-y-1': sidebar }">
    <HelpChapterGroup
      v-for="group in chapterGroups"
      :key="group.chapter.slug"
      :slug="group.chapter.slug"
      :title="group.chapter.title"
      :children="group.children"
      :sidebar="sidebar"
    />
  </ul>
</template>
