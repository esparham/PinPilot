<script setup lang="ts">
definePageMeta({ layout: 'bare' })
import { usePinpilot } from '../composables/usePinpilot'

const { t } = useI18n()

const store = usePinpilot()
const username = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)
onMounted(async () => { try { const s = await store.checkSession(); if (s.setup_required) await navigateTo('/setup'); else if (s.authenticated) await navigateTo('/') } catch {} })
async function submit() {
  busy.value = true; error.value = ''
  try { await store.login(username.value, password.value); await navigateTo('/') }
  catch (e: any) { error.value = e?.data?.detail || e?.message || t('couldNotSignIn') }
  finally { busy.value = false }
}
const appMark = useAppMark()
</script>
<template>
  <main class="grid min-h-screen place-items-center px-5 py-12">
    <section class="w-full max-w-md rounded-3xl border border-white/10 bg-panel/95 p-8 shadow-2xl">
      <div class="mb-8 flex items-center gap-4"><img :src="appMark" alt="" class="size-12 shrink-0"><div><AppText variant="plain" class="text-xs font-semibold uppercase tracking-[.24em] text-emerald-300">PinPilot</AppText><AppText variant="plain" as="h1" class="mt-1 text-2xl font-semibold">{{ $t('welcomeBack') }}</AppText></div></div>
      <AppText variant="plain" class="mb-6 text-sm text-slate-400">{{ $t('signInToManageYourDevicesAnd') }}</AppText>
      <AppForm variant="plain" class="space-y-4" @submit.prevent="submit"><AppText variant="plain" as="label" class="block text-sm text-slate-300">{{ $t('username') }}<AppInput variant="plain" v-model="username" required autocomplete="username" class="mt-2 block w-full rounded-xl border border-white/10 bg-input px-4 py-3 text-white outline-none focus:border-emerald-300/50" /></AppText><AppText variant="plain" as="label" class="block text-sm text-slate-300">{{ $t('password') }}<AppInput variant="plain" v-model="password" required type="password" autocomplete="current-password" class="mt-2 block w-full rounded-xl border border-white/10 bg-input px-4 py-3 text-white outline-none focus:border-emerald-300/50" /></AppText><AppText variant="plain" v-if="error" class="text-sm text-rose-300">{{ error }}</AppText><AppButton variant="plain" type="submit" :disabled="busy" class="w-full rounded-xl bg-emerald-300 px-4 py-3 font-semibold text-slate-950 disabled:opacity-50">{{ busy ? $t('signingIn') : $t('signIn') }}</AppButton></AppForm>
      <details class="mt-6 space-y-3 text-sm text-slate-400">
        <summary class="cursor-pointer text-emerald-300">{{ $t('forgotYourPassword') }}</summary>
        <AppText variant="plain">{{ $t('runThisCommandInATerminalOn') }}</AppText>
        <code class="block break-words rounded-xl bg-input p-3 text-xs text-slate-200">sudo pinpilot admin reset-password</code>
        <AppText variant="plain">{{ $t('forADevelopmentCheckoutRunFromThe') }}</AppText>
        <code class="block break-words rounded-xl bg-input p-3 text-xs text-slate-200">.venv/bin/python -m backend.cli admin reset-password</code>
      </details>
      <NuxtLink to="/help/getting-started" class="mt-5 inline-block text-sm text-emerald-300 underline underline-offset-4">
        {{ $t('helpGuide.title') }}
      </NuxtLink>
    </section>
  </main>
</template>
