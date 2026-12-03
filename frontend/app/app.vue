<script setup lang="ts">
import '~/assets/css/main.css'
import { themeOptions, useAppTheme } from '~/composables/useAppTheme'
import { accentOptions } from '~/composables/useAppAccent'

const appearance = useAppearancePreferences()
const savedAppearance = useCookie<Partial<typeof appearance.value>>('pinpilot-appearance', {
  maxAge: 60 * 60 * 24 * 365,
  sameSite: 'lax',
})
for (const key of ['size', 'density', 'motion', 'contrast'] as const) {
  const value = savedAppearance.value?.[key]
  if (value && appearanceOptions[key].includes(value)) appearance.value[key] = value
}
watch(appearance, value => { savedAppearance.value = { ...value } }, { deep: true })

const theme = useAppTheme()
const accent = useAppAccent()
const appMark = useAppMark()
const { localeProperties, t } = useI18n()
const savedTheme = useCookie<string>('pinpilot-theme', { maxAge: 60 * 60 * 24 * 365, sameSite: 'lax' })

theme.value = themeOptions.find(option => option.value === savedTheme.value)?.value ?? 'emerald'
watch(theme, value => { savedTheme.value = value })
const savedAccent = useCookie<string>('pinpilot-accent', { maxAge: 60 * 60 * 24 * 365, sameSite: 'lax' })
accent.value = accentOptions.find(option => option.value === savedAccent.value)?.value ?? 'theme'
watch(accent, value => { savedAccent.value = value })

const selectedAccent = computed(() => accentOptions.find(option => option.value === accent.value))
useHead(() => ({
  title: t('appTitle'),
  htmlAttrs: {
    'data-ui-size': appearance.value.size,
    'data-density': appearance.value.density,
    'data-motion': appearance.value.motion,
    'data-contrast': appearance.value.contrast,
    'data-theme': theme.value,
    'data-accent': selectedAccent.value?.dark ? accent.value : undefined,
    lang: localeProperties.value.language,
    style: selectedAccent.value?.dark
      ? `--chosen-accent-rgb:${theme.value === 'daylight' ? selectedAccent.value.light : selectedAccent.value.dark}`
      : undefined,
  },
  link: [{ key: 'app-icon', rel: 'icon', type: 'image/svg+xml', href: appMark.value }],
}))
</script>

<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
