<script setup lang="ts">
type PiSystemSettings = {
  status: 'ready'
  hostname: string | null
  active_hostname: string
  addresses: { interface: string; address: string }[] | null
  timezone: string | null
  ssh: { enabled: boolean; active: boolean; editable: boolean } | null
  change_failed: boolean
} | {
  status: 'mock' | 'unsupported' | 'unavailable' | 'busy'
}

const endpoint = '/api/settings/pi-system'
const result = ref<PiSystemSettings>()
const hostname = ref('')
const pending = ref<'load' | 'hostname' | 'ssh'>()
const error = ref<'loadFailed' | 'saveFailed'>()
const hostnameSaved = ref(false)
const confirmSshDisable = ref(false)
const settings = computed(() => result.value?.status === 'ready' ? result.value : undefined)
const newHostname = computed(() => hostname.value.trim().toLowerCase())
const validHostname = computed(() => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(newHostname.value))

async function load() {
  if (pending.value) return
  pending.value = 'load'
  error.value = undefined
  try {
    result.value = await $fetch<PiSystemSettings>(endpoint, { cache: 'no-store', timeout: 38000 })
    hostname.value = settings.value?.hostname ?? ''
  } catch {
    result.value = undefined
    error.value = 'loadFailed'
  } finally {
    pending.value = undefined
  }
}

async function save(change: { hostname: string } | { ssh_enabled: boolean }) {
  if (pending.value) return
  pending.value = 'hostname' in change ? 'hostname' : 'ssh'
  error.value = undefined
  try {
    result.value = await $fetch<PiSystemSettings>(endpoint, { method: 'PUT', body: change, timeout: 38000 })
    if (settings.value?.change_failed) {
      error.value = 'saveFailed'
    } else if (settings.value && 'hostname' in change) {
      hostname.value = settings.value.hostname ?? ''
      hostnameSaved.value = true
    }
  } catch {
    error.value = 'saveFailed'
  } finally {
    pending.value = undefined
  }
}

function saveHostname() {
  if (!validHostname.value || newHostname.value === settings.value?.hostname) return
  void save({ hostname: newHostname.value })
}

function setSsh(enabled: boolean) {
  if (enabled) void save({ ssh_enabled: true })
  else confirmSshDisable.value = true
}

function disableSsh() {
  confirmSshDisable.value = false
  void save({ ssh_enabled: false })
}

onMounted(load)
</script>

