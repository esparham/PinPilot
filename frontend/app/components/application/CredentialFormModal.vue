<script setup lang="ts">
const props = defineProps<{ credential?: { id: string; name: string } }>();
const emit = defineEmits<{
  dismiss: [];
  saved: [credential: { id: string; name: string }];
}>();
const { t } = useI18n();
const name = ref(props.credential?.name ?? '');
const secret = ref('');
const busy = ref(false);
const message = ref('');
const formTitle = useId();

async function save() {
  if (busy.value) return;
  busy.value = true;
  message.value = '';
  try {
    const id = props.credential?.id;
    const saved = await $fetch<{ id: string; name: string }>(
      id ? `/api/credentials/${id}` : '/api/credentials',
      {
        method: id ? 'PUT' : 'POST',
        body: {
          name: name.value.trim(),
          ...(secret.value ? { secret: secret.value } : {}),
        },
      },
    );
    secret.value = '';
    emit('saved', saved);
  } catch (error: any) {
    message.value = error?.data?.detail || t('couldNotSaveCredential');
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <AppModal
    :aria-labelledby="formTitle"
    class="panel w-full max-w-md"
    @dismiss="!busy && emit('dismiss')"
  >
    <AppForm variant="plain" class="space-y-4" @submit.prevent="save">
      <AppText variant="plain" as="h3" :id="formTitle" class="section-title">
        {{ $t(credential ? 'editCredential' : 'addCredential') }}
      </AppText>
      <AppText variant="plain" as="label" class="field-label">
        {{ $t('credentialName') }}
        <AppInput
          variant="plain"
          v-model="name"
          required
          maxlength="100"
          class="field-control"
          autocomplete="off"
          :disabled="busy"
          data-modal-focus
        />
      </AppText>
      <AppText variant="plain" as="label" class="field-label">
        {{ $t('credentialSecret') }}
        <AppInput
          variant="plain"
          v-model="secret"
          type="password"
          :required="!credential"
          maxlength="16384"
          class="field-control"
          autocomplete="new-password"
          :disabled="busy"
        />
      </AppText>
      <AppText
        variant="plain"
        v-if="credential"
        class="text-xs text-[var(--field-label)]"
      >
        {{ $t('credentialRotationHint') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="message"
        role="alert"
        class="text-sm text-rose-300"
      >
        {{ message }}
      </AppText>
      <div class="flex justify-end gap-2">
        <AppButton type="button" :disabled="busy" @click="emit('dismiss')">
          {{ $t('cancel') }}
        </AppButton>
        <AppButton
          variant="primary"
          type="submit"
          :disabled="busy || !name.trim()"
        >
          {{ $t('save') }}
        </AppButton>
      </div>
    </AppForm>
  </AppModal>
</template>
