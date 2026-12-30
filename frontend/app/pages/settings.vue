<script setup lang="ts">
import PiInterfaceSettings from '~/components/application/PiInterfaceSettings.vue';
import PiLocalisationSettings from '~/components/application/PiLocalisationSettings.vue';
import PiSystemSettings from '~/components/application/PiSystemSettings.vue';
import WorkflowMqttSettings from '~/components/application/WorkflowMqttSettings.vue';
import { accentOptions } from '~/composables/useAppAccent';
import { usePinpilot } from '~/composables/usePinpilot';
import { themeOptions, useAppTheme } from '~/composables/useAppTheme';

const { t, locale, locales, setLocale } = useI18n();
const { gpioModeLabel } = useGpioModeLabel();

const settingsGroups = [
  {
    label: 'settingsBrowser',
    sections: [
      { id: 'appearance', label: 'appearance' },
      { id: 'customization', label: 'settingsWorkspaceNavigation' },
    ],
  },
  {
    label: 'settingsInstance',
    sections: [
      { id: 'board', label: 'board' },
      { id: 'workflow-mqtt', label: 'workflowMqtt.title' },
      { id: 'account', label: 'account' },
      { id: 'credentials', label: 'credentials' },
      { id: 'project-transfer', label: 'settingsProjectTransfer' },
      { id: 'factory-reset', label: 'factoryReset.title' },
    ],
  },
  {
    label: 'settingsSupport',
    sections: [{ id: 'about', label: 'aboutPinPilot' }],
  },
] as const;
const route = useRoute();
const router = useRouter();
const boardTab = ref('profile');
const boardTabs = computed(() => [
  { value: 'profile', label: t('boardProfile') },
  { value: 'interfaces', label: t('piInterfaces.tab') },
  { value: 'system', label: t('piSystem.tab') },
  { value: 'localisation', label: t('piLocalisation.title') },
]);
const activeSection = computed(() => {
  const section = route.hash.slice(1);
  if (section === 'pi-interfaces' || section === 'pi-system') return 'board';
  return settingsGroups.some((group) =>
    group.sections.some(({ id }) => id === section),
  )
    ? section
    : 'appearance';
});
const sectionOptions = computed(() =>
  settingsGroups.flatMap((group) =>
    group.sections.map(({ id, label }) => ({ value: id, label: t(label) })),
  ),
);

function sectionLocation(section: string) {
  return {
    path: route.path,
    query: route.query,
    hash: section === 'appearance' ? '' : `#${section}`,
  };
}

function selectSection(section: string) {
  return router.push(sectionLocation(section));
}

watch(() => route.hash, (hash) => {
  if (hash === '#pi-interfaces' || hash === '#pi-system') {
    boardTab.value = hash === '#pi-interfaces' ? 'interfaces' : 'system';
    void router.replace(sectionLocation('board'));
  }
}, { immediate: true });

