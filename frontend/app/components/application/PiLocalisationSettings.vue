<script setup lang="ts">
const fields = ['timezone', 'locale', 'keyboard', 'wlan_country'] as const
type Field = typeof fields[number]
type LocalisationSettings = {
  status: 'ready'
  settings: Record<Field, string | null>
  choices: Record<Field, Record<string, string>>
  change_failed: boolean
} | {
  status: 'mock' | 'unsupported' | 'unavailable' | 'busy'
}

const endpoint = '/api/settings/pi-localisation'
const result = ref<LocalisationSettings>()
const draft = reactive({ timezone: '', locale: '', keyboard: '', wlan_country: '' })
const search = reactive<Partial<Record<Field, string>>>({})
const pending = ref<'load' | Field>()
const saved = ref<Field>()
const error = ref<'loadFailed' | 'saveFailed'>()
const wlanDialogOpen = ref(false)
const settings = computed(() => result.value?.status === 'ready' ? result.value : undefined)

function options(field: Field) {
  if (!settings.value) return []
  const choices = settings.value.choices[field]
  const items = Object.entries(choices).map(([value, label]) => ({ value, label }))
  const current = settings.value.settings[field]
  if (current && !Object.hasOwn(choices, current)) items.unshift({ value: current, label: current })
  return items
}

function filteredOptions(field: Field) {
  const query = search[field]?.trim().toLowerCase()
  return options(field).filter(({ value, label }) => !query || value.toLowerCase().includes(query) || label.toLowerCase().includes(query))
}

function canSave(field: Field) {
  return !!settings.value && Object.hasOwn(settings.value.choices[field], draft[field])
    && draft[field] !== settings.value.settings[field]
}

async function load() {
  if (pending.value) return
  pending.value = 'load'
  saved.value = undefined
  error.value = undefined
  try {
    result.value = await $fetch<LocalisationSettings>(endpoint, { cache: 'no-store', timeout: 38000 })
    for (const field of fields) draft[field] = settings.value?.settings[field] ?? ''
  } catch {
    result.value = undefined
    error.value = 'loadFailed'
  } finally {
    pending.value = undefined
  }
}

async function save(field: Field) {
  if (pending.value || !canSave(field)) return
  pending.value = field
  error.value = undefined
  saved.value = undefined
  wlanDialogOpen.value = false
  try {
    result.value = await $fetch<LocalisationSettings>(endpoint, {
      method: 'PUT',
      body: { setting: field, value: draft[field] },
      timeout: 38000,
    })
    if (settings.value?.change_failed) error.value = 'saveFailed'
    else if (settings.value) {
      draft[field] = settings.value.settings[field] ?? ''
      saved.value = field
    }
  } catch {
    error.value = 'saveFailed'
  } finally {
    pending.value = undefined
  }
}

function submit(field: Field) {
  if (field === 'wlan_country') wlanDialogOpen.value = true
  else void save(field)
}

onMounted(load)
</script>

<template>
  <section class="space-y-4">
    <AppLoader v-if="pending === 'load' && !settings" :label="$t('loading')" />
    <p v-if="result && result.status !== 'ready'" role="status" class="text-sm text-slate-400">
      {{ $t(`piSystem.${result.status}`) }}
    </p>

    <div v-if="settings" class="divide-y divide-white/10">
      <form
        v-for="field in fields"
        :key="field"
        class="grid items-end gap-3 py-4 first:pt-0 sm:grid-cols-[minmax(0,1fr)_auto]"
        @submit.prevent="submit(field)"
      >
        <div class="space-y-1">
          <AppSelect
            v-model="draft[field]"
            v-model:search="search[field]"
            :label="$t(`piLocalisation.${field}.label`)"
            :placeholder="$t(Object.keys(settings.choices[field]).length ? 'piLocalisation.selectValue' : 'piInterfaces.settingUnavailable')"
            :options="options(field)"
            :search-options="filteredOptions(field)"
            :disabled="!!pending || !Object.keys(settings.choices[field]).length"
          />
          <p class="text-sm text-slate-400">{{ $t(`piLocalisation.${field}.help`) }}</p>
        </div>
        <div class="relative justify-self-end sm:self-center">
          <AppButton
            type="submit"
            :aria-label="$t('piLocalisation.saveSetting', { setting: $t(`piLocalisation.${field}.label`) })"
            :class="{ 'opacity-0': pending === field }"
            :disabled="!!pending || !canSave(field)"
          >
            {{ $t('save') }}
          </AppButton>
          <AppLoader v-if="pending === field" inline size="sm" :aria-label="$t('saving')" class="absolute inset-0" />
        </div>
      </form>
    </div>

    <div v-if="(result && result.status !== 'mock' && result.status !== 'unsupported') || error" class="flex justify-end">
      <AppButton :disabled="!!pending" @click="load">{{ $t('refresh') }}</AppButton>
    </div>
    <p v-if="error" role="alert" class="text-sm text-red-300">{{ $t(`piLocalisation.${error}`) }}</p>
    <p v-if="saved" role="status" class="text-sm text-slate-300">{{ $t(`piLocalisation.${saved}.saved`) }}</p>

    <AppDialog v-model:open="wlanDialogOpen" :label="$t('piLocalisation.confirmCountry')" class="rounded-xl p-5">
      <AppText as="h3" variant="heading">{{ $t('piLocalisation.confirmCountry') }}</AppText>
      <p class="mt-2 text-sm">{{ $t('piLocalisation.countryWarning') }}</p>
      <div class="mt-5 flex flex-wrap justify-end gap-2">
        <AppButton autofocus @click="wlanDialogOpen = false">{{ $t('cancel') }}</AppButton>
        <AppButton variant="primary" @click="save('wlan_country')">{{ $t('save') }}</AppButton>
      </div>
    </AppDialog>
  </section>
</template>
