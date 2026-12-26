<script setup lang="ts">
import CredentialPicker from './CredentialPicker.vue'

interface MqttSettings {
  enabled: boolean
  host: string
  port: number | null
  tls: boolean
  username: string
  password_credential_id: string | null
  source: 'app' | 'host' | 'default'
  has_password: boolean
}

const { t } = useI18n()
const endpoint = '/api/settings/workflow-mqtt'
const saved = ref<MqttSettings>()
const settings = ref<MqttSettings>()
const broker = ref<{ status: string; error: string }>()
const password = ref('')
const removePassword = ref(false)
const busy = ref<'load' | 'test' | 'save' | 'reset'>()
const error = ref('')
const notice = ref('')
function brokerIdentity(config: MqttSettings) {
  return JSON.stringify([config.host.trim(), config.port ?? (config.tls ? 8883 : 1883), config.tls, config.username])
}
const hasSavedPassword = computed(() => saved.value?.has_password && settings.value && !settings.value.password_credential_id
  && brokerIdentity(saved.value) === brokerIdentity(settings.value))
const portInput = computed({
  get: () => settings.value?.port ?? undefined,
  set: (value: string | number | undefined) => {
    if (settings.value) settings.value.port = typeof value === 'number' ? value : null
  },
})
let timer: ReturnType<typeof setInterval> | undefined

function apply(data: MqttSettings) {
  saved.value = data
  settings.value = { ...data }
  password.value = ''
  removePassword.value = false
}

async function refreshStatus() {
  try {
    broker.value = await $fetch('/api/diagnostics/mqtt', { cache: 'no-store', timeout: 5000 })
  } catch {
    broker.value = undefined
  }
}

async function load() {
  busy.value = 'load'
  error.value = ''
  try {
    apply(await $fetch<MqttSettings>(endpoint, { cache: 'no-store', timeout: 5000 }))
  } catch (failure) {
    error.value = apiErrorMessage(failure, t('workflowMqtt.loadError'))
  } finally {
    busy.value = undefined
  }
}

async function submit(action: 'test' | 'save' | 'reset') {
  if (!settings.value || busy.value) return
  const { enabled, host, port, tls, username, password_credential_id } = settings.value
  const body = {
    enabled, host, port: port || null, tls, username,
    password_credential_id,
    password: removePassword.value || !username || password_credential_id ? '' : password.value || null,
  }
  busy.value = action
  error.value = ''
  notice.value = ''
  try {
    if (action === 'test') {
      const result = await $fetch<{ ok: boolean; error: string | null }>(endpoint + '/test', {
        method: 'POST', body, timeout: 12000,
      })
      if (result.ok) notice.value = t('workflowMqtt.testPassed')
      else error.value = result.error || t('workflowMqtt.operationError')
    } else {
      apply(await $fetch<MqttSettings>(endpoint, action === 'save'
        ? { method: 'PUT', body, timeout: 12000 }
        : { method: 'DELETE', timeout: 12000 }))
      notice.value = t('workflowMqtt.saved')
      await refreshStatus()
    }
  } catch (failure) {
    error.value = apiErrorMessage(failure, t('workflowMqtt.operationError'))
  } finally {
    busy.value = undefined
  }
}

onMounted(() => {
  void load()
  void refreshStatus()
  timer = setInterval(refreshStatus, 5000)
})
onBeforeUnmount(() => clearInterval(timer))

watch(
  () => settings.value && [settings.value.enabled, settings.value.host, settings.value.port,
    settings.value.tls, settings.value.username, settings.value.password_credential_id,
    password.value, removePassword.value],
  () => { notice.value = ''; error.value = '' },
  { flush: 'sync' },
)
</script>

