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
  <div class="space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <h3 class="section-title">{{ $t('credentials') }}</h3>
      <button type="button" class="rounded-lg bg-emerald-300 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-emerald-200 disabled:opacity-40"
        :disabled="busy" @click="openForm()">{{ $t('addCredential') }}</button>
    </div>
    <p v-if="status === 'error'" role="alert" class="text-sm text-rose-300">{{ $t('couldNotLoadCredentials') }}
      <button type="button" class="device-action ml-2" @click="refresh()">{{ $t('refresh') }}</button>
    </p>
    <ul v-if="data?.length" class="divide-y divide-white/10">
      <li v-for="item in data" :key="item.id" class="flex flex-wrap items-center justify-between gap-3 py-3">
        <span class="min-w-0 wrap-anywhere text-sm">{{ item.name }}</span>
        <div class="flex gap-2">
          <button type="button" class="device-action" :disabled="busy" @click="openForm(item)">{{ $t('edit') }}</button>
          <button type="button" class="device-action" :disabled="busy" @click="remove(item)">{{ $t('remove') }}</button>
        </div>
      </li>
    </ul>
    <p v-else-if="status === 'success'" class="empty-state">{{ $t('noSavedCredentials') }}</p>
    <p v-if="message && !formOpen" role="alert" class="text-sm text-rose-300">{{ message }}</p>

    <AppModalTransition>
      <AppModal v-if="formOpen" :aria-labelledby="formTitle" class="panel w-full max-w-md" @dismiss="!busy && closeForm()">
        <form class="space-y-4" @submit.prevent="save">
          <h4 :id="formTitle" class="section-title">{{ $t(editing ? 'editCredential' : 'addCredential') }}</h4>
          <label class="field-label">{{ $t('credentialName') }}
            <input v-model="name" required maxlength="100" class="field-control" autocomplete="off" :disabled="busy" data-modal-focus>
          </label>
          <label class="field-label">{{ $t('credentialSecret') }}
            <input v-model="secret" type="password" :required="!editing" maxlength="16384" class="field-control"
              autocomplete="new-password" :disabled="busy">
          </label>
          <p v-if="editing" class="text-xs text-slate-400">{{ $t('credentialRotationHint') }}</p>
          <p v-if="message" role="alert" class="text-sm text-rose-300">{{ message }}</p>
          <div class="flex justify-end gap-2">
            <button type="button" class="rounded-lg border border-white/15 px-4 py-2 text-sm text-slate-200 hover:bg-white/5 disabled:opacity-40"
              :disabled="busy" @click="closeForm()">{{ $t('cancel') }}</button>
            <button type="submit" class="rounded-lg bg-emerald-300 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-emerald-200 disabled:opacity-40"
              :disabled="busy || !name.trim()">{{ $t('save') }}</button>
          </div>
        </form>
      </AppModal>
    </AppModalTransition>
  </div>
</template>
