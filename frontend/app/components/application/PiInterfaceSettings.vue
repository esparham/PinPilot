<script setup lang="ts">
const interfaces = ['i2c', 'spi', 'onewire', 'serial_hw', 'serial_cons'] as const
type PiInterface = typeof interfaces[number]
type InterfaceSettings = {
  status: 'ready'
  interfaces: Record<PiInterface, boolean | null>
  reboot_pending: boolean
  change_failed: boolean
} | {
  status: 'mock' | 'unsupported' | 'unavailable' | 'busy'
}

const endpoint = '/api/settings/pi-interfaces'
const result = ref<InterfaceSettings>()
const pending = ref<'load' | 'reboot' | PiInterface>()
const error = ref<'loadFailed' | 'saveFailed' | 'rebootFailed'>()
const rebootDialogOpen = ref(false)
const rebootScheduled = ref(false)
const changedSinceOpen = ref(false)
const disabled = computed(() => !!pending.value || rebootScheduled.value)
const settings = computed(() => result.value?.status === 'ready' ? result.value : undefined)

async function load() {
  if (disabled.value) return
  pending.value = 'load'
  error.value = undefined
  try {
    result.value = await $fetch<InterfaceSettings>(endpoint, { cache: 'no-store', timeout: 38000 })
  } catch {
    result.value = undefined
    error.value = 'loadFailed'
  } finally {
    pending.value = undefined
  }
}

async function save(id: PiInterface, enabled: boolean) {
  if (disabled.value) return
  const previous = settings.value?.interfaces[id]
  pending.value = id
  error.value = undefined
  try {
    result.value = await $fetch<InterfaceSettings>(endpoint, {
      method: 'PUT',
      body: { interface: id, enabled },
      timeout: 38000,
    })
    if (settings.value?.change_failed) {
      error.value = 'saveFailed'
    } else if (previous !== enabled && settings.value?.interfaces[id] === enabled) {
      changedSinceOpen.value = true
    }
  } catch {
    result.value = undefined
    error.value = 'saveFailed'
  } finally {
    pending.value = undefined
  }
}

async function reboot() {
  if (disabled.value) return
  pending.value = 'reboot'
  error.value = undefined
  rebootDialogOpen.value = false
  try {
    await $fetch(endpoint + '/reboot', {
      method: 'POST',
      body: { confirm: true },
      timeout: 12000,
    })
    rebootScheduled.value = true
  } catch {
    error.value = 'rebootFailed'
  } finally {
    pending.value = undefined
  }
}

onMounted(load)
</script>

<template>
  <section class="space-y-4">
    <header>
      <AppText as="h2" variant="heading">{{ $t('piInterfaces.title') }}</AppText>
      <p class="mt-2 text-sm text-slate-400">{{ $t('piInterfaces.description') }}</p>
    </header>

    <AppLoader v-if="pending === 'load' && !settings" :label="$t('loading')" />
    <p v-if="result && result.status !== 'ready'" role="status" class="text-sm text-slate-400">
      {{ $t(`piInterfaces.${result.status}`) }}
    </p>

    <template v-if="settings">
      <ul class="divide-y divide-white/10">
        <li v-for="id in interfaces" :key="id" class="grid items-center gap-2 py-3 sm:grid-cols-[1fr_10rem]">
          <div>
            <p class="text-sm font-medium">{{ $t(`piInterfaces.${id}.label`) }}</p>
            <p class="mt-1 text-sm text-slate-400">{{ $t(`piInterfaces.${id}.description`) }}</p>
          </div>
          <div v-if="settings.interfaces[id] !== null" class="relative">
            <AppSwitch
              :model-value="settings.interfaces[id]"
              :label="$t(`piInterfaces.${id}.label`)"
              :disabled="disabled"
              :class="{ 'opacity-0': pending === id }"
              @update:model-value="save(id, $event)"
            />
            <AppLoader v-if="pending === id" inline size="sm" :aria-label="$t('saving')" class="absolute inset-0" />
          </div>
          <p v-else class="text-sm text-slate-400">{{ $t('piInterfaces.settingUnavailable') }}</p>
        </li>
      </ul>
    </template>

    <div
      v-if="result?.status !== 'mock' && result?.status !== 'unsupported' && (result || error)"
      class="flex flex-wrap justify-end gap-2"
    >
      <div class="relative">
        <AppButton :class="{ 'opacity-0': pending === 'load' }" :disabled="disabled" @click="load">
          {{ $t('refresh') }}
        </AppButton>
        <AppLoader v-if="pending === 'load'" size="sm" inline :aria-label="$t('loading')" class="absolute inset-0" />
      </div>
      <div v-if="settings" class="relative">
        <AppButton
          variant="danger"
          :class="{ 'opacity-0': pending === 'reboot' }"
          :disabled="disabled"
          @click="rebootDialogOpen = true"
        >
          {{ $t('piInterfaces.rebootButton') }}
        </AppButton>
        <AppLoader v-if="pending === 'reboot'" size="sm" inline :aria-label="$t('piInterfaces.rebooting')" class="absolute inset-0" />
      </div>
    </div>
    <p v-if="error" role="alert" class="text-sm text-red-300">{{ $t(`piInterfaces.${error}`) }}</p>
    <p v-if="rebootScheduled" role="status" class="text-sm text-amber-200">
      {{ $t('piInterfaces.rebootScheduled') }}
    </p>
    <p v-else-if="changedSinceOpen && settings?.reboot_pending" role="status" class="text-sm text-amber-200">
      {{ $t('piInterfaces.reboot') }}
    </p>

    <AppDialog v-model:open="rebootDialogOpen" :label="$t('piInterfaces.rebootButton')" class="rounded-xl p-5">
      <AppText as="h2" variant="heading">{{ $t('piInterfaces.rebootButton') }}</AppText>
      <p class="mt-2 text-sm">{{ $t('piInterfaces.rebootConfirm') }}</p>
      <div class="mt-5 flex flex-wrap justify-end gap-2">
        <AppButton autofocus @click="rebootDialogOpen = false">{{ $t('cancel') }}</AppButton>
        <AppButton variant="danger" @click="reboot">{{ $t('piInterfaces.rebootButton') }}</AppButton>
      </div>
    </AppDialog>
  </section>
</template>