<template>
  <section class="space-y-4">
    <AppText as="h2" variant="heading">{{ $t('piSystem.title') }}</AppText>
    <AppLoader v-if="pending === 'load' && !settings" :label="$t('loading')" />
    <p v-if="result && result.status !== 'ready'" role="status" class="text-sm text-slate-400">
      {{ $t(`piSystem.${result.status}`) }}
    </p>

    <div v-if="settings" class="divide-y divide-white/10">
      <form class="space-y-2 pb-4" @submit.prevent="saveHostname">
        <div class="grid items-end gap-2 sm:grid-cols-[minmax(0,20rem)_auto] sm:justify-between">
          <div class="space-y-1">
            <AppInput
              v-model="hostname"
              :label="$t('piSystem.hostname')"
              :disabled="!!pending || settings.hostname === null"
              :aria-invalid="!!hostname && !validHostname"
              aria-describedby="pi-hostname-format"
              autocomplete="off"
              spellcheck="false"
              maxlength="63"
            />
          </div>
          <div class="relative justify-self-end">
            <AppButton
              type="submit"
              :class="{ 'opacity-0': pending === 'hostname' }"
              :disabled="!!pending || settings.hostname === null || !validHostname || newHostname === settings.hostname"
            >
              {{ $t('save') }}
            </AppButton>
            <AppLoader v-if="pending === 'hostname'" inline size="sm" :aria-label="$t('saving')" class="absolute inset-0" />
          </div>
        </div>
        <p id="pi-hostname-format" class="text-sm text-slate-400">
          {{ $t(settings.hostname === null ? 'piInterfaces.settingUnavailable' : 'piSystem.hostnameFormat') }}
        </p>
        <p v-if="settings.hostname !== settings.active_hostname && settings.hostname" class="text-sm text-slate-400">
          {{ $t('piSystem.activeHostname', { hostname: settings.active_hostname }) }}
        </p>
        <p v-if="hostnameSaved" role="status" class="text-sm text-slate-300">{{ $t('piSystem.hostnameSaved') }}</p>
      </form>

      <section class="grid gap-3 py-4 sm:grid-cols-[minmax(0,1fr)_10rem] sm:items-center">
        <div>
          <h3 class="field-label">{{ $t('piSystem.ssh') }}</h3>
          <p v-if="settings.ssh" class="mt-1 text-sm text-slate-400">
            {{ $t(settings.ssh.active ? 'piSystem.sshRunning' : 'piSystem.sshStopped') }}
            · {{ $t(settings.ssh.enabled ? 'piSystem.sshOnAtBoot' : 'piSystem.sshOffAtBoot') }}
          </p>
          <p v-if="settings.ssh && !settings.ssh.editable" class="mt-1 text-sm text-slate-400">
            {{ $t('piSystem.sshManagedElsewhere') }}
          </p>
        </div>
        <div v-if="settings.ssh" class="relative">
          <AppSwitch
            :model-value="settings.ssh.enabled || settings.ssh.active"
            :label="$t('piSystem.ssh')"
            :disabled="!!pending || !settings.ssh.editable"
            :class="{ 'opacity-0': pending === 'ssh' }"
            @update:model-value="setSsh"
          />
          <AppLoader v-if="pending === 'ssh'" inline size="sm" :aria-label="$t('saving')" class="absolute inset-0" />
        </div>
        <p v-else class="text-sm text-slate-400">{{ $t('piInterfaces.settingUnavailable') }}</p>
      </section>

      <dl class="grid gap-4 py-4 sm:grid-cols-2">
        <div>
          <dt class="field-label">{{ $t('piSystem.addresses') }}</dt>
          <dd class="mt-1 text-sm">
            <ul v-if="settings.addresses?.length" class="space-y-1.5">
              <li v-for="{ interface: name, address } in settings.addresses" :key="`${name}/${address}`" class="flex flex-wrap gap-x-2">
                <span class="text-slate-400">{{ name }}</span>
                <code class="break-all">{{ address }}</code>
              </li>
            </ul>
            <span v-else class="text-slate-400">
              {{ $t(settings.addresses ? 'piSystem.noAddresses' : 'piInterfaces.settingUnavailable') }}
            </span>
          </dd>
        </div>
        <div>
          <dt class="field-label">{{ $t('piSystem.timezone') }}</dt>
          <dd class="mt-1 text-sm">{{ settings.timezone ?? $t('piInterfaces.settingUnavailable') }}</dd>
        </div>
      </dl>
    </div>

    <div v-if="(result && result.status !== 'mock' && result.status !== 'unsupported') || error" class="flex justify-end">
      <AppButton :disabled="!!pending" @click="load">{{ $t('refresh') }}</AppButton>
    </div>
    <p v-if="error" role="alert" class="text-sm text-red-300">{{ $t(`piSystem.${error}`) }}</p>

    <AppDialog v-model:open="confirmSshDisable" :label="$t('piSystem.disableSsh')" class="rounded-xl p-5">
      <AppText as="h3" variant="heading">{{ $t('piSystem.disableSsh') }}</AppText>
      <p class="mt-2 text-sm">{{ $t('piSystem.disableSshConfirm') }}</p>
      <div class="mt-5 flex flex-wrap justify-end gap-2">
        <AppButton autofocus @click="confirmSshDisable = false">{{ $t('cancel') }}</AppButton>
        <AppButton variant="danger" @click="disableSsh">{{ $t('piSystem.disableSsh') }}</AppButton>
      </div>
    </AppDialog>
  </section>
</template>
