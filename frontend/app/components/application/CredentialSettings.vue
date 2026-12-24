<script setup lang="ts">
const { t } = useI18n()
const { ask } = useAppConfirm()
type Credential = { id: string; name: string }
const { data, status, refresh } = useFetch<Credential[]>('/api/credentials', { server: false })
const formOpen = ref(false)
const editing = ref<string>()
const name = ref('')
const secret = ref('')
const busy = ref(false)
const message = ref('')
const formTitle = useId()

function openForm(item?: Credential) {
  editing.value = item?.id
  name.value = item?.name || ''
  secret.value = ''
  message.value = ''
  formOpen.value = true
}

function closeForm() {
  formOpen.value = false
  secret.value = ''
  message.value = ''
}

async function save() {
  busy.value = true
  message.value = ''
  try {
    await $fetch(editing.value ? `/api/credentials/${editing.value}` : '/api/credentials', {
      method: editing.value ? 'PUT' : 'POST',
      body: { name: name.value.trim(), ...(secret.value ? { secret: secret.value } : {}) },
    })
    await refresh()
    closeForm()
  } catch (error: any) {
    message.value = error?.data?.detail || t('couldNotSaveCredential')
  } finally {
    busy.value = false
  }
}

async function remove(item: Credential) {
  if (!await ask({ title: t('removeValue', [item.name]), description: t('removeCredentialImpact'), action: t('remove') })) return
  busy.value = true
  message.value = ''
  try {
    await $fetch(`/api/credentials/${item.id}`, { method: 'DELETE' })
    await refresh()
  } catch (error: any) {
    message.value = error?.data?.detail || t('couldNotRemoveCredential')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-4">
      <div class="flex min-w-0 items-start gap-3">
        <span class="grid size-10 shrink-0 place-items-center rounded-xl bg-[color-mix(in_srgb,var(--app-accent)_12%,transparent)] text-[var(--app-accent)]">
          <AppIcon name="lock" />
        </span>
        <div>
          <AppText as="h2" variant="heading">{{ $t('credentials') }}</AppText>
          <AppText variant="plain" class="mt-1 max-w-prose text-sm text-[var(--field-label)]">{{ $t('credentialsDescription') }}</AppText>
        </div>
      </div>
      <AppButton variant="primary" :disabled="busy" @click="openForm()">{{ $t('addCredential') }}</AppButton>
    </header>

    <div v-if="status === 'error'" class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-400/30 p-4">
      <AppText variant="plain" role="alert" class="text-sm">{{ $t('couldNotLoadCredentials') }}</AppText>
      <AppButton @click="refresh()">{{ $t('refresh') }}</AppButton>
    </div>
    <AppText variant="plain" v-if="message && !formOpen" role="alert" class="text-sm text-rose-300">{{ message }}</AppText>
    <ul v-if="data?.length" class="divide-y divide-[var(--pp-line,rgb(var(--overlay-rgb)/.16))] rounded-xl border border-[var(--pp-line,rgb(var(--overlay-rgb)/.16))] bg-[var(--color-control)]">
      <CredentialRow v-for="item in data" :key="item.id" :name="item.name" :busy="busy" @edit="openForm(item)"
        @remove="remove(item)" />
    </ul>
    <AppEmptyState v-else-if="status === 'success'" :title="$t('noSavedCredentials')" />
    <AppText variant="plain" v-else-if="status !== 'error'" role="status" class="text-sm text-[var(--field-label)]">{{ $t('loading') }}</AppText>

    <AppModalTransition>
      <AppModal v-if="formOpen" :aria-labelledby="formTitle" class="panel w-full max-w-md" @dismiss="!busy && closeForm()">
        <AppForm variant="plain" class="space-y-4" @submit.prevent="save">
          <AppText variant="plain" as="h3" :id="formTitle" class="section-title">{{ $t(editing ? 'editCredential' : 'addCredential') }}</AppText>
          <AppText variant="plain" as="label" class="field-label">{{ $t('credentialName') }}
            <AppInput variant="plain" v-model="name" required maxlength="100" class="field-control" autocomplete="off" :disabled="busy" data-modal-focus />
          </AppText>
          <AppText variant="plain" as="label" class="field-label">{{ $t('credentialSecret') }}
            <AppInput variant="plain" v-model="secret" type="password" :required="!editing" maxlength="16384" class="field-control"
              autocomplete="new-password" :disabled="busy" />
          </AppText>
          <AppText variant="plain" v-if="editing" class="text-xs text-[var(--field-label)]">{{ $t('credentialRotationHint') }}</AppText>
          <AppText variant="plain" v-if="message" role="alert" class="text-sm text-rose-300">{{ message }}</AppText>
          <div class="flex justify-end gap-2">
            <AppButton type="button"
              :disabled="busy" @click="closeForm()">{{ $t('cancel') }}</AppButton>
            <AppButton variant="primary" type="submit"
              :disabled="busy || !name.trim()">{{ $t('save') }}</AppButton>
          </div>
        </AppForm>
      </AppModal>
    </AppModalTransition>
  </div>
</template>
