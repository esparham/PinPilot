<script setup lang="ts">
import { usePinpilot } from '~/composables/usePinpilot';
import { apiErrorMessage } from '~/utils/errorHelp';

const { t } = useI18n();
const store = usePinpilot();
const { data, status, refresh } = useFetch<{
  enabled: boolean;
  recovery_codes_remaining: number;
}>('/api/auth/2fa', { server: false, cache: 'no-store' });
const password = ref('');
const code = ref('');
const enrollment = ref<{ secret: string; qr_code: string }>();
const recoveryCodes = ref<string[]>([]);
const action = ref<'disable' | 'recovery-codes'>('recovery-codes');
const busy = ref(false);
const message = ref('');

async function submit(operation: string) {
  busy.value = true;
  message.value = '';
  try {
    const result = await $fetch<{
      secret?: string;
      qr_code?: string;
      recovery_codes?: string[];
    }>(`/api/auth/2fa/${operation}`, {
      method: 'POST',
      body: { password: password.value, code: code.value },
    });
    if (operation === 'setup') {
      enrollment.value = { secret: result.secret!, qr_code: result.qr_code! };
    } else {
      enrollment.value = undefined;
      recoveryCodes.value = result.recovery_codes || [];
      password.value = '';
      if (operation !== 'cancel') store.reconnectLive();
    }
    code.value = '';
    await refresh();
  } catch (error: any) {
    code.value = '';
    message.value = apiErrorMessage(error, t('twoFactor.failed'));
  } finally {
    busy.value = false;
  }
}

function downloadCodes() {
  const url = URL.createObjectURL(
    new Blob(
      [
        `PinPilot — ${store.user?.username}\n\n${recoveryCodes.value.join('\n')}\n`,
      ],
      { type: 'text/plain' },
    ),
  );
  const link = document.createElement('a');
  link.href = url;
  link.download = 'pinpilot-recovery-codes.txt';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
</script>

<template>
  <AppBox class="space-y-4">
    <AppText variant="plain" as="h3" class="section-title">
      {{ $t('twoFactor.title') }}
    </AppText>
    <AppText variant="plain" class="text-sm text-slate-400">
      {{ $t('twoFactor.description') }}
    </AppText>
    <AppText
      variant="plain"
      v-if="status === 'pending'"
      class="text-sm text-slate-400"
    >
      {{ $t('loading') }}
    </AppText>
    <AppText
      variant="plain"
      v-else-if="status === 'error'"
      role="alert"
      class="text-sm text-rose-300"
    >
      {{ $t('twoFactor.failed') }}
      <AppButton type="button" variant="neutral" @click="refresh()">
        {{ $t('refresh') }}
      </AppButton>
    </AppText>
    <template v-else-if="data">
      <AppText
        variant="plain"
        class="text-sm font-semibold"
        :class="data.enabled ? 'text-emerald-300' : 'text-slate-300'"
      >
        {{ $t(data.enabled ? 'twoFactor.enabled' : 'twoFactor.disabled') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="data.enabled"
        class="text-sm text-slate-400"
      >
        {{
          $t('twoFactor.remaining', { count: data.recovery_codes_remaining })
        }}
      </AppText>
      <AppBox
        v-if="recoveryCodes.length"
        class="space-y-3 rounded-xl border border-amber-300/30 bg-amber-300/5 p-4"
      >
        <AppText variant="plain" as="h4" class="font-semibold text-amber-200">
          {{ $t('twoFactor.saveCodes') }}
        </AppText>
        <AppText variant="plain" class="text-sm text-slate-300">
          {{ $t('twoFactor.codesHint') }}
        </AppText>
        <AppTextarea
          variant="plain"
          :value="recoveryCodes.join('\n')"
          :aria-label="$t('twoFactor.recoveryCodes')"
          readonly
          rows="10"
          class="field-control font-mono text-xs"
          spellcheck="false"
        />
        <AppBox class="flex flex-wrap gap-2">
          <AppButton type="button" @click="downloadCodes">
            {{ $t('twoFactor.download') }}
          </AppButton>
          <AppButton
            type="button"
            variant="neutral"
            @click="recoveryCodes = []"
          >
            {{ $t('twoFactor.saved') }}
          </AppButton>
        </AppBox>
      </AppBox>
      <AppForm
        v-else
        class="max-w-xl space-y-4"
        @submit.prevent="
          submit(enrollment ? 'enable' : data.enabled ? action : 'setup')
        "
      >
        <template v-if="enrollment">
          <AppText variant="plain" class="text-sm text-slate-300">
            {{ $t('twoFactor.scanHint') }}
          </AppText>
          <AppMedia
            :src="enrollment.qr_code"
            :alt="$t('twoFactor.qrAlt')"
            class="w-64 max-w-full rounded-xl bg-white p-3 [&_img]:w-full"
          />
          <AppInput
            :model-value="enrollment.secret"
            :label="$t('twoFactor.setupKey')"
            readonly
            class="font-mono"
            autocomplete="off"
          />
          <AppText variant="plain" class="text-xs text-slate-400">
            {{ $t('twoFactor.clockHint') }}
          </AppText>
        </template>
        <AppSelect
          v-else-if="data.enabled"
          v-model="action"
          :label="$t('twoFactor.manage')"
          :disabled="busy"
          :options="[
            { value: 'recovery-codes', label: $t('twoFactor.regenerate') },
            { value: 'disable', label: $t('twoFactor.disable') },
          ]"
        />
        <AppInput
          v-model="password"
          :label="$t('password')"
          type="password"
          autocomplete="current-password"
          required
          :disabled="busy"
        />
        <AppInput
          v-if="enrollment || data.enabled"
          v-model="code"
          :label="
            $t(
              enrollment
                ? 'twoFactor.authenticatorCode'
                : 'twoFactor.codeOrRecovery',
            )
          "
          required
          autocomplete="one-time-code"
          autocapitalize="off"
          spellcheck="false"
          maxlength="64"
          :disabled="busy"
        />
        <AppText
          variant="plain"
          v-if="data.enabled"
          class="text-xs text-slate-400"
        >
          {{ $t('twoFactor.changeHint') }}
        </AppText>
        <AppBox class="flex flex-wrap gap-2">
          <AppButton type="submit" :disabled="busy">
            {{
              $t(
                enrollment
                  ? 'twoFactor.enable'
                  : data.enabled
                    ? action === 'disable'
                      ? 'twoFactor.disable'
                      : 'twoFactor.regenerate'
                    : 'twoFactor.start',
              )
            }}
          </AppButton>
          <AppButton
            v-if="enrollment"
            type="button"
            variant="neutral"
            :disabled="busy"
            @click="submit('cancel')"
          >
            {{ $t('cancel') }}
          </AppButton>
        </AppBox>
      </AppForm>
    </template>
    <AppText
      variant="plain"
      v-if="message"
      role="alert"
      class="text-sm text-rose-300"
    >
      {{ message }}
    </AppText>
  </AppBox>
</template>
