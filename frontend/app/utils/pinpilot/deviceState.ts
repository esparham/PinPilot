import type { Device } from '~/types/pinpilot';

export function isOlderState(incoming: Device, current?: Device) {
  return (
    incoming.state_at != null &&
    current?.state_at != null &&
    incoming.state_at < current.state_at
  );
}
