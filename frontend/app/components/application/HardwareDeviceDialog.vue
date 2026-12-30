<script setup lang="ts">
const {
  deviceModalOpen,
  busy,
  closeDeviceModal,
  hasPinout,
  editingDeviceId,
  interfacePinLabel,
  chosenDevice,
  submitDevice,
  deviceSearch,
  kind,
  deviceTypeOptions,
  matchingDeviceOptions,
  interfacePin,
  componentTypes,
  changeDeviceKind,
  name,
  duplicateName,
  connectedTerminals,
  interfaceId,
  interfaceOptions,
  changeInterface,
  supportsDirectConnection,
  compatibleInterfaces,
  pluginText,
  devices,
  pluginOptions,
  validPanel,
  editingDevice,
  optionsText,
  parentInterface,
  parentPinout,
  activeTerminal,
  activeTerminalId,
  terminalMap,
  terminalPin,
  wiresFor,
  interfacePinControls,
  selectInterfacePin,
  store,
  showBoardPinout,
  pinsCount,
  gpioPinCount,
  pinSelectionHint,
  softwarePwmUnavailable,
  gpioSignalLabel,
  selectablePins,
  selectedPins,
  draftGpioWires,
  selectPin,
  pinWarnings,
  usesI2cPinPicker,
  upstreamWires,
  showSharedI2cPins,
  saveError,
  setupComplete,
  canSave,
  runningSetupAction,
  picoStatus,
  firmwareRequired,
  pendingExtensions,
  checkExtensions,
  installExtension,
  componentTypeField,
} = useHardwareEditorContext();

const picoMqtt = computed(() => kind.value === 'pico_interface' && pluginOptions.value.transport === 'mqtt');
const deviceFields = computed(() => {
  const fields = chosenDevice.value?.options_schema ?? [];
  return picoMqtt.value ? fields.filter((field) => field.name === 'transport') : fields;
});
const setupActions = computed(() =>
  (chosenDevice.value?.setup_help?.actions ?? []).filter((action) =>
    action.name !== 'update_firmware_mqtt' && (!picoMqtt.value || action.name !== 'install_firmware'),
  ),
);
</script>

