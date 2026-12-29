<script setup lang="ts">
const { t } = useI18n();
const open = ref(false);
const loading = ref(false);
const resetting = ref(false);
const twoFactorEnabled = ref(false);
const password = ref('');
const code = ref('');
const confirmation = ref('');
const error = ref('');
const canReset = computed(() =>
  confirmation.value === 'RESET' && Boolean(password.value) &&
  (!twoFactorEnabled.value || Boolean(code.value)),
);

async function openConfirmation() {
  loading.value = true;
  error.value = '';
  try {
    const status = await $fetch<{ enabled: boolean }>('/api/auth/2fa', { cache: 'no-store' });
    twoFactorEnabled.value = status.enabled;
    open.value = true;
  } catch (failure) {
    error.value = apiErrorMessage(failure, t('factoryReset.failed'));
  } finally {
    loading.value = false;
  }
}

function dismiss() {
  if (resetting.value) return;
  open.value = false;
  password.value = '';
  code.value = '';
  confirmation.value = '';
  error.value = '';
}

async function reset() {
  if (resetting.value || !canReset.value) return;
  resetting.value = true;
  error.value = '';
  try {
    await $fetch('/api/settings/factory-reset', {
      method: 'POST',
      body: { password: password.value, code: code.value, confirmation: confirmation.value },
    });
    window.location.replace('/setup');
  } catch (failure) {
    error.value = apiErrorMessage(failure, t('factoryReset.failed'));
    code.value = '';
    resetting.value = false;
  }
}
</script>

<template>
  <AppCard as="section" variant="plain" class="panel">
    <AppText as="h2" variant="heading">{{ $t('factoryReset.title') }}</AppText>
    <p class="mt-3 text-sm text-slate-400">{{ $t('factoryReset.description') }}</p>
    <AppButton class="mt-5" variant="danger" :disabled="loading || resetting" @click="openConfirmation">
      {{ $t('factoryReset.action') }}
    </AppButton>
    <p v-if="error && !open" role="alert" class="mt-3 text-sm text-rose-300">{{ error }}</p>

    <AppDialog :open="open" :label="$t('factoryReset.title')" alert @dismiss="dismiss">
      <form class="w-[min(28rem,calc(100vw-2rem))] space-y-4 p-5" @submit.prevent="reset">
        <AppText as="h2" variant="heading">{{ $t('factoryReset.title') }}</AppText>
        <p class="text-sm">{{ $t('factoryReset.warning') }}</p>
        <AppInput v-model="password" :label="$t('password')" type="password"
          autocomplete="current-password" maxlength="256" required :disabled="resetting" />
        <AppInput v-if="twoFactorEnabled" v-model="code" :label="$t('twoFactor.codeOrRecovery')"
          autocomplete="one-time-code" maxlength="64" required :disabled="resetting" />
        <AppInput v-model="confirmation" :label="$t('factoryReset.confirmation')"
          autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="5" required :disabled="resetting" />
        <p v-if="error" role="alert" class="text-sm text-rose-300">{{ error }}</p>
        <div class="flex flex-wrap justify-end gap-2">
          <AppButton :disabled="resetting" @click="dismiss">{{ $t('cancel') }}</AppButton>
          <AppButton type="submit" variant="danger" :disabled="resetting || !canReset">
            {{ $t(resetting ? 'factoryReset.resetting' : 'factoryReset.action') }}
          </AppButton>
        </div>
      </form>
    </AppDialog>
  </AppCard>
</template>
