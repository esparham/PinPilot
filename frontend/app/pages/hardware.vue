<script setup lang="ts">
const {
  openCreate,
  store,
  devices,
  openPin,
  openInterfacePin,
  openEdit,
  removeDevice,
  definitionFor,
  error,
  flash,
  attachedDevices,
} = useHardwareEditor();

const safetyAcknowledged = ref(false);
const safetyStorageKey = 'pinpilot.hardwareSafetyAcknowledged';

onMounted(() => {
  try {
    safetyAcknowledged.value =
      localStorage.getItem(safetyStorageKey) === 'true';
  } catch {
    /* Browser storage is unavailable. */
  }
});

function acknowledgeSafety() {
  safetyAcknowledged.value = true;
  try {
    localStorage.setItem(safetyStorageKey, 'true');
  } catch {
    /* Keep the banner dismissed for this visit. */
  }
}
</script>

<template>
  <div>
    <header class="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div>
        <AppText variant="plain" class="eyebrow">
          {{ $t('hardwareWorkspace') }}
        </AppText>
        <AppText variant="plain" as="h2" class="mt-1 text-2xl font-semibold">
          {{ $t('pinStudio') }}
        </AppText>
      </div>
      <div class="flex flex-wrap gap-2">
        <AppButton
          variant="plain"
          type="button"
          class="rounded-xl border border-white/10 bg-inset px-4 py-2.5 text-sm font-medium hover:border-emerald-300/40"
          @click="openCreate(true)"
        >
          {{ $t('addHardwareInterface') }}
        </AppButton>
        <AppButton
          variant="plain"
          type="button"
          class="rounded-xl bg-emerald-300 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-200"
          @click="openCreate()"
        >
          {{ $t('addComponent') }}
        </AppButton>
      </div>
    </header>

    <AppCard variant="plain" as="section" class="panel mb-6">
      <div class="section-head">
        <div>
          <AppText variant="plain" as="h3" class="section-title">
            {{ $t('hardwareWiring') }}
          </AppText>
          <AppText variant="plain" class="mt-1 text-sm text-slate-400">
            {{ $t('hardwareWiringHint') }}
          </AppText>
        </div>
      </div>
      <div
        v-if="!safetyAcknowledged"
        class="mb-4 flex flex-wrap items-center gap-3 rounded-lg border border-amber-400/30 p-3"
      >
        <AppText variant="plain" class="min-w-0 flex-1 text-sm leading-relaxed">
          {{ $t('wiringSafetyWarning') }}
          <NuxtLink to="/help" class="underline">
            {{ $t('safetyDisclaimerTitle') }}
          </NuxtLink>
        </AppText>
        <AppButton
          variant="plain"
          type="button"
          class="device-action"
          @click="acknowledgeSafety"
        >
          {{ $t('acknowledgeWiringSafety') }}
        </AppButton>
      </div>
      <HardwareWiring
        v-if="store.board"
        :board="store.board"
        :devices="devices"
        @pin="openPin"
        @interface-pin="openInterfacePin"
      >
        <template #actions="{ device }">
          <div class="flex shrink-0 gap-2">
            <DeviceFavoriteButton :device-id="device.id" />
            <AppButton
              variant="plain"
              type="button"
              class="device-action"
              @click="openEdit(device)"
            >
              {{ $t('edit') }}
            </AppButton>
            <AppButton
              variant="plain"
              type="button"
              class="device-action"
              @click="removeDevice(device)"
            >
              {{ $t('remove') }}
            </AppButton>
          </div>
        </template>
        <template #details="{ device }">
          <HardwareDeviceControls
            v-if="definitionFor(device)?.hardware_interface"
            :board="store.board"
            :device="device"
          />
        </template>
      </HardwareWiring>
      <AppText variant="plain" v-else class="text-sm text-slate-400">
        {{ error ? $t('boardUnavailable') : $t('loading2') }}
      </AppText>
      <AppText
        variant="plain"
        v-if="flash"
        role="status"
        class="mt-3 text-xs text-slate-300"
      >
        {{ flash }}
      </AppText>
    </AppCard>

    <AppCard variant="plain" as="section" class="panel">
      <div class="section-head">
        <div>
          <AppText variant="plain" class="eyebrow">
            {{ $t('attachedHardware') }}
          </AppText>
          <AppText variant="plain" as="h3" class="section-title">
            {{ $t('deviceLibrary') }}
            <span class="ml-2 text-sm font-normal text-slate-500">
              {{ attachedDevices.length }}
            </span>
          </AppText>
        </div>
      </div>
      <div
        v-if="attachedDevices.length"
        class="grid gap-3 md:grid-cols-2 2xl:grid-cols-3"
      >
        <HardwareDeviceCard
          v-for="device in attachedDevices"
          :key="device.id"
          :device="device"
          :board="store.board"
          :definition="definitionFor(device)"
          @edit="openEdit(device)"
          @remove="removeDevice(device)"
        />
      </div>
      <div v-else class="empty-state py-8">
        <AppText variant="plain" class="font-medium">
          {{ $t('noDevicesConfigured') }}
        </AppText>
        <AppText variant="plain" class="mt-1 text-xs text-slate-500">
          {{ $t('useThePinStudioToAddYour') }}
        </AppText>
      </div>
    </AppCard>
  </div>

  <HardwareDeviceDialog />
</template>
