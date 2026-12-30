import { isPicoInterface } from '~/utils/pinpilot/devices';
import { apiErrorMessage } from '~/utils/errorHelp';
import { translatePluginText } from '~/utils/pinpilot/pluginText';
import {
  definitionFor as deviceDefinition,
  deviceNameTaken,
  hardwarePinCapability,
  usePinpilot,
  usesDataSourcesPage,
  usesPin,
  type Device,
  type DeviceDefinition,
  type HardwarePinConnection,
  type PluginSetupAction,
  type PluginText,
} from '~/composables/usePinpilot';
import type { InjectionKey } from 'vue';

const hardwareEditorKey: InjectionKey<ReturnType<typeof useHardwareEditor>> =
  Symbol('useHardwareEditor');

export function useHardwareEditorContext() {
  const editor = inject(hardwareEditorKey);
  if (!editor)
    throw new Error('useHardwareEditorContext requires useHardwareEditor');
  return editor;
}

export function useHardwareEditor() {
  const { locale, t } = useI18n();
  const { ask } = useAppConfirm();

  function pluginText(text: PluginText) {
    return typeof text === 'string'
      ? text
      : (text[locale.value] ?? text.en ?? '');
  }

  const store = usePinpilot();

  const deviceKinds = computed(() => store.board?.devices || []);
  function gpioSignalLabel(index: number) {
    const label = chosenDevice.value?.pin_ui?.labels?.[index];
    const role = requiredPinRoles.value[index];
    if (label) return pinMessage(label);
    return role === 'software_pwm'
      ? 'PWM'
      : role?.replace(/^(i2c|spi)_/, '').toUpperCase();
  }
  const devices = computed(() =>
    store.devices.filter((device) => !usesDataSourcesPage(device, store.board)),
  );
  function occupiesGpio(device: Device, bcm: number) {
    return usesPin(device, bcm) || !!device.upstream_pins?.includes(bcm);
  }
  function usedBy(bcm: number) {
    return devices.value.find((device) => occupiesGpio(device, bcm));
  }
  const error = toRef(store, 'error');
  const kind = ref('');
  const name = ref('');
  const interfaceId = ref('');
  const interfacePin = ref('');
  const terminalMap = ref<Record<string, string>>({});
  const addingInterface = ref(false);
  const interfaces = computed(() =>
    devices.value.filter((device) => definitionFor(device)?.hardware_interface),
  );
  const attachedDevices = computed(() =>
    devices.value.filter(
      (device) => !definitionFor(device)?.hardware_interface,
    ),
  );
  const parentInterface = computed(() =>
    interfaces.value.find((device) => device.id === interfaceId.value),
  );
  const parentPinout = computed(
    () =>
      parentInterface.value &&
      definitionFor(parentInterface.value)?.hardware_interface,
  );
  const interfacePinLabel = computed(() => {
    const parent = parentInterface.value;
    if (!parent || !interfacePin.value) return '';
    if (kind.value) return parent.name;
    const pin = parentPinout.value?.pins.find(
      (pin) => pin.id === interfacePin.value,
    );
    return `${parent.name} · ${pin?.label ?? interfacePin.value}`;
  });
  const connectedTerminals = computed(
    () => chosenDevice.value?.terminals || [],
  );
  const activeTerminalId = ref('');
  const activeTerminal = computed(
    () =>
      connectedTerminals.value.find(
        (terminal) => terminal.id === activeTerminalId.value,
      ) ??
      connectedTerminals.value.find(
        (terminal) => !terminalMap.value[terminal.id],
      ) ??
      connectedTerminals.value[0],
  );
  function canUseParent(device: Device) {
    const visited = new Set([editingDeviceId.value]);
    let parent: Device | undefined = device;
    while (parent) {
      if (visited.has(parent.id)) return false;
      visited.add(parent.id);
      const upstreamId: string | undefined = parent.connection?.interface_id;
      parent = upstreamId
        ? interfaces.value.find((item) => item.id === upstreamId)
        : undefined;
    }
    return true;
  }
  function freeEndpoints(device: Device, consumer = chosenDevice.value) {
    const hardware = definitionFor(device)?.hardware_interface;
    if (!hardware) return [];
    const taken = new Set(
      devices.value
        .filter(
          (child) =>
            child.id !== editingDeviceId.value &&
            child.connection?.interface_id === device.id,
        )
        .flatMap((child) => Object.values(child.connection!.terminals)),
    );
    const takenPins = new Set(
      hardware.endpoints
        .filter((endpoint) => taken.has(endpoint.id))
        .map((endpoint) => endpoint.pin),
    );
    const endpoints = hardware.endpoints.filter((endpoint) => !takenPins.has(endpoint.pin));
    const extensions = consumer?.pico_extensions?.filter((item) => item.boards.includes(device.kind));
    if (!extensions?.length) return endpoints;
    return endpoints.map((endpoint) => {
      const capabilities = new Set(endpoint.capabilities);
      for (const extension of extensions) {
        for (const [capability, pins] of Object.entries(extension.capabilities)) {
          if (pins.includes(endpoint.pin)) capabilities.add(capability);
          else capabilities.delete(capability);
        }
      }
      return { ...endpoint, capabilities: [...capabilities] };
    });
  }
  function hasCompatiblePins(
    endpoints: ReturnType<typeof freeEndpoints>,
    terminals: NonNullable<DeviceDefinition['terminals']>,
  ) {
    const assignment = new Map<string, string>();
    function assign(capability: string, visited: Set<string>) {
      for (const endpoint of endpoints) {
        if (
          !endpoint.capabilities.includes(capability) ||
          visited.has(endpoint.pin)
        )
          continue;
        visited.add(endpoint.pin);
        const current = assignment.get(endpoint.pin);
        if (!current || assign(current, visited)) {
          assignment.set(endpoint.pin, capability);
          return true;
        }
      }
      return false;
    }
    return terminals.every((terminal) =>
      assign(terminal.capability, new Set()),
    );
  }
  const compatibleInterfaces = computed(() =>
    interfaces.value.filter(
      (device) =>
        canUseParent(device) &&
        (device.available !== false || device.id === interfaceId.value) &&
        connectedTerminals.value.length > 0 &&
        hasCompatiblePins(freeEndpoints(device), connectedTerminals.value),
    ),
  );
  const supportsDirectConnection = computed(
    () =>
      !connectedTerminals.value.length ||
      !!chosenDevice.value?.pins ||
      !!chosenDevice.value?.hardware_interface ||
      chosenDevice.value?.interface === 'i2c',
  );
  const interfaceOptions = computed(() => [
    {
      value: '',
      label: t(
        supportsDirectConnection.value
          ? 'raspberryPiHeader'
          : 'chooseHardwareInterface',
      ),
    },
    ...compatibleInterfaces.value.map((parent) => ({
      value: parent.id,
      label: parent.name,
    })),
  ]);
  const connectionComplete = computed(() =>
    interfaceId.value
      ? connectedTerminals.value.length > 0 &&
        connectedTerminals.value.every((terminal) =>
          endpointsFor(terminal).some(
            (endpoint) => endpoint.id === terminalMap.value[terminal.id],
          ),
        )
      : supportsDirectConnection.value &&
        (usesI2cPinPicker.value
          ? !!selectedI2cRoute.value
          : pinsCount.value === chosenDevice.value?.pins),
  );
  function endpointsFor(terminal: (typeof connectedTerminals.value)[number]) {
    const parent = parentInterface.value;
    if (!parent) return [];
    const endpoints = freeEndpoints(parent);
    const mapped = new Set(
      Object.entries(terminalMap.value)
        .filter(([id]) => id !== terminal.id)
        .map(([, endpoint]) => endpoint),
    );
    const mappedPins = new Set(
      endpoints
        .filter((endpoint) => mapped.has(endpoint.id))
        .map((endpoint) => endpoint.pin),
    );
    return endpoints.filter(
      (endpoint) =>
        endpoint.capabilities.includes(terminal.capability) &&
        !mappedPins.has(endpoint.pin),
    );
  }
  const activeEndpoints = computed(() =>
    activeTerminal.value ? endpointsFor(activeTerminal.value) : [],
  );
  const interfacePinControls = computed(() => {
    const endpointPins = new Set(
      parentPinout.value?.endpoints.map((endpoint) => endpoint.pin),
    );
    const availablePins = new Set(
      activeEndpoints.value.map((endpoint) => endpoint.pin),
    );
    const selected = terminalPin(activeTerminal.value?.id);
    return Object.fromEntries(
      (parentPinout.value?.pins ?? [])
        .filter((pin) => endpointPins.has(pin.id))
        .map((pin) => {
          const label = t('hardwareBoardPin', [pin.label, pin.position]);
          return [
            pin.id,
            {
              disabled: !availablePins.has(pin.id),
              pressed: selected?.id === pin.id,
              title: label,
              label,
            },
          ];
        }),
    );
  });
  function terminalPin(terminalId?: string) {
    const pinout = parentPinout.value;
    const endpoint =
      terminalId &&
      pinout?.endpoints.find(
        (item) => item.id === terminalMap.value[terminalId],
      );
    return endpoint
      ? pinout?.pins.find((pin) => pin.id === endpoint.pin)
      : undefined;
  }
  function selectInterfacePin(pin: string) {
    const terminal = activeTerminal.value;
    const endpoint = activeEndpoints.value.find((item) => item.pin === pin);
    if (!terminal || !endpoint) return;
    if (terminalPin(terminal.id)?.id === pin) {
      delete terminalMap.value[terminal.id];
      activeTerminalId.value = terminal.id;
      return;
    }
    terminalMap.value[terminal.id] = endpoint.id;
    activeTerminalId.value =
      connectedTerminals.value.find((item) => !terminalMap.value[item.id])
        ?.id ?? terminal.id;
  }
  function changeInterface(next: string) {
    if (next === interfaceId.value) return;
    interfaceId.value = next;
    terminalMap.value = {};
    pinText.value = '';
  }
  function upstreamWires(
    spec: ReturnType<typeof definitionFor>,
    parent: Device | undefined,
    mapping: Record<string, string>,
  ): Record<string, HardwarePinConnection> {
    const hardware = parent && definitionFor(parent)?.hardware_interface;
    return Object.fromEntries(
      (spec?.terminals || []).flatMap((terminal) => {
        const endpoint = hardware?.endpoints.find(
          (item) => item.id === mapping[terminal.id],
        );
        const pin =
          endpoint && hardware?.pins.find((item) => item.id === endpoint.pin);
        return terminal.pin && pin && parent
          ? [
              [
                terminal.pin,
                {
                  label: `${parent.name} · ${pin.label}`,
                  capability: terminal.capability,
                },
              ],
            ]
          : [];
      }),
    );
  }
  function wiresFor(parent: Device, draft = false) {
    const definition = definitionFor(parent);
    const hardware = definition?.hardware_interface;
    if (!hardware) return {};
    const upstream = interfaces.value.find(
      (item) => item.id === parent.connection?.interface_id,
    );
    const wires = upstreamWires(
      definition,
      upstream,
      parent.connection?.terminals || {},
    );
    hardware.upstream?.forEach((pin, index) => {
      const gpio = (parent.upstream_pins || parent.pins)?.[index];
      if (gpio !== undefined)
        wires[pin] = {
          label: `GPIO ${gpio}`,
          capability: hardwarePinCapability(parent, definition, gpio, true),
        };
    });
    function add(
      label: string,
      spec: ReturnType<typeof definitionFor>,
      map: Record<string, string>,
    ) {
      for (const [terminalId, id] of Object.entries(map)) {
        const pin = hardware?.endpoints.find(
          (endpoint) => endpoint.id === id,
        )?.pin;
        const terminal = spec?.terminals?.find(
          (item) => item.id === terminalId,
        );
        if (pin)
          wires[pin] = {
            label: `${label} · ${terminal?.label ?? terminalId}`,
            capability: terminal?.capability,
          };
      }
    }
    for (const child of devices.value) {
      if (
        child.connection?.interface_id === parent.id &&
        (!draft || editingDeviceId.value !== child.id)
      ) {
        add(child.name, definitionFor(child), child.connection.terminals);
      }
    }
    if (draft)
      add(
        name.value || chosenDevice.value?.name || '',
        chosenDevice.value,
        terminalMap.value,
      );
    return wires;
  }
  const pinText = ref('');
  const optionsText = ref('{}');
  const pluginOptions = ref<Record<string, any>>({});
  const deviceModalOpen = ref(false);
  const componentTypeField = ref<HTMLElement | null>(null);
  const editingDeviceId = ref<string | null>(null);
  const busy = ref(false);
  const runningSetupAction = ref('');
  const flash = ref('');
  const saveError = ref('');
  const setupComplete = ref(false);
  const validPanel = ref(true);
  function definitionFor(device: Device) {
    return deviceDefinition(store.board, device);
  }
  const pinBindings = computed(() => {
    const bindings = new Map<string, Record<string, string>>();
    const parent = parentInterface.value;
    if (!interfacePin.value || !parent || parent.available === false)
      return bindings;
    for (const component of deviceKinds.value) {
      if (usesDataSourcesPage(component) || !component.terminals?.length)
        continue;
      const endpoints = freeEndpoints(parent, component);
      const clicked = endpoints.filter((endpoint) => endpoint.pin === interfacePin.value);
      const remaining = endpoints.filter((endpoint) => endpoint.pin !== interfacePin.value);
      for (const terminal of component.terminals) {
        const endpoint = clicked.find((item) =>
          item.capabilities.includes(terminal.capability),
        );
        if (
          endpoint &&
          hasCompatiblePins(
            remaining,
            component.terminals.filter((item) => item !== terminal),
          )
        ) {
          bindings.set(component.kind, { [terminal.id]: endpoint.id });
          break;
        }
      }
    }
    return bindings;
  });
  const componentTypes = computed(() =>
    deviceKinds.value.filter(
      (device) =>
        !usesDataSourcesPage(device) &&
        (interfacePin.value
          ? pinBindings.value.has(device.kind)
          : !!device.hardware_interface === addingInterface.value),
    ),
  );
  const { search: deviceSearch, matches: matchingDevices } =
    usePluginSearch(componentTypes);
  const deviceTypeOptions = computed(() =>
    componentTypes.value.map((device) => ({
      value: device.kind,
      label: device.name,
    })),
  );
  const matchingDeviceOptions = computed(() =>
    matchingDevices.value.map((device) => ({
      value: device.kind,
      label: device.name,
    })),
  );
  const headerPins = computed(() => store.board?.pins || []);
  const chosenDevice = computed(() =>
    store.board?.devices.find((device) => device.kind === kind.value),
  );
  const selectedPins = computed(() =>
    pinText.value
      .split(',')
      .map((value) => value.trim())
      .filter(Boolean)
      .map(Number)
      .filter(Number.isInteger),
  );
  const pinsCount = computed(() => selectedPins.value.length);
  const editingDevice = computed(() =>
    devices.value.find((device) => device.id === editingDeviceId.value),
  );
  const usesI2cPinPicker = computed(
    () => kind.value === 'lcd1602_pcf8574' && !interfaceId.value,
  );
  const gpioPinCount = computed(() =>
    usesI2cPinPicker.value ? 2 : (chosenDevice.value?.pins ?? 0),
  );
  const requiredPinRoles = computed(() =>
    usesI2cPinPicker.value
      ? ['i2c_sda', 'i2c_scl']
      : chosenDevice.value?.pin_roles || [],
  );
  const showBoardPinout = computed(
    () =>
      !interfaceId.value &&
      supportsDirectConnection.value &&
      gpioPinCount.value > 0,
  );
  const showSharedI2cPins = computed(
    () =>
      !interfaceId.value &&
      chosenDevice.value?.interface === 'i2c' &&
      gpioPinCount.value === 0,
  );
  const i2cRoutes = computed(() => {
    const routes = [...(store.board?.i2c_routes ?? [])];
    const saved = editingDevice.value;
    const [sda, scl] = saved?.shared_i2c_pins ?? [];
    const bus = saved?.options?.bus ?? 1;
    if (
      sda !== undefined &&
      scl !== undefined &&
      !routes.some((route) => route.bus === bus)
    ) {
      routes.push({ bus, pins: [sda, scl] });
    }
    return routes.filter((route) =>
      route.pins.every((bcm) =>
        store.devices.every(
          (device) =>
            device.id === editingDeviceId.value ||
            !occupiesGpio(device, bcm) ||
            ((device.options?.bus ?? 1) === route.bus &&
              route.pins.every(
                (pin, index) => device.shared_i2c_pins?.[index] === pin,
              )),
        ),
      ),
    );
  });
  const selectedI2cRoute = computed(() =>
    i2cRoutes.value.find(
      (route) =>
        route.pins.length === pinsCount.value &&
        route.pins.every((pin, index) => pin === selectedPins.value[index]),
    ),
  );
  const hasPinout = computed(
    () =>
      showBoardPinout.value ||
      showSharedI2cPins.value ||
      !!chosenDevice.value?.hardware_interface ||
      !!(parentPinout.value && activeTerminal.value),
  );
  const softwarePwmUnavailable = computed(
    () =>
      requiredPinRoles.value.includes('software_pwm') &&
      !headerPins.value.some((pin) => pin.functions.includes('software_pwm')),
  );
  function pinMessage(label: PluginText) {
    return translatePluginText(t, label, locale.value);
  }
  const pinSelectionHint = computed(() => {
    if (softwarePwmUnavailable.value) return t('softwarePwmUnavailable');
    const hint = chosenDevice.value?.pin_ui?.hint;
    return hint
      ? pinMessage(hint)
      : requiredPinRoles.value.length
        ? t('pinsAreFilteredBySignalRoleAnd')
        : t('chooseAvailablePins', chosenDevice.value?.pins ?? 1);
  });
  const pinWarnings = computed(() => [
    ...new Set(
      selectedPins.value.flatMap((bcm) => {
        const warning = chosenDevice.value?.pin_ui?.warnings?.[bcm];
        return warning ? [pinMessage(warning)] : [];
      }),
    ),
  ]);
  function pinAvailable(
    pin: (typeof headerPins.value)[number],
    spec = chosenDevice.value,
    index = selectedPins.value.length,
  ) {
    const { bcm } = pin;
    if (pin.kind !== 'gpio' || pin.reserved || bcm === null || !spec)
      return false;
    if (spec.kind === 'lcd1602_pcf8574') {
      return i2cRoutes.value.some(
        (route) =>
          route.pins[index] === bcm &&
          selectedPins.value
            .slice(0, index)
            .every((selected, slot) => route.pins[slot] === selected),
      );
    }
    if (index >= spec.pins) return false;
    const role = spec.pin_roles?.[index];
    if (role && role !== 'digital' && !pin.functions.includes(role))
      return false;
    const fixed = spec.pin_constraints?.fixed_bcm;
    if (fixed && bcm !== fixed[index]) return false;
    const owners = store.devices.filter(
      (device) =>
        device.id !== editingDeviceId.value && occupiesGpio(device, bcm),
    );
    return owners.every(
      (device) =>
        fixed &&
        role?.startsWith('i2c_') &&
        device.shared_i2c_pins?.includes(bcm),
    );
  }
  const selectablePins = computed(() =>
    headerPins.value.flatMap((pin) =>
      pin.bcm !== null &&
      (selectedPins.value.includes(pin.bcm) || pinAvailable(pin))
        ? [pin.bcm]
        : [],
    ),
  );
  const draftGpioWires = computed(() =>
    Object.fromEntries(
      selectedPins.value.flatMap((bcm, index) => {
        const label = gpioSignalLabel(index);
        return label
          ? [
              [
                String(bcm),
                { label, capability: requiredPinRoles.value[index] },
              ],
            ]
          : [];
      }),
    ),
  );

  watch(kind, () => {
    validPanel.value = true;
  });
  watch([kind, interfaceId], () => {
    activeTerminalId.value = '';
  });

  const duplicateName = computed(() =>
    deviceNameTaken(store.devices, name.value, editingDeviceId.value),
  );
  type ExtensionStatus = 'checking' | 'unavailable' | 'current' | 'builtin' | 'firmware_required' | 'install_required' | 'failed';
  const extensionStatuses = ref<Record<string, ExtensionStatus>>({});
  const selectedExtensions = computed(() => {
    const parent = parentInterface.value;
    if (!parent || !isPicoInterface(parent.kind)) return [];
    return chosenDevice.value?.pico_extensions?.filter((item) => item.boards.includes(parent.kind)) ?? [];
  });
  const pendingExtensions = computed(() => selectedExtensions.value.flatMap((extension) => {
    const status = extensionStatuses.value[extension.id] ?? 'checking';
    return status === 'current' || status === 'builtin' ? [] : [{ ...extension, status }];
  }));
  let extensionRequest = 0;

  async function checkExtensions() {
    const request = ++extensionRequest;
    const parent = interfaceId.value;
    const deviceKind = kind.value;
    extensionStatuses.value = {};
    if (!deviceModalOpen.value || !selectedExtensions.value.length) return;
    try {
      const result = await $fetch<{ extensions: Record<string, ExtensionStatus> }>(
        `/api/devices/${encodeURIComponent(parent)}/pico-extensions`,
        { query: { kind: deviceKind } },
      );
      if (request === extensionRequest) extensionStatuses.value = result.extensions;
    } catch {
      if (request === extensionRequest) extensionStatuses.value = Object.fromEntries(
        selectedExtensions.value.map((item) => [item.id, 'unavailable']),
      );
    }
  }

  const selectedExtensionRevisions = computed(() => selectedExtensions.value.map((item) => item.revision).join(','));
  watch([kind, interfaceId, selectedExtensionRevisions, deviceModalOpen], checkExtensions);

  async function installExtension(extensionId: string) {
    const parent = parentInterface.value;
    if (!parent || busy.value) return;
    const deviceKind = kind.value;
    busy.value = true;
    saveError.value = '';
    try {
      if (!(await ask({
        title: t('picoExtension.install'),
        description: t('picoExtension.confirm', { board: parent.name, extension: extensionId }),
        action: t('picoExtension.install'),
      }))) return;
      await $fetch(`/api/devices/${encodeURIComponent(parent.id)}/pico-extensions`, {
        method: 'POST',
        query: { kind: deviceKind, extension_id: extensionId },
      });
    } catch (error: unknown) {
      saveError.value = apiErrorMessage(error, t('actionFailed'));
    } finally {
      await checkExtensions();
      busy.value = false;
    }
  }

  const canSave = computed(
    () =>
      !busy.value &&
      validPanel.value &&
      !duplicateName.value &&
      !!name.value.trim() &&
      connectionComplete.value &&
      (!pendingExtensions.value.length ||
        (editingDevice.value?.kind === kind.value &&
          editingDevice.value?.connection?.interface_id === interfaceId.value &&
          connectedTerminals.value.every((terminal) =>
            terminalMap.value[terminal.id] === editingDevice.value?.connection?.terminals[terminal.id],
          ))),
  );

  type FirmwareStatus = 'unknown' | 'current' | 'required' | 'checking' | 'unavailable'
  const firmwareStatus = ref<FirmwareStatus>('unknown')
  const mockPico = ref(false)
  const wirelessFirmware = ref<boolean | null>(null)
  let statusRequest = 0

  async function checkFirmware() {
    const request = ++statusRequest
    const id = editingDeviceId.value
    mockPico.value = false
    wirelessFirmware.value = null
    if (!deviceModalOpen.value || !isPicoInterface(kind.value) || !id) {
      firmwareStatus.value = 'unknown'
      return
    }
    firmwareStatus.value = 'checking'
    try {
      const result = await $fetch<{ status: FirmwareStatus, mock: boolean, wireless?: boolean }>(
        `/api/devices/${id}/pico-firmware`,
        { query: { check_wireless: editingDevice.value?.options?.transport === 'mqtt' }, timeout: 15000, retry: 0 },
      )
      if (request !== statusRequest) return
      firmwareStatus.value = result.status
      mockPico.value = result.mock
      wirelessFirmware.value = result.wireless ?? false
    } catch {
      if (request === statusRequest) {
        firmwareStatus.value = 'unavailable'
        wirelessFirmware.value = false
      }
    }
  }

  watch([kind, editingDeviceId, deviceModalOpen], checkFirmware)

  const picoSettingsChanged = computed(() => {
    const draft = pluginOptions.value
    const saved = defaultsFor(kind.value, editingDevice.value?.options)
    const keys = ['transport', 'board_id', 'allow_python']
    if (draft.transport === 'mqtt')
      keys.push('wifi_ssid', 'wifi_password', 'broker', 'port', 'username', 'password', 'tls')
    return keys.some(key => {
      if (key === 'port') return Number(saved[key]) !== Number(draft[key])
      return JSON.stringify(saved[key] ?? '') !== JSON.stringify(draft[key] ?? '')
    })
  })

  const picoStatus = computed(() => {
    if (!isPicoInterface(kind.value) || !editingDeviceId.value) return ''
    if (mockPico.value) return 'mock'
    if (firmwareStatus.value === 'checking') return 'checking'
    return picoSettingsChanged.value ? 'required' : firmwareStatus.value
  })
  const firmwareRequired = computed(() =>
    ['checking', 'required', 'unavailable'].includes(picoStatus.value),
  )

  function submitDevice(event: SubmitEvent) {
    const action = chosenDevice.value?.setup_help?.actions?.find(
      (item) =>
        item.name === event.submitter?.getAttribute('data-setup-action'),
    );
    return addDevice(action);
  }

  async function addDevice(action?: PluginSetupAction, provision?: (id: string) => Promise<void>) {
    if (!canSave.value || (firmwareRequired.value && !action && !provision)) return;
    busy.value = true;
    saveError.value = '';
    setupComplete.value = false;
    try {
      if (action) {
        const label = pluginText(action.label);
        if (
          !(await ask({
            title: label,
            description: pluginText(action.confirm),
            action: label,
          }))
        )
          return;
        runningSetupAction.value = action.name;
      }
      let options: object;
      try {
        options = { ...JSON.parse(optionsText.value), ...pluginOptions.value };
      } catch {
        throw new Error(t('advancedOptionsMustBeValidJson'));
      }
      const route = usesI2cPinPicker.value ? selectedI2cRoute.value : undefined;
      if (route)
        options = {
          ...options,
          bus: route.bus,
          sda_gpio: route.pins[0],
          scl_gpio: route.pins[1],
        };
      const payload = {
        name: name.value.trim(),
        kind: kind.value,
        ...(interfaceId.value
          ? {
              connection: {
                interface_id: interfaceId.value,
                terminals: terminalMap.value,
              },
            }
          : { pins: route ? [] : selectedPins.value }),
        options,
      };
      const device = editingDeviceId.value
        ? await store.updateDevice(editingDeviceId.value, payload, isPicoInterface(kind.value) && (!!provision || action?.name === 'install_firmware'))
        : await store.createDevice(payload);
      if (action || provision) {
        const saved = devices.value.find((item) => item.id === device.id);
        if (saved) openEdit(saved);
        else editingDeviceId.value = device.id;
        if (provision) return await provision(device.id);
        if (action) await store.executeAction(device, action.name);
        setupComplete.value = true;
        return;
      }
      closeDeviceModal();
    } catch (error: any) {
      saveError.value = apiErrorMessage(error, t('actionFailed'));
    } finally {
      if (isPicoInterface(kind.value)) await checkFirmware()
      runningSetupAction.value = '';
      busy.value = false;
    }
  }
  async function run(task: () => Promise<unknown>) {
    busy.value = true;
    flash.value = '';
    try {
      await task();
      flash.value = t('saved');
    } catch {
      // The shared store displays the API error in the layout.
    } finally {
      busy.value = false;
      setTimeout(() => (flash.value = ''), 3500);
    }
  }
  function selectPin(bcm: number) {
    const index = selectedPins.value.indexOf(bcm);
    if (index >= 0) {
      pinText.value = selectedPins.value.slice(0, index).join(', ');
      return;
    }
    const pin = headerPins.value.find((pin) => pin.bcm === bcm);
    if (pin && pinAvailable(pin))
      pinText.value = [...selectedPins.value, bcm].join(', ');
  }
  function openPin(bcm: number) {
    const assigned = usedBy(bcm);
    if (assigned) {
      openEdit(assigned);
      return;
    }
    closeDeviceModal();
    saveError.value = '';
    const pin = headerPins.value.find((pin) => pin.bcm === bcm);
    if (!chosenDevice.value?.pins) {
      kind.value =
        componentTypes.value.find(
          (component) => pin && pinAvailable(pin, component, 0),
        )?.kind ||
        componentTypes.value.find((component) => component.pins > 0)?.kind ||
        '';
    }
    name.value = '';
    optionsText.value = '{}';
    pluginOptions.value = defaultsFor(kind.value);
    pinText.value =
      !usesI2cPinPicker.value && pin && pinAvailable(pin, chosenDevice.value, 0)
        ? String(bcm)
        : '';
    deviceModalOpen.value = true;
  }
  async function openInterfacePin(parent: Device, pin: string) {
    const endpoints = definitionFor(parent)?.hardware_interface?.endpoints;
    const ids = new Set(
      endpoints
        ?.filter((endpoint) => endpoint.pin === pin)
        .map((endpoint) => endpoint.id),
    );
    const child = devices.value.find(
      (device) =>
        device.connection?.interface_id === parent.id &&
        Object.values(device.connection.terminals).some((endpoint) =>
          ids.has(endpoint),
        ),
    );
    if (child) {
      openEdit(child);
      return;
    }
    if (!ids.size || parent.available === false) return;
    closeDeviceModal();
    interfaceId.value = parent.id;
    interfacePin.value = pin;
    deviceModalOpen.value = true;
    await nextTick();
    componentTypeField.value?.querySelector('input')?.focus();
  }
  function openCreate(hardwareInterface = false) {
    closeDeviceModal();
    addingInterface.value = hardwareInterface;
    deviceModalOpen.value = true;
  }
  function openEdit(device: Device) {
    saveError.value = '';
    setupComplete.value = false;
    interfacePin.value = '';
    addingInterface.value = !!definitionFor(device)?.hardware_interface;
    interfaceId.value = device.connection?.interface_id || '';
    terminalMap.value = { ...device.connection?.terminals };
    editingDeviceId.value = device.id;
    kind.value = device.kind;
    name.value = device.name;
    const pins = usesI2cPinPicker.value
      ? device.shared_i2c_pins
      : device.pins || [device.pin];
    pinText.value = pins?.join(', ') ?? '';
    const details = device.options || {};
    pluginOptions.value = defaultsFor(kind.value, details);
    optionsText.value = JSON.stringify(
      Object.fromEntries(
        Object.entries(details).filter(
          ([key]) =>
            !(chosenDevice.value?.options_schema || []).some(
              (field) => field.name === key,
            ),
        ),
      ),
      null,
      2,
    );
    deviceModalOpen.value = true;
  }
  function closeDeviceModal() {
    addingInterface.value = false;
    interfacePin.value = '';
    interfaceId.value = '';
    terminalMap.value = {};
    kind.value = '';
    deviceModalOpen.value = false;
    deviceSearch.value = '';
    editingDeviceId.value = null;
    name.value = '';
    pinText.value = '';
    optionsText.value = '{}';
    pluginOptions.value = {};
    saveError.value = '';
    setupComplete.value = false;
  }
  function defaultsFor(deviceKind: string, current: Record<string, any> = {}) {
    const spec = deviceKinds.value.find((device) => device.kind === deviceKind);
    return Object.fromEntries(
      (spec?.options_schema || []).map((field: any) => [
        field.name,
        current[field.name] ?? field.default,
      ]),
    );
  }
  function changeDeviceKind(next: string) {
    if (interfacePin.value) {
      const binding = pinBindings.value.get(next);
      if (!binding) return;
      kind.value = next;
      terminalMap.value = { ...binding };
      pluginOptions.value = defaultsFor(next);
      return;
    }
    interfaceId.value = '';
    terminalMap.value = {};
    kind.value = next;
    const compatiblePins: number[] = [];
    for (const bcm of usesI2cPinPicker.value ? [] : selectedPins.value) {
      const pin = headerPins.value.find((item) => item.bcm === bcm);
      if (!pin || !pinAvailable(pin, chosenDevice.value, compatiblePins.length))
        break;
      compatiblePins.push(bcm);
    }
    pinText.value = compatiblePins.join(', ');
    pluginOptions.value = defaultsFor(next);
  }
  function removeDevice(device: Device) {
    void run(() => store.deleteDevice(device.id));
  }

  const editor = {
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
    pluginOptions,
    addDevice,
    picoStatus,
    picoSettingsChanged,
    wirelessFirmware,
    firmwareRequired,
    checkFirmware,
    pendingExtensions,
    checkExtensions,
    installExtension,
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
    componentTypeField,
  };
  provide(hardwareEditorKey, editor);
  return editor;
}
