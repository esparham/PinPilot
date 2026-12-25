<script setup lang="ts">
const { confirmation, finish } = useAppConfirm();
const route = useRoute();
watch(
  () => route.fullPath,
  () => {
    if (confirmation.value) finish(false);
  },
);
onBeforeUnmount(() => {
  if (confirmation.value) finish(false);
});
</script>

<template>
  <AppModalTransition>
    <AppModal
      v-if="confirmation"
      aria-labelledby="confirmation-title"
      :aria-describedby="
        confirmation.description ? 'confirmation-description' : undefined
      "
      class="w-full max-w-md rounded-2xl border border-white/10 bg-dialog p-5 shadow-2xl"
      @dismiss="finish(false)"
    >
      <AppText
        as="h2"
        variant="plain"
        id="confirmation-title"
        class="break-words text-lg font-semibold text-white"
      >
        {{ confirmation.title }}
      </AppText>
      <AppText
        variant="plain"
        v-if="confirmation.description"
        id="confirmation-description"
        class="mt-2 text-sm text-slate-300"
      >
        {{ confirmation.description }}
      </AppText>
      <div class="mt-6 flex flex-wrap justify-end gap-3">
        <AppButton
          variant="plain"
          type="button"
          data-modal-focus
          class="rounded-lg border border-white/15 px-4 py-2 text-sm text-slate-200 hover:bg-white/5"
          @click="finish(false)"
        >
          {{ $t('cancel') }}
        </AppButton>
        <AppButton
          variant="plain"
          type="button"
          class="rounded-lg bg-rose-400 px-4 py-2 text-sm font-semibold text-danger-ink hover:bg-rose-300"
          @click="finish(true)"
        >
          {{ confirmation.action }}
        </AppButton>
      </div>
    </AppModal>
  </AppModalTransition>
</template>
