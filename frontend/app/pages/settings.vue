<script setup lang="ts">
import { accentOptions } from '~/composables/useAppAccent';
import { usePinpilot } from '~/composables/usePinpilot';
import { themeOptions, useAppTheme } from '~/composables/useAppTheme';

const { t, locale, locales, setLocale } = useI18n();
const { gpioModeLabel } = useGpioModeLabel();

const tabs = [
  { id: 'appearance', label: 'appearance' },
  { id: 'customization', label: 'customization' },
  { id: 'board', label: 'boardProfile' },
  { id: 'account', label: 'account' },
  { id: 'credentials', label: 'credentials' },
  { id: 'project-transfer', label: 'projectTransfer' },
  { id: 'about', label: 'aboutPinPilot' },
] as const;
const route = useRoute();
const router = useRouter();
const activeTab = computed(
  () => tabs.find((tab) => route.hash === `#${tab.id}`)?.id ?? 'appearance',
);
const store = usePinpilot();
const gpioMode = toRef(store, 'gpioMode');
const appearance = useAppearancePreferences();
const appearanceFields = [
  { key: 'font', label: 'interfaceFont' },
  { key: 'size', label: 'interfaceSize' },
  { key: 'density', label: 'layoutDensity' },
  { key: 'motion', label: 'interfaceMotion' },
  { key: 'contrast', label: 'interfaceContrast' },
] as const;
const theme = useAppTheme();
const accent = useAppAccent();
const accents = computed(() =>
  accentOptions.map((option) => ({
    value: option.value,
    label: t(option.labelKey),
  })),
);
const themes = computed(() =>
  themeOptions.map((option) => ({
    value: option.value,
    label: t(option.labelKey),
  })),
);
const languages = computed(() =>
  locales.value.map((option) => ({
    value: option.code,
    label: option.name ?? option.code,
  })),
);

const boardModelOptions = computed(() => {
  const models =
    store.board?.models.map((model: any) => ({
      value: model.model,
      label: model.name,
    })) || [];
  // The active board (e.g. "generic" on a non-Pi host) is not always part of the
  // Raspberry Pi model list, which would leave the select showing its placeholder
  // instead of the current profile. Surface it as the first option.
  const current = store.board?.model;
  if (current && !models.some((option) => option.value === current)) {
    models.unshift({ value: current, label: store.board?.name || current });
  }
  return models;
});

async function selectBoard(model: string) {
  try {
    await store.selectBoard(model);
  } catch (error: any) {
    store.error =
      error?.data?.detail ||
      error?.message ||
      t('couldNotChangeTheBoardProfile');
  }
}

function selectLanguage(value: string) {
  const option = locales.value.find((option) => option.code === value);
  if (option) return setLocale(option.code);
}
</script>