<template>
  <AppModalTransition>
    <AppModal
      v-if="deviceModalOpen"
      dismiss-on-backdrop
      @dismiss="!busy && closeDeviceModal()"
      class="flex max-h-[92dvh] w-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-dialog shadow-2xl"
      :class="hasPinout ? 'max-w-6xl' : 'max-w-2xl'"
      aria-labelledby="device-dialog-title"
    >
      <header
        class="flex shrink-0 items-start justify-between gap-4 border-b border-white/10 px-5 py-4 sm:px-7"
      >
        <div>
          <AppText variant="plain" class="eyebrow">
            {{
              editingDeviceId
                ? $t('editConnection')
                : interfacePinLabel ||
                  $t(chosenDevice?.pins === 0 ? 'hardware' : 'gpioSetup')
            }}
          </AppText>
          <AppText
            variant="plain"
            as="h2"
            id="device-dialog-title"
            class="mt-1 text-xl font-semibold"
          >
            {{ editingDeviceId ? $t('editDevice') : $t('configureComponent') }}
          </AppText>
        </div>
        <AppButton
          variant="plain"
          type="button"
          class="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-white/5"
          :aria-label="$t('closeDialog')"
          :disabled="busy"
          @click="closeDeviceModal"
        >
          ×
        </AppButton>
      </header>
      <AppForm
        variant="plain"
        class="flex min-h-0 flex-col"
        :aria-busy="busy"
        @submit.prevent="submitDevice"
      >
        <div
          class="min-h-0 overflow-y-auto"
          :class="
            hasPinout &&
            'lg:grid lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] lg:overflow-hidden'
          "
        >
          <div
            class="min-w-0 space-y-4 px-5 py-4 sm:px-7"
            :class="hasPinout && 'lg:overflow-y-auto'"
          >
            <div
              v-if="!editingDeviceId"
              ref="componentTypeField"
              class="field-label"
            >
              {{ $t('componentType') }}
              <AppSelect
                v-model:search="deviceSearch"
                :model-value="kind"
                :options="deviceTypeOptions"
                :search-options="matchingDeviceOptions"
                :label="$t('componentType')"
                :placeholder="$t('searchPlugins')"
                :disabled="busy && picoMqtt"
                :empty-search-label="
                  interfacePin && !componentTypes.length
                    ? $t('noCompatibleDevicesForPin')
                    : undefined
                "
                @change="kind !== $event && changeDeviceKind($event)"
              />
            </div>
            <div
              v-else
              class="rounded-xl border border-white/[.07] bg-white/[.025] px-3 py-2 text-xs uppercase tracking-wider text-slate-400"
            >
              {{ chosenDevice?.name || kind }}
            </div>
            <AppText
              variant="plain"
              v-if="chosenDevice?.description"
              class="-mt-2 text-xs leading-relaxed text-slate-500"
            >
              {{ chosenDevice.description }}
            </AppText>
            <AppText
              variant="plain"
              as="label"
              v-if="!interfacePin || chosenDevice"
              class="field-label"
            >
              {{ $t('deviceName') }}
              <AppInput
                variant="plain"
                v-model="name"
                required
                :disabled="busy && picoMqtt"
                maxlength="100"
                :aria-invalid="(!busy && duplicateName) || undefined"
                class="field-control"
                :placeholder="chosenDevice?.name || $t('myDevice')"
              />
              <span v-if="!busy && duplicateName" class="text-xs text-rose-300">
                {{ $t('deviceNameTaken') }}
              </span>
            </AppText>
            <div
              v-if="connectedTerminals.length && !interfacePin"
              class="field-label"
            >
              {{ $t('connectedThrough') }}
              <AppSelect
                :model-value="interfaceId"
                :label="$t('connectedThrough')"
                :options="interfaceOptions"
                @change="changeInterface"
              />
              <span
                v-if="!supportsDirectConnection && !compatibleInterfaces.length"
                class="text-xs text-amber-200"
              >
                {{ $t('noCompatibleHardwareInterface') }}
              </span>
            </div>
            <div v-for="extension in pendingExtensions" :key="extension.id"
              class="space-y-2 rounded-xl border border-amber-400/30 p-3 text-sm text-amber-200">
              <p role="status">{{ $t('picoExtension.' + extension.status, { extension: extension.id }) }}</p>
              <AppButton v-if="extension.status === 'install_required' || extension.status === 'failed'"
                type="button" :disabled="busy" @click="installExtension(extension.id)">
                {{ $t('picoExtension.install') }}
              </AppButton>
              <AppButton v-else-if="extension.status === 'unavailable'" type="button" :disabled="busy"
                @click="checkExtensions">
                {{ $t('picoExtension.retry') }}
              </AppButton>
            </div>
            <details
              v-if="chosenDevice?.setup_help && !picoMqtt"
              :key="kind"
              :open="!editingDeviceId"
              class="rounded-xl border border-white/[.08] p-3"
            >
              <summary
                class="cursor-pointer text-sm font-medium text-slate-200"
              >
                {{ pluginText(chosenDevice.setup_help.title) }}
              </summary>
              <AppText
                variant="plain"
                class="mt-2 text-sm leading-relaxed text-slate-400"
              >
                {{ pluginText(chosenDevice.setup_help.description) }}
              </AppText>
              <div
                v-if="chosenDevice.setup_help.links.length"
                class="mt-2 flex flex-wrap gap-x-4 gap-y-2 text-sm text-emerald-200"
              >
                <AppLink
                  variant="plain"
                  v-for="link in chosenDevice.setup_help.links"
                  :key="link.url"
                  :href="link.url"
                  :download="link.download"
                  external
                  :target="link.download ? undefined : '_blank'"
                  rel="noopener noreferrer"
                  class="hover:underline"
                >
                  {{ pluginText(link.label) }}
                </AppLink>
              </div>
            </details>
            <PluginPanel
              v-if="chosenDevice?.panels?.setup"
              :key="kind + (editingDeviceId || '')"
              :url="chosenDevice.panels.setup"
              :kind="kind"
              mode="setup"
              :device="devices.find((device) => device.id === editingDeviceId)"
              :options="pluginOptions"
              @draft="pluginOptions = $event"
              @valid="validPanel = $event"
            />
            <fieldset v-else-if="chosenDevice" class="min-w-0" :disabled="busy && picoMqtt">
              <PluginFields
                v-model="pluginOptions"
                :schema="deviceFields"
                :configured-secrets="editingDevice?.configured_secret_options"
              />
            </fieldset>
            <PicoMqttWizard v-if="picoMqtt" />
            <details
              v-if="chosenDevice?.bundled"
              class="rounded-xl border border-white/[.08] p-3"
            >
              <summary
                class="cursor-pointer text-xs font-medium text-slate-300"
              >
                {{ $t('advancedDeviceOptions') }}
              </summary>
              <AppTextarea
                variant="plain"
                v-model="optionsText"
                rows="4"
                spellcheck="false"
                class="mt-3 w-full rounded-lg border border-white/[.06] bg-canvas p-2 font-mono text-xs text-slate-200"
                placeholder="{}"
              />
              <AppText
                variant="plain"
                class="mt-2 text-[10px] leading-relaxed text-slate-500"
              >
                {{ $t('advancedDeviceOptionsHelp', { empty: '{}' }) }}
              </AppText>
            </details>
          </div>
          <div
            v-if="hasPinout"
            class="min-w-0 space-y-4 border-t border-white/10 px-5 py-4 sm:px-7 lg:overflow-y-auto lg:border-l lg:border-t-0"
          >
            <div
              v-if="parentInterface && parentPinout && activeTerminal"
              class="space-y-2"
            >
              <div
                v-if="connectedTerminals.length > 1"
                class="flex flex-wrap gap-2"
              >
                <AppButton
                  variant="plain"
                  v-for="terminal in connectedTerminals"
                  :key="terminal.id"
                  type="button"
                  class="device-action"
                  :class="{
                    'device-action-on': terminal.id === activeTerminal.id,
                  }"
                  :aria-pressed="terminal.id === activeTerminal.id"
                  @click="activeTerminalId = terminal.id"
                >
                  {{ terminal.label }}
                  <span v-if="terminalMap[terminal.id]">
                    · {{ terminalPin(terminal.id)?.label }}
                  </span>
                </AppButton>
              </div>
              <AppText
                variant="plain"
                class="text-sm text-slate-400"
                aria-live="polite"
              >
                {{ $t('hardwareAssignPinTo', [activeTerminal.label]) }}
              </AppText>
              <HardwarePinout
                :name="parentInterface.name"
                :hardware="parentPinout"
                :wires="wiresFor(parentInterface, true)"
                :pin-controls="interfacePinControls"
                @pin="selectInterfacePin"
              />
            </div>
            <div
              v-if="store.board && chosenDevice && showBoardPinout"
              class="space-y-2"
            >
              <div class="flex items-center justify-between">
                <span class="text-sm font-medium text-slate-200">
                  {{ $t('selectGpioPins') }}
                </span>
                <span class="text-xs text-slate-400">
                  {{ pinsCount }} / {{ gpioPinCount }}
                </span>
              </div>
              <AppText variant="plain" class="text-xs text-slate-400">
                {{ pinSelectionHint }}
              </AppText>
              <AppText
                variant="plain"
                v-if="
                  !softwarePwmUnavailable &&
                  pinsCount < gpioPinCount &&
                  gpioSignalLabel(pinsCount)
                "
                class="text-sm text-slate-400"
              >
                {{ $t('hardwareAssignPinTo', [gpioSignalLabel(pinsCount)]) }}
              </AppText>
              <BoardPinout
                :board="store.board"
                :selectable-pins="selectablePins"
                :selected-pins="selectedPins"
                :wires="draftGpioWires"
                @pin="selectPin"
              />
              <AppText
                variant="plain"
                v-for="warning in pinWarnings"
                :key="warning"
                class="text-xs text-amber-200"
              >
                {{ warning }}
              </AppText>
              <AppText
                variant="plain"
                v-if="
                  !softwarePwmUnavailable &&
                  pinsCount < gpioPinCount &&
                  selectablePins.length === pinsCount
                "
                class="text-xs text-amber-200/70"
              >
                {{
                  $t(
                    usesI2cPinPicker
                      ? 'hardwareNoI2cRoute'
                      : 'noCompatibleFreeGpioPinsRemainFor',
                  )
                }}
              </AppText>
            </div>
            <HardwarePinout
              v-if="chosenDevice?.hardware_interface"
              :name="chosenDevice.name"
              :hardware="chosenDevice.hardware_interface"
              :wires="upstreamWires(chosenDevice, parentInterface, terminalMap)"
            />
            <SharedI2cPins
              v-if="showSharedI2cPins"
              :device="editingDevice"
              show-pinout
              class="rounded-xl border border-white/[.08] p-3"
            />
          </div>
        </div>
        <footer
          class="shrink-0 space-y-3 border-t border-white/10 px-5 py-4 sm:px-7"
        >
          <ErrorNotice
            v-if="saveError"
            :message="saveError"
            class="rounded-xl border border-rose-400/25 bg-rose-400/[.07] px-4 py-3"
          />
          <AppText
            variant="plain"
            v-if="setupComplete"
            role="status"
            class="text-sm text-emerald-200"
          >
            {{ $t('hardwareSetupCompleted') }}
          </AppText>
          <p v-if="picoStatus" role="status" class="text-sm"
            :class="firmwareRequired ? 'text-amber-200' : 'text-slate-300'">
            {{ $t('picoFirmware.' + (picoMqtt && picoStatus === 'required' ? 'wirelessRequired' : picoStatus)) }}
          </p>
          <div class="flex flex-wrap justify-end gap-3">
            <AppButton
              variant="plain"
              type="button"
              class="rounded-xl border border-white/10 px-4 py-3 text-sm text-slate-300"
              :disabled="busy"
              @click="closeDeviceModal"
            >
              {{ $t(picoMqtt ? 'close' : 'cancel') }}
            </AppButton>
            <AppButton
              v-if="!picoMqtt"
              variant="plain"
              type="submit"
              :disabled="!canSave || firmwareRequired"
              class="rounded-xl bg-emerald-300 px-5 py-3 text-sm font-bold text-slate-950 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {{ editingDeviceId ? $t('saveChanges') : $t('addComponent') }}
            </AppButton>
            <AppButton
              variant="plain"
              v-for="action in setupActions"
              :key="action.name"
              type="submit"
              :data-setup-action="action.name"
              :disabled="!canSave"
              class="rounded-xl border border-emerald-300/40 px-4 py-3 text-sm font-semibold text-emerald-200 disabled:opacity-40"
            >
              {{
                runningSetupAction === action.name
                  ? $t('running2')
                  : action.name === 'install_firmware' && picoStatus === 'current'
                    ? $t('picoFirmware.reinstall')
                    : action.name === 'install_firmware' && picoStatus === 'required'
                      ? $t('picoFirmware.update')
                      : pluginText(action.label)
              }}
            </AppButton>
          </div>
        </footer>
      </AppForm>
    </AppModal>
  </AppModalTransition>
</template>
