<script setup lang="ts">
import type { FormDesign } from '~/utils/forms';
import { apiErrorMessage } from '~/utils/errorHelp';

definePageMeta({ layout: 'bare' });
const { t } = useI18n();
useHead({ meta: [{ name: 'referrer', content: 'no-referrer' }, { name: 'robots', content: 'noindex, nofollow' }] });

type PublishedDesign = Omit<FormDesign, 'access'>;
const form = ref<PublishedDesign>();
const answers = ref<Record<string, unknown>>({});
const version = ref('');
const busy = ref(true);
const received = ref(false);
const needsSignIn = ref(false);
const error = ref('');
let link: Record<string, string> = {};

async function load() {
  const target = link;
  busy.value = true;
  error.value = '';
  needsSignIn.value = false;
  try {
    const result = await $fetch<{ form: PublishedDesign; version: string }>('/api/forms/respond', {
      method: 'POST', body: target,
    });
    if (target !== link) return;
    form.value = result.form;
    version.value = result.version;
  } catch (problem: any) {
    if (target !== link) return;
    needsSignIn.value = problem.status === 401;
    error.value = apiErrorMessage(problem, t('forms.unavailable'));
  } finally {
    if (target === link) busy.value = false;
  }
}

async function submit() {
  if (busy.value || received.value) return;
  const target = link;
  busy.value = true;
  error.value = '';
  try {
    await $fetch('/api/forms/respond', { method: 'POST', body: { ...target, version: version.value, answers: answers.value } });
    if (target === link) received.value = true;
  } catch (problem: any) {
    if (target !== link) return;
    needsSignIn.value = problem.status === 401;
    error.value = apiErrorMessage(problem, t('forms.requestFailed'));
  } finally {
    if (target === link) busy.value = false;
  }
}

function openLink() {
  const params = new URLSearchParams(window.location.hash.slice(1));
  link = Object.fromEntries(['invite', 'workflow', 'key'].flatMap((key) => params.has(key) ? [[key, params.get(key)!]] : []));
  form.value = undefined;
  answers.value = {};
  received.value = false;
  void load();
}

onMounted(() => {
  openLink();
  window.addEventListener('hashchange', openLink);
});
onBeforeUnmount(() => window.removeEventListener('hashchange', openLink));
</script>

<template>
  <main class="mx-auto max-w-2xl px-5 py-12 sm:py-20">
    <section class="space-y-6 rounded-2xl border border-white/10 bg-panel/95 p-6 sm:p-9">
      <h1 class="text-3xl font-semibold">{{ form?.title || $t('forms.form') }}</h1>
      <p v-if="received" role="status" class="text-lg">{{ $t('forms.received') }}</p>
      <template v-else>
        <p v-if="busy && !form" role="status">{{ $t('forms.loading') }}</p>
        <p v-if="error" role="alert" class="text-sm text-rose-300">{{ error }}</p>
        <div v-if="needsSignIn" class="flex flex-wrap items-center gap-3">
          <a href="/login" target="_blank" rel="noopener noreferrer" class="workflow-button">{{ $t('forms.signIn') }}</a>
          <AppButton type="button" class="workflow-button" @click="load">{{ $t('forms.tryAgain') }}</AppButton>
        </div>
        <AppForm v-else-if="form" class="space-y-6" @submit.prevent="submit">
          <p v-if="form.description" class="whitespace-pre-wrap text-sm">{{ form.description }}</p>
          <fieldset class="space-y-6" :disabled="busy">
            <RespondentFields :design="form" v-model="answers" />
            <AppButton type="submit" class="workflow-button workflow-button-accent" :disabled="busy">{{ $t('forms.submit') }}</AppButton>
          </fieldset>
        </AppForm>
      </template>
    </section>
  </main>
</template>