const store = usePinpilot();
const gpioMode = toRef(store, 'gpioMode');
const boardSaving = ref(false);
const boardSaved = ref(false);
const boardError = ref('');
const boardConflict = ref(false);
const hasAssignedPins = computed(() =>
  store.devices.some((device) => device.pins?.length || device.pin != null),
);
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
    store.board?.models.map((model) => ({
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
  if (model === store.board?.model || hasAssignedPins.value || boardSaving.value)
    return;
  boardSaving.value = true;
  boardSaved.value = false;
  boardError.value = '';
  boardConflict.value = false;
  try {
    await store.selectBoard(model);
    boardSaved.value = true;
  } catch (error) {
    const failure = error as { statusCode?: number; status?: number };
    boardConflict.value = (failure.statusCode ?? failure.status) === 409;
    if (!boardConflict.value)
      boardError.value = apiErrorMessage(error, t('couldNotChangeTheBoardProfile'));
  } finally {
    boardSaving.value = false;
  }
}

function selectLanguage(value: string) {
  const option = locales.value.find((option) => option.code === value);
  if (option) return setLocale(option.code);
}
</script>

<template>
  <div class="grid max-w-6xl items-start gap-4 md:grid-cols-[13rem_minmax(0,1fr)] lg:gap-6">
    <div class="min-w-0 md:hidden">
      <AppText variant="plain" class="field-label">{{ $t('settingsSection') }}</AppText>
      <AppSelect
        :label="$t('settingsSection')"
        :model-value="activeSection"
        :options="sectionOptions"
        @update:model-value="selectSection"
      />
    </div>
    <nav
      :aria-label="$t('settings')"
      class="hidden space-y-4 rounded-xl border border-white/10 bg-[var(--color-panel)] p-2.5 md:block"
    >
      <div v-for="group in settingsGroups" :key="group.label">
        <p class="px-3 pb-1 text-xs font-medium text-[var(--field-label)]">
          {{ $t(group.label) }}
        </p>
        <ul class="space-y-1">
          <li v-for="section in group.sections" :key="section.id">
            <NuxtLink :to="sectionLocation(section.id)" custom v-slot="{ href, navigate }">
              <a
                :href="href"
                :aria-current="activeSection === section.id ? 'location' : undefined"
                class="block rounded-lg px-3 py-2 text-sm hover:bg-slate-400/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-300 aria-[current=location]:bg-emerald-300/10 aria-[current=location]:font-semibold aria-[current=location]:text-emerald-200"
                @click="navigate"
              >
                {{ $t(section.label) }}
              </a>
            </NuxtLink>
          </li>
        </ul>
      </div>
    </nav>
    <div class="@container min-w-0">
      <AppCard
        variant="plain"
        as="section"
        v-show="activeSection === 'appearance'"
        class="panel"
      >
        <AppText as="h2" variant="heading">
          {{ $t('appearance') }}
        </AppText>
        <div class="mt-5 space-y-5">
          <section>
            <h3 class="text-sm font-semibold">{{ $t('settingsColors') }}</h3>
            <div class="mt-3 grid gap-4 @lg:grid-cols-2">
              <div>
                <AppText variant="plain" class="field-label">{{ $t('theme') }}</AppText>
                <AppSelect v-model="theme" :label="$t('theme')" :options="themes" />
              </div>
              <div>
                <AppText variant="plain" class="field-label">{{ $t('accentColor') }}</AppText>
                <AppSelect
                  v-model="accent"
                  :label="$t('accentColor')"
                  :options="accents"
                />
              </div>
            </div>
          </section>
          <section class="border-t border-white/10 pt-5">
            <h3 class="text-sm font-semibold">{{ $t('settingsReadability') }}</h3>
            <div class="mt-3 grid gap-4 @lg:grid-cols-2">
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
            </div>
          </section>
          <div class="grid gap-4 border-t border-white/10 pt-5 @lg:grid-cols-2">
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
        </div>
      </AppCard>
      <section
        v-show="activeSection === 'customization'"
      >
        <WorkspaceCustomization v-if="activeSection === 'customization'" />
      </section>
      <AppTabs v-if="activeSection === 'board'" v-model="boardTab" :tabs="boardTabs" :label="$t('board')">
        <template #profile>
          <AppText as="h2" variant="heading">{{ $t('boardProfile') }}</AppText>
          <template v-if="store.board">
            <AppText variant="plain" class="mt-2 text-sm font-medium">
              {{ $t('settingsActiveBoard', { model: store.board.name }) }}
            </AppText>
            <AppText
              variant="plain"
              class="mt-2 text-sm leading-relaxed text-slate-400"
            >
              {{
                store.board.detected
                  ? $t('detectedAutomaticallyFromTheDeviceTreeValue', [
                      store.board.detected_model,
                    ])
                  : $t('thisHostCouldNotBeIdentifiedAutomatically')
              }}
            </AppText>
            <div class="mt-6 max-w-md">
              <AppText variant="plain" class="field-label">
                {{ $t('raspberryPiModel') }}
              </AppText>
              <AppSelect
                :label="$t('raspberryPiModel')"
                :model-value="store.board.model"
                :options="boardModelOptions"
                :disabled="boardSaving || hasAssignedPins"
                @update:model-value="selectBoard"
              />
              <p v-if="boardSaving || boardSaved" role="status" class="mt-2 text-sm">
                {{ $t(boardSaving ? 'saving' : 'settingsBoardSaved') }}
              </p>
              <p
                v-if="boardError"
                role="alert"
                class="mt-2 whitespace-pre-line text-sm text-rose-300"
              >
                {{ boardError }}
              </p>
              <div
                v-if="hasAssignedPins || boardConflict"
                :role="boardConflict ? 'alert' : undefined"
                class="mt-2 space-y-1 text-sm text-amber-200"
              >
                <p>{{ $t('settingsBoardBlocked') }}</p>
                <NuxtLink to="/hardware" class="inline-block underline">
                  {{ $t('settingsOpenHardware') }}
                </NuxtLink>
              </div>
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
                  {{ store.board.header_size }}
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
          </template>
        </template>
        <template #interfaces>
          <PiInterfaceSettings v-if="boardTab === 'interfaces'" />
        </template>
        <template #system>
          <PiSystemSettings v-if="boardTab === 'system'" />
        </template>
        <template #localisation>
          <PiLocalisationSettings v-if="boardTab === 'localisation'" />
        </template>
      </AppTabs>
      <WorkflowMqttSettings v-if="activeSection === 'workflow-mqtt'" />
      <AppCard
        variant="plain"
        as="section"
        v-show="activeSection === 'account'"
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
          v-if="activeSection === 'account'"
          class="mt-6 border-t border-white/10 pt-6"
        />
      </AppCard>
      <AppCard
        variant="plain"
        as="section"
        v-show="activeSection === 'credentials'"
        class="panel"
      >
        <CredentialSettings v-if="activeSection === 'credentials'" />
      </AppCard>
      <section
        v-show="activeSection === 'project-transfer'"
      >
        <ProjectTransfer />
      </section>
      <FactoryResetSettings v-if="activeSection === 'factory-reset'" />
      <AboutPinPilot v-if="activeSection === 'about'" />
    </div>
  </div>
</template>
