import type { DeviceDefinition } from '~/types/pinpilot';

export function sourceCategory(
  definition: DeviceDefinition | undefined,
  kind: string,
): string {
  if (definition?.setup_editor === 'http') return 'HTTP';
  if (kind === 'ai_source') return 'AI';
  if (!definition) return 'Plugin';
  return definition.interface === 'virtual' ? 'System' : 'Plugin';
}
