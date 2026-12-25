<script setup lang="ts">
withDefaults(
  defineProps<{
    src?: string;
    kind?: 'image' | 'video' | 'audio';
    alt?: string;
    caption?: string;
    poster?: string;
    label?: string;
  }>(),
  { kind: 'image', alt: '' },
);
</script>

<template>
  <figure class="app-media">
    <slot>
      <video
        v-if="src && kind === 'video'"
        :src="src"
        :poster="poster"
        :aria-label="label"
        controls
        preload="metadata"
      >
        <slot name="tracks" />
      </video>
      <audio
        v-else-if="src && kind === 'audio'"
        :src="src"
        :aria-label="label"
        controls
        preload="metadata"
      />
      <img v-else-if="src" :src="src" :alt="alt" />
    </slot>
    <figcaption v-if="caption || $slots.caption">
      <slot name="caption">{{ caption }}</slot>
    </figcaption>
  </figure>
</template>
