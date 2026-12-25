<script setup lang="ts">
const props = defineProps<{ deviceId: string }>();
const { favoriteIds, toggleFavorite } = useHomeFavorites();
const selected = computed(() => favoriteIds.value.includes(props.deviceId));
</script>

<template>
  <AppButton
    variant="plain"
    type="button"
    class="device-action inline-flex items-center justify-center !text-base !leading-none"
    :class="selected ? '!text-amber-300' : 'hover:!text-amber-300'"
    :aria-pressed="selected"
    :aria-label="$t(selected ? 'home.removeFavorite' : 'home.addFavorite')"
    :title="$t(selected ? 'home.removeFavorite' : 'home.addFavorite')"
    @click.stop="toggleFavorite(deviceId)"
  >
    <span aria-hidden="true">{{ selected ? '★' : '☆' }}</span>
  </AppButton>
</template>
