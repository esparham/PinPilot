<script setup lang="ts">
const { t } = useI18n();
const { ask } = useAppConfirm();
type Credential = { id: string; name: string };
const { data, status, refresh } = useFetch<Credential[]>('/api/credentials', {
  key: 'credentials',
  server: false,
});
const formOpen = ref(false);
const editing = ref<Credential>();
const busy = ref(false);
const message = ref('');

function openForm(item?: Credential) {
  editing.value = item;
  message.value = '';
  formOpen.value = true;
}

function onSaved() {
  formOpen.value = false;
  void refresh();
}

async function remove(item: Credential) {
  if (
    !(await ask({
      title: t('removeValue', [item.name]),
      description: t('removeCredentialImpact'),
      action: t('remove'),
    }))
  )
    return;
  busy.value = true;
  message.value = '';
  try {
    await $fetch(`/api/credentials/${item.id}`, { method: 'DELETE' });
    await refresh();
  } catch (error: any) {
    message.value = error?.data?.detail || t('couldNotRemoveCredential');
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-4">
      <div class="flex min-w-0 items-start gap-3">
        <span
          class="grid size-10 shrink-0 place-items-center rounded-xl bg-[color-mix(in_srgb,var(--app-accent)_12%,transparent)] text-[var(--app-accent)]"
        >
          <AppIcon name="lock" />
        </span>
        <div>
          <AppText as="h2" variant="heading">{{ $t('credentials') }}</AppText>
          <AppText
            variant="plain"
            class="mt-1 max-w-prose text-sm text-[var(--field-label)]"
          >
            {{ $t('credentialsDescription') }}
          </AppText>
        </div>
      </div>
      <AppButton variant="primary" :disabled="busy" @click="openForm()">
        {{ $t('addCredential') }}
      </AppButton>
    </header>

    <div
      v-if="status === 'error'"
      class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-400/30 p-4"
    >
      <AppText variant="plain" role="alert" class="text-sm">
        {{ $t('couldNotLoadCredentials') }}
      </AppText>
      <AppButton @click="refresh()">{{ $t('refresh') }}</AppButton>
    </div>
    <AppText
      variant="plain"
      v-if="message && !formOpen"
      role="alert"
      class="text-sm text-rose-300"
    >
      {{ message }}
    </AppText>
    <ul
      v-if="data?.length"
      class="divide-y divide-[var(--pp-line,rgb(var(--overlay-rgb)/.16))] rounded-xl border border-[var(--pp-line,rgb(var(--overlay-rgb)/.16))] bg-[var(--color-control)]"
    >
      <CredentialRow
        v-for="item in data"
        :key="item.id"
        :name="item.name"
        :busy="busy"
        @edit="openForm(item)"
        @remove="remove(item)"
      />
    </ul>
    <AppEmptyState
      v-else-if="status === 'success'"
      :title="$t('noSavedCredentials')"
    />
    <AppText
      variant="plain"
      v-else-if="status !== 'error'"
      role="status"
      class="text-sm text-[var(--field-label)]"
    >
      {{ $t('loading') }}
    </AppText>

    <AppModalTransition>
      <CredentialFormModal
        v-if="formOpen"
        :credential="editing"
        @dismiss="formOpen = false"
        @saved="onSaved"
      />
    </AppModalTransition>
  </div>
</template>