<template>
  <div>
    <div
      role="tablist"
      :aria-label="$t('settings')"
      class="mb-6 flex flex-wrap gap-2"
      @keydown="navigateTabs"
    >
      <AppButton
        variant="plain"
        v-for="tab in tabs"
        :id="`settings-tab-${tab.id}`"
        :key="tab.id"
        type="button"
        role="tab"
        :aria-selected="activeTab === tab.id"
        :aria-controls="`settings-panel-${tab.id}`"
        :tabindex="activeTab === tab.id ? 0 : -1"
        class="rounded-lg border border-slate-400/25 px-3 py-2 text-sm font-medium text-slate-300 hover:bg-slate-400/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-300 aria-selected:border-emerald-300/40 aria-selected:bg-emerald-300/10 aria-selected:text-emerald-200"
        @click="
          router.replace({ hash: tab.id === 'appearance' ? '' : `#${tab.id}` })
        "
      >
        {{ $t(tab.label) }}
      </AppButton>
    </div>
    <AppCard
      variant="plain"
      as="section"
      v-show="activeTab === 'appearance'"
      id="settings-panel-appearance"
      role="tabpanel"
      aria-labelledby="settings-tab-appearance"
      tabindex="0"
      class="panel"
    >
      <AppText id="appearance-heading" as="h2" variant="heading">
        {{ $t('appearance') }}
      </AppText>
      <div class="mt-4 grid gap-4 sm:grid-cols-2">
        <div>
          <AppText variant="plain" class="field-label">
            {{ $t('theme') }}
          </AppText>
          <AppSelect v-model="theme" :label="$t('theme')" :options="themes" />
        </div>
        <div>
          <AppText variant="plain" class="field-label">
            {{ $t('accentColor') }}
          </AppText>
          <AppSelect
            v-model="accent"
            :label="$t('accentColor')"
            :options="accents"
          />
        </div>
        <AppearanceSettingField
          v-for="field in appearanceFields"
          :key="field.key"
          :label="$t(field.label)"
          :model-value="appearance[field.key]"
          :options="
            appearanceOptions[field.key].map((value) => ({
              value,
              label: $t(`appearanceChoice.${value}`),
            }))
          "
          @update:model-value="appearance[field.key] = $event"
        />
        <div>
          <AppText variant="plain" class="field-label">
            {{ $t('language') }}
          </AppText>
          <AppSelect
            :model-value="locale"
            :label="$t('language')"
            :options="languages"
            @change="selectLanguage"
          />
        </div>
      </div>
    </AppCard>
    <section
      v-show="activeTab === 'customization'"
      id="settings-panel-customization"
      role="tabpanel"
      aria-labelledby="settings-tab-customization"
      tabindex="0"
    >
      <WorkspaceCustomization v-if="activeTab === 'customization'" />
    </section>
    <AppCard
      variant="plain"
      as="section"
      v-show="activeTab === 'board'"
      id="settings-panel-board"
      role="tabpanel"
      aria-labelledby="settings-tab-board"
      tabindex="0"
      class="panel"
    >
      <AppText variant="plain" class="eyebrow">
        {{ $t('boardProfile') }}
      </AppText>
      <AppText variant="plain" as="h2" class="section-title mt-1">
        {{ store.board?.name || $t('board') }}
      </AppText>
      <AppText
        variant="plain"
        class="mt-2 text-sm leading-relaxed text-slate-400"
      >
        {{
          store.board?.detected
            ? $t('detectedAutomaticallyFromTheDeviceTreeValue', [
                store.board.detected_model,
              ])
            : $t('thisHostCouldNotBeIdentifiedAutomatically')
        }}
      </AppText>
      <div class="field-label mt-6">
        {{ $t('raspberryPiModel') }}
        <AppSelect
          v-if="store.board"
          :model-value="store.board.model"
          :options="boardModelOptions"
          @change="selectBoard($event)"
        />
      </div>
      <div class="mt-5 grid grid-cols-2 gap-3">
        <div class="rounded-xl border border-white/[.07] bg-white/[.025] p-4">
          <AppText
            variant="plain"
            class="text-[10px] uppercase tracking-wider text-slate-500"
          >
            {{ $t('headerSize') }}
          </AppText>
          <AppText variant="plain" class="mt-2 text-xl font-semibold">
            {{ store.board?.header_size }}
            <span class="text-sm font-normal text-slate-500">
              {{ $t('pins') }}
            </span>
          </AppText>
        </div>
        <div class="rounded-xl border border-white/[.07] bg-white/[.025] p-4">
          <AppText
            variant="plain"
            class="text-[10px] uppercase tracking-wider text-slate-500"
          >
            {{ $t('gpioAccess') }}
          </AppText>
          <AppText
            variant="plain"
            class="mt-2 text-xl font-semibold capitalize"
          >
            {{ gpioModeLabel(gpioMode) }}
          </AppText>
        </div>
      </div>
      <AppText
        variant="plain"
        class="mt-4 rounded-xl border border-amber-300/10 bg-amber-300/[.04] p-3 text-xs leading-relaxed text-amber-100/60"
      >
        {{ $t('changingTheBoardProfileRequiresRemovingConfigured') }}
      </AppText>
    </AppCard>
    <AppCard
      variant="plain"
      as="section"
      v-show="activeTab === 'account'"
      id="settings-panel-account"
      role="tabpanel"
      aria-labelledby="settings-tab-account"
      tabindex="0"
      class="panel"
    >
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div class="min-w-0">
          <AppText variant="plain" as="h2" class="section-title wrap-anywhere">
            {{ store.user?.username }}
          </AppText>
          <AppText variant="plain" class="mt-1 text-sm text-slate-400">
            {{ $t('administrator') }}
          </AppText>
        </div>
        <AppButton
          variant="danger"
          @click="store.logout().then(() => navigateTo('/login'))"
        >
          {{ $t('signOut') }}
        </AppButton>
      </div>
      <TwoFactorSettings
        v-if="activeTab === 'account'"
        class="mt-6 border-t border-white/10 pt-6"
      />
    </AppCard>
    <AppCard
      variant="plain"
      as="section"
      v-show="activeTab === 'credentials'"
      id="settings-panel-credentials"
      role="tabpanel"
      aria-labelledby="settings-tab-credentials"
      tabindex="0"
      class="panel"
    >
      <CredentialSettings v-if="activeTab === 'credentials'" />
    </AppCard>
    <section
      v-show="activeTab === 'project-transfer'"
      id="settings-panel-project-transfer"
      role="tabpanel"
      aria-labelledby="settings-tab-project-transfer"
      tabindex="0"
    >
      <ProjectTransfer />
    </section>
    <AppCard
      variant="plain"
      as="section"
      v-show="activeTab === 'about'"
      id="settings-panel-about"
      role="tabpanel"
      aria-labelledby="settings-tab-about"
      tabindex="0"
      class="panel"
    >
      <AboutPinPilot v-if="activeTab === 'about'" />
    </AppCard>
  </div>
</template>
