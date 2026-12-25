import type {
  Board,
  Device,
  DeviceControl,
  DeviceDefinition,
} from '~/types/pinpilot';
import type { Workflow, WorkflowDraft } from '~/utils/workflow';

/** Shared helpers used across pages. */
export function definitionFor(
  board: Board | null,
  device: Device | undefined,
): DeviceDefinition | undefined {
  return device
    ? device.definition ||
        board?.devices.find((item) => item.kind === device.kind)
    : undefined;
}

export function exportedDevicePorts(board: Board | null, device?: Device) {
  return (
    device?.configured_outputs ?? definitionFor(board, device)?.outputs ?? []
  );
}

export function numericDevicePorts(board: Board | null, device?: Device) {
  return exportedDevicePorts(board, device).filter(
    (port) => port.type === 'number' || port.type === 'integer',
  );
}

export function deviceNameTaken(
  devices: Device[],
  name: string,
  editingId?: string | null,
): boolean {
  const key = name.trim().toLowerCase();
  if (
    devices
      .find((device) => device.id === editingId)
      ?.name.trim()
      .toLowerCase() === key
  )
    return false;
  return devices.some((device) => device.name.trim().toLowerCase() === key);
}

export function isSource(device: Device): boolean {
  return device.direction === 'source';
}

export function usesPin(device: Device, bcm: number): boolean {
  return (
    (device.pins || [device.pin]).includes(bcm) ||
    Boolean(device.shared_i2c_pins?.includes(bcm))
  );
}

export function hardwarePinCapability(
  device: Device,
  definition: DeviceDefinition | undefined,
  bcm: number,
  upstream: boolean,
) {
  if (device.shared_i2c_pins?.includes(bcm)) return 'i2c_transfer';
  const gpioPins = device.pins?.length ? device.pins : [device.pin];
  const role = definition?.pin_roles?.[gpioPins.indexOf(bcm)];
  if (role || !upstream) return role;
  if (definition?.interface === 'spi') return 'spi_transfer';
  if (isPicoInterface(device.kind) && device.options?.transport === 'uart')
    return 'uart_serial';
}

export function usesDataSourcesPage(
  component: Device | DeviceDefinition,
  board: Board | null = null,
): boolean {
  if (component.direction === 'source') return true;
  const definition =
    'pin' in component ? definitionFor(board, component) : component;
  if (
    definition?.hardware_interface ||
    definition?.terminals?.length ||
    ('connection' in component && component.connection)
  )
    return false;
  if (definition?.interface && definition.interface !== 'virtual') return false;
  if ('pin' in component)
    return component.pin === null && !component.pins?.length;
  return component.pins === 0;
}

export function standaloneSources(
  devices: Device[],
  board: Board | null,
): Device[] {
  return devices.filter(
    (device) => !device.workflow_only && usesDataSourcesPage(device, board),
  );
}

export function excludeUnusedWorkflowDevices(
  devices: Device[],
  workflows: Workflow[],
  currentDraft?: WorkflowDraft | null,
): Device[] {
  const referenced = new Set([
    ...workflows.flatMap((workflow) => [
      ...workflow.draft.steps.map((step) => step.device_id),
      ...(workflow.published_device_ids ?? []),
    ]),
    ...(currentDraft?.steps.map((step) => step.device_id) ?? []),
  ]);
  return devices.filter(
    (device) => !device.workflow_only || referenced.has(device.id),
  );
}

/** Status keys the backend reports alongside ports; never shown as values. */
const STATUS_KEYS = [
  'status_code',
  'ok',
  'error',
  'field_errors',
  'waiting_for_data',
  'available',
];

export function publishedSourcePorts(device: Device) {
  const configured =
    device.configured_outputs ?? device.definition?.outputs ?? [];
  const ports = Object.entries(device.ports || {});
  if (
    device.definition?.actions?.some(
      (action) => action.publish_result && action.dynamic_result,
    )
  )
    return ports;
  return ports.filter(
    ([name]) =>
      !STATUS_KEYS.includes(name) ||
      (device.definition?.setup_editor !== 'http' &&
        configured.some((port) => port.name === name)),
  );
}

export function rgbHex(reading: unknown): string {
  if (typeof reading === 'string' && /^#[\da-f]{6}$/i.test(reading))
    return reading;
  const value = Array.isArray(reading) ? reading : [];
  const channels = [0, 1, 2].map((index) => {
    const channel = Number(value[index]);
    const byte = Number.isFinite(channel)
      ? Math.round(Math.max(0, Math.min(1, channel)) * 255)
      : 0;
    return byte.toString(16).padStart(2, '0');
  });
  return `#${channels.join('')}`.toUpperCase();
}

export function controlActive(device: Device, control: DeviceControl): boolean {
  const value = control.output ? device.ports?.[control.output] : undefined;
  return Array.isArray(value) ? value.some(Boolean) : Boolean(value);
}

export function isPicoInterface(kind: string) {
  return kind === 'pico_interface' || kind === 'pico_wired_interface'
}
