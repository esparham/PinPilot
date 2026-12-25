import type { Board, Device, DeviceControl } from '~/types/pinpilot';
import { definitionFor, exportedDevicePorts } from '~/utils/pinpilot/devices';

export type WidgetKind =
  | 'number'
  | 'gauge'
  | 'chart'
  | 'status'
  | 'text'
  | 'control'
  | 'action'
  | 'workflow';
export interface DashboardWidget {
  id: string;
  title: string;
  kind: WidgetKind;
  target_id: string;
  binding: string;
  width: number;
  height: number;
  minimum: number;
  maximum: number;
  hours: number;
}
export interface Dashboard {
  id?: string;
  name: string;
  widgets: DashboardWidget[];
}
export interface WidgetChoice {
  kind: WidgetKind;
  binding: string;
  label: string;
  typeLabel?: string;
}

// A control is identified by its declared bindings, independent of manifest order or label.
export function controlKey(control: DeviceControl) {
  return JSON.stringify([
    control.type ?? 'action',
    control.action,
    control.off_action ?? '',
    control.parameter ?? '',
    control.output ?? '',
  ]);
}

export function dashboardPorts(board: Board | null, device: Device) {
  const definition = definitionFor(board, device);
  return exportedDevicePorts(board, device).filter((port) => {
    const declared = definition?.outputs?.find(
      (output) => output.name === port.name,
    );
    return (
      port.type !== 'secret' &&
      declared?.type !== 'secret' &&
      !declared?.hidden &&
      !declared?.workflow_only &&
      !('hidden' in port && port.hidden) &&
      !('workflow_only' in port && port.workflow_only)
    );
  });
}

export function dashboardControls(board: Board | null, device: Device) {
  const definition = definitionFor(board, device);
  return (definition?.controls ?? []).filter(
    (control) =>
      (!control.mock_only || device.mock) &&
      definition?.actions?.some((action) => action.name === control.action),
  );
}

export function dashboardActions(board: Board | null, device: Device) {
  return (definitionFor(board, device)?.actions ?? []).filter(
    (action) => !action.hidden,
  );
}

export function outputWidgetKinds(type?: string): WidgetKind[] {
  if (type === 'number' || type === 'integer')
    return ['number', 'gauge', 'chart'];
  if (type === 'boolean') return ['status'];
  return ['text'];
}
