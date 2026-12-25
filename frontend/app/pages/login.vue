<script setup lang="ts">
definePageMeta({ layout: 'bare' });
import { usePinpilot } from '../composables/usePinpilot';
import { apiErrorMessage } from '~/utils/errorHelp';

const { t } = useI18n();

const store = usePinpilot();
const username = ref('');
const password = ref('');
const code = ref('');
const twoFactor = ref(false);
const codeInput = ref<{ focus: () => void }>();
const error = ref('');
const busy = ref(false);
onMounted(async () => {
  try {
    const s = await store.checkSession();
    if (s.setup_required) await navigateTo('/setup');
    else if (s.authenticated) await navigateTo('/');
  } catch {}
});
async function submit() {
  busy.value = true;
  error.value = '';
  try {
    if (!(await store.login(username.value, password.value, code.value))) {
      twoFactor.value = true;
      await nextTick();
      codeInput.value?.focus();
      return;
    }
    password.value = '';
    code.value = '';
    await navigateTo('/');
  } catch (e: any) {
    code.value = '';
    error.value = apiErrorMessage(e, t('couldNotSignIn'));
  } finally {
    busy.value = false;
  }
}
const appMark = useAppMark();
function back() {
  twoFactor.value = false;
  password.value = '';
  code.value = '';
  error.value = '';
}
</script>
<template>
  <main class="grid min-h-screen place-items-center px-5 py-12">
    <section
      class="w-full max-w-md rounded-3xl border border-white/10 bg-panel/95 p-8 shadow-2xl"
    >
      <div class="mb-8 flex items-center gap-4">
        <img :src="appMark" alt="" class="size-12 shrink-0" />
        <div>
          <AppText
            variant="plain"
            class="text-xs font-semibold uppercase tracking-[.24em] text-emerald-300"
          >
            PinPilot
          </AppText>
          <AppText variant="plain" as="h1" class="mt-1 text-2xl font-semibold">
            {{ $t('welcomeBack') }}
          </AppText>
        </div>
      </div>
      <AppText variant="plain" class="mb-6 text-sm text-slate-400">
        {{ $t('signInToManageYourDevicesAnd') }}
      </AppText>
      <AppForm variant="plain" class="space-y-4" @submit.prevent="submit">
        <template v-if="!twoFactor">
          <AppInput
            v-model="username"
            :label="$t('username')"
            required
            autocomplete="username"
            :disabled="busy"
          />
          <AppInput
            v-model="password"
            :label="$t('password')"
            required
            type="password"
            autocomplete="current-password"
            :disabled="busy"
          />
        </template>
        <template v-else>
          <AppText variant="plain" class="text-sm text-slate-300">
            {{ $t('twoFactor.loginHint') }}
          </AppText>
          <AppInput
            ref="codeInput"
            v-model="code"
            :label="$t('twoFactor.codeOrRecovery')"
            required
            autocomplete="one-time-code"
            autocapitalize="off"
            spellcheck="false"
            maxlength="64"
            :disabled="busy"
          />
          <AppButton
            type="button"
            variant="neutral"
            :disabled="busy"
            @click="back"
          >
            {{ $t('twoFactor.back') }}
          </AppButton>
        </template>
        <AppText
          variant="plain"
          v-if="error"
          role="alert"
          class="text-sm text-rose-300"
        >
          {{ error }}
        </AppText>
        <AppButton
          variant="plain"
          type="submit"
          :disabled="busy"
          class="w-full rounded-xl bg-emerald-300 px-4 py-3 font-semibold text-slate-950 disabled:opacity-50"
        >
          {{ busy ? $t('signingIn') : $t('signIn') }}
        </AppButton>
      </AppForm>
      <details v-if="twoFactor" class="mt-6 space-y-3 text-sm text-slate-400">
        <summary class="cursor-pointer text-emerald-300">
          {{ $t('twoFactor.lostAuthenticator') }}
        </summary>
        <AppText variant="plain">{{ $t('twoFactor.lostHint') }}</AppText>
        <code
          class="block break-words rounded-xl bg-input p-3 text-xs text-slate-200"
        >
          sudo pinpilot admin reset-2fa --yes
        </code>
      </details>
      <details class="mt-6 space-y-3 text-sm text-slate-400">
        <summary class="cursor-pointer text-emerald-300">
          {{ $t('forgotYourPassword') }}
        </summary>
        <AppText variant="plain">
          {{ $t('runThisCommandInATerminalOn') }}
        </AppText>
        <code
          class="block break-words rounded-xl bg-input p-3 text-xs text-slate-200"
        >
          sudo pinpilot admin reset-password
        </code>
        <AppText variant="plain">
          {{ $t('forADevelopmentCheckoutRunFromThe') }}
        </AppText>
        <code
          class="block break-words rounded-xl bg-input p-3 text-xs text-slate-200"
        >
          .venv/bin/python -m backend.cli admin reset-password
        </code>
      </details>
      <NuxtLink
        to="/help/getting-started"
        class="mt-5 inline-block text-sm text-emerald-300 underline underline-offset-4"
      >
        {{ $t('helpGuide.title') }}
      </NuxtLink>
    </section>
  </main>
</template>