<template>
  <AppCard as="section" variant="plain" class="panel space-y-5">
    <header>
      <AppText as="h2" variant="heading">{{ $t('workflowMqtt.title') }}</AppText>
      <p class="mt-2 text-sm text-slate-400">{{ $t('workflowMqtt.description') }}</p>
    </header>

    <div v-if="broker" class="rounded-xl border border-white/10 bg-white/[.025] px-4 py-3">
      <div class="flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
        <h3 class="text-sm font-medium">{{ $t('workflowMqtt.connectionStatus') }}</h3>
        <p
          class="inline-flex items-center gap-2 text-sm"
          :class="{
            'text-emerald-300': broker.status === 'connected',
            'text-amber-200': broker.error,
            'text-slate-400': broker.status !== 'connected' && !broker.error,
          }"
        >
          <span class="size-2 rounded-full bg-current" aria-hidden="true" />
          {{ $t(`mqttStatus.${broker.status}`) }}
        </p>
      </div>
      <p v-if="broker.error" class="mt-1 wrap-anywhere text-sm text-amber-200">{{ broker.error }}</p>
    </div>

    <p v-if="busy === 'load'" role="status" class="text-sm">{{ $t('loading') }}</p>
    <AppButton v-else-if="!settings" @click="load">{{ $t('retry') }}</AppButton>
    <form v-if="settings" @submit.prevent="submit('save')">
      <fieldset :disabled="!!busy" class="min-w-0">
        <AppSwitch v-model="settings.enabled" :label="$t('workflowMqtt.enable')">
          {{ $t('workflowMqtt.enable') }}
        </AppSwitch>
        <p v-if="settings.source === 'host'" class="mt-2 text-sm text-slate-400">
          {{ $t('workflowMqtt.hostManaged') }}
        </p>

        <div v-if="settings.enabled" class="mt-5 grid gap-5">
          <section aria-labelledby="mqtt-broker">
            <h3 id="mqtt-broker" class="text-sm font-semibold">{{ $t('mqttBroker') }}</h3>
            <div class="mt-3 grid gap-3 @lg:grid-cols-[minmax(0,1fr)_9rem]">
              <div class="min-w-0">
                <AppInput v-model.trim="settings.host" :label="$t('workflowMqtt.host')" required maxlength="253" />
              </div>
              <div class="min-w-0">
                <AppInput
                  v-model.number="portInput"
                  :label="$t('workflowMqtt.port')"
                  :placeholder="settings.tls ? '8883' : '1883'"
                  type="number" min="1" max="65535"
                />
              </div>
              <label class="flex items-center gap-2 text-sm @lg:col-span-2">
                <AppCheckbox v-model="settings.tls" />
                {{ $t('workflowMqtt.tls') }}
              </label>
            </div>
          </section>

          <section aria-labelledby="mqtt-authentication" class="border-t border-white/10 pt-5">
            <h3 id="mqtt-authentication" class="text-sm font-semibold">{{ $t('authentication') }}</h3>
            <div class="mt-3 grid gap-3 @lg:grid-cols-2">
              <div class="min-w-0">
                <AppInput
                  v-model="settings.username"
                  :label="$t('username')"
                  :required="!!settings.password_credential_id"
                  autocomplete="off" maxlength="512"
                />
              </div>
              <div class="min-w-0 space-y-3">
                <CredentialPicker
                  :label="$t('savedCredentialForField', [$t('password')])"
                  :model-value="settings.password_credential_id || undefined"
                  @update:model-value="settings.password_credential_id = $event || null"
                />
                <div v-if="!settings.password_credential_id">
                  <AppInput
                    v-model="password"
                    :label="$t('password')"
                    :placeholder="hasSavedPassword ? $t('workflowMqtt.passwordSaved') : undefined"
                    :disabled="!settings.username || removePassword"
                    type="password" autocomplete="new-password" maxlength="16384"
                  />
                  <label v-if="hasSavedPassword" class="mt-2 flex items-center gap-2 text-sm">
                    <AppCheckbox v-model="removePassword" />
                    {{ $t('workflowMqtt.removePassword') }}
                  </label>
                </div>
              </div>
            </div>
          </section>
        </div>

        <div class="mt-5 flex flex-wrap items-center gap-2 border-t border-white/10 pt-4">
          <AppButton type="submit" variant="primary">
            {{ $t(busy === 'save' ? 'saving' : 'save') }}
          </AppButton>
          <AppButton
            :disabled="!settings.enabled || !settings.host || (!!settings.password_credential_id && !settings.username)"
            @click="submit('test')"
          >
            {{ $t(busy === 'test' ? 'workflowMqtt.testing' : 'workflowMqtt.test') }}
          </AppButton>
          <AppButton v-if="settings.source === 'app'" variant="ghost" class="@lg:ms-auto" @click="submit('reset')">
            {{ $t('workflowMqtt.useHost') }}
          </AppButton>
        </div>
      </fieldset>
    </form>
    <p v-if="notice" role="status" class="text-sm text-emerald-300">{{ notice }}</p>
    <p v-if="error" role="alert" class="wrap-anywhere text-sm text-rose-300">{{ error }}</p>
  </AppCard>
</template>
