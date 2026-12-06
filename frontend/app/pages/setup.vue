<script setup lang="ts">
definePageMeta({ layout: 'bare' })
import { usePinpilot } from '../composables/usePinpilot'

const { t } = useI18n()

const store = usePinpilot()
const username = ref('admin')
const password = ref('')
const confirm = ref('')
const error = ref('')
const busy = ref(false)
const webSetupEnabled = ref<boolean | null>(null)
onMounted(async () => {
  try {
    const session = await store.checkSession()
    if (!session.setup_required) await navigateTo(session.authenticated ? '/' : '/login')
    else webSetupEnabled.value = session.web_setup_enabled
  } catch {
    error.value = t('couldNotCheckSetupStatusRefreshTo')
  }
})
async function submit() {
  if (password.value !== confirm.value) { error.value = t('passwordsDoNotMatch'); return }
  busy.value = true; error.value = ''
  try { await store.setup(username.value, password.value); await navigateTo('/') }
  catch (e: any) { error.value = e?.data?.detail || e?.message || t('couldNotCreateTheAdministratorAccount') }
  finally { busy.value = false }
}
const appMark = useAppMark()
</script>
<template>
  <main class="grid min-h-screen place-items-center px-5 py-12">
    <section class="w-full max-w-md rounded-3xl border border-white/10 bg-panel/95 p-8 shadow-2xl">
      <div class="mb-8 flex items-center gap-4"><img :src="appMark" alt="" class="size-12 shrink-0"><div><p class="text-xs font-semibold uppercase tracking-[.24em] text-emerald-300">PinPilot</p><h1 class="mt-1 text-2xl font-semibold">{{ $t('firstTimeSetup') }}</h1></div></div>
      <div v-if="webSetupEnabled === false" class="space-y-4 text-sm text-slate-300">
        <p>{{ $t('onThePinpilotServerCreateTheAdministrator') }}</p>
        <code class="block rounded-xl bg-input p-3 text-emerald-200">sudo pinpilot admin init</code>
        <NuxtLink to="/login" class="inline-block text-emerald-300 hover:underline">{{ $t('signInAfterSetup') }}</NuxtLink>
      </div>
      <p v-if="error && webSetupEnabled === null" role="alert" class="text-sm text-rose-300">{{ error }}</p>
      <p v-if="webSetupEnabled" class="mb-6 text-sm leading-relaxed text-slate-400">{{ $t('createTheLocalAdministratorAccount') }}</p>
      <form v-if="webSetupEnabled" class="space-y-4" @submit.prevent="submit"><label class="block text-sm text-slate-300">{{ $t('username') }}<input v-model="username" required minlength="3" maxlength="64" autocomplete="username" class="mt-2 block w-full rounded-xl border border-white/10 bg-input px-4 py-3 text-white outline-none focus:border-emerald-300/50"></label><label class="block text-sm text-slate-300">{{ $t('password') }}<input v-model="password" required type="password" minlength="12" maxlength="256" autocomplete="new-password" class="mt-2 block w-full rounded-xl border border-white/10 bg-input px-4 py-3 text-white outline-none focus:border-emerald-300/50"><span class="mt-1 block text-xs text-slate-500">{{ $t('useAtLeast12Characters') }}</span></label><label class="block text-sm text-slate-300">{{ $t('confirmPassword') }}<input v-model="confirm" required type="password" autocomplete="new-password" class="mt-2 block w-full rounded-xl border border-white/10 bg-input px-4 py-3 text-white outline-none focus:border-emerald-300/50"></label><p v-if="error" class="text-sm text-rose-300">{{ error }}</p><button :disabled="busy" class="w-full rounded-xl bg-emerald-300 px-4 py-3 font-semibold text-slate-950 disabled:opacity-50">{{ busy ? $t('creatingAccount') : $t('createAdminAccount') }}</button></form>
      <NuxtLink to="/help/getting-started" class="mt-5 inline-block text-sm text-emerald-300 underline underline-offset-4">
        {{ $t('helpGuide.title') }}
      </NuxtLink>
    </section>
  </main>
</template>
