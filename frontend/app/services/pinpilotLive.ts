import type { Machine } from '~/utils/stateMachine';
import { io, type Socket } from 'socket.io-client';
import type {
  ActivityEntry,
  Device,
  PinpilotState,
  WorkflowStepProgress,
  WorkflowWebhookReceipt,
} from '~/types/pinpilot';
import { isOlderState } from '~/utils/pinpilot/deviceState';

let liveSocket: Socket | null = null;
type DeviceEvent = {
  device: Pick<Device, 'id'>;
  event: string;
  payload: Record<string, unknown>;
};
const deviceEventListeners = new Set<(message: DeviceEvent) => void>();

export function onDeviceEvent(listener: (message: DeviceEvent) => void) {
  deviceEventListeners.add(listener);
  return () => {
    deviceEventListeners.delete(listener);
  };
}

let dashboardDevices: string[] = [];

export function watchDashboardDevices(ids: string[]) {
  dashboardDevices = ids;
  if (liveSocket?.connected)
    liveSocket.emit('dashboard_watch', dashboardDevices);
}

export function disconnectPinpilotLive() {
  liveSocket?.disconnect();
  liveSocket = null;
}

export function connectPinpilotLive(
  store: PinpilotState,
  replaceDevices: (devices: Device[]) => void,
  reload: () => Promise<void>,
) {
  if (liveSocket) return;
  // In `nuxt dev` the Vite proxy mishandles socket.io's websocket upgrade
  // and kills the dev server with EPIPE. Long-polling goes through the same
  // proxy cleanly, so development stays on polling; the packaged build is
  // served by FastAPI itself and upgrades normally.
  liveSocket = io(undefined, {
    path: '/socket.io',
    withCredentials: true,
    ...(import.meta.dev ? { transports: ['polling'] } : {}),
  });
  const refreshMachines = () => {
    void $fetch<Machine[]>('/api/state-machines')
      .then((items) => {
        store.stateMachines = items;
      })
      .catch(() => {});
  };
  liveSocket.on('connect', () => {
    store.connected = true;
    watchDashboardDevices(dashboardDevices);
    refreshMachines();
  });
  liveSocket.on('state_machine', refreshMachines);
  liveSocket.on('disconnect', () => {
    store.connected = false;
    store.workflowStepProgress = {};
  });
  liveSocket.on('device_snapshot', ({ devices }: { devices: Device[] }) => {
    replaceDevices(devices);
  });
  liveSocket.on('device_event', (message: DeviceEvent) => {
    for (const listener of deviceEventListeners) listener(message);
  });
  liveSocket.on('device_state', ({ device }: { device: Device }) => {
    const index = store.devices.findIndex(
      (item: Device) => item.id === device.id,
    );
    const current = store.devices[index];
    if (!current) void reload();
    else if (!isOlderState(device, current))
      store.devices[index] = { ...current, ...device };
  });
  liveSocket.on('device_removed', ({ id }: { id: string }) => {
    store.devices = store.devices.filter((device: Device) => device.id !== id);
    if (store.recordings)
      store.recordings = store.recordings.filter(
        (recording) => recording.device_id !== id,
      );
  });
  liveSocket.on(
    'workflow_webhook_received',
    (receipt: WorkflowWebhookReceipt) => {
      store.webhookReceipts = [
        receipt,
        ...store.webhookReceipts.filter(
          (item) => item.workflow_id !== receipt.workflow_id,
        ),
      ].slice(0, 30);
    },
  );
  liveSocket.on('workflow_step_progress', (event: WorkflowStepProgress) => {
    const key = `${event.run_id}:${event.step_id}`;
    store.workflowStepProgress[key] = event;
    if (!event.running) {
      const entry = store.workflowStepProgress[key];
      setTimeout(() => {
        if (store.workflowStepProgress[key] === entry)
          delete store.workflowStepProgress[key];
      }, 450);
    }
  });
  liveSocket.on('activity', (entry: ActivityEntry) => {
    store.activity = [entry, ...store.activity].slice(0, 200);
  });
}
