import type {
  ActivityEntry,
  Board,
  Device,
  PinpilotState,
  PluginCatalog,
  PreviewResult,
  Recording,
} from '~/types/pinpilot';
import type { Machine } from '~/utils/stateMachine';
import type { Workflow } from '~/utils/workflow';
import {
  connectPinpilotLive,
  disconnectPinpilotLive,
} from '~/services/pinpilotLive';
import { localizePluginMetadata } from '~/utils/pinpilot/pluginText';
import { apiErrorMessage } from '~/utils/errorHelp';
import { isOlderState } from '~/utils/pinpilot/deviceState';

// Keep existing imports working while the state, transport, and presentation helpers
// live in focused modules. Actions stay outside Nuxt's serializable useState value.
export type * from '~/types/pinpilot';
export {
  controlActive,
  definitionFor,
  deviceNameTaken,
  excludeUnusedWorkflowDevices,
  exportedDevicePorts,
  hardwarePinCapability,
  isSource,
  numericDevicePorts,
  publishedSourcePorts,
  rgbHex,
  standaloneSources,
  usesDataSourcesPage,
  usesPin,
} from '~/utils/pinpilot/devices';
export { outputStateLabel, statusText } from '~/utils/pinpilot/status';

export function usePinpilot() {
  const { t, locale } = useI18n();
  const state = useState<PinpilotState>('pinpilot-state', () => ({
    devices: [],
    workflows: [],
    stateMachines: [],
    board: null,
    plugins: [],
    pluginErrors: [],
    retiredTimers: [],
    activity: [],
    webhookReceipts: [],
    workflowStepProgress: {},
    connected: false,
    gpioMode: 'unknown',
    error: '',
    actionError: '',
    authenticated: false,
    setupRequired: false,
    user: null,
    recordings: null,
    recordingsError: false,
  }));
  const data = state.value;
  // Raw contracts remain serializable and retain every locale. Presentation updates
  // when the language changes; live state and action results always update raw data.
  const localized = {
    board: computed(
      () =>
        data.board && {
          ...data.board,
          devices: data.board.devices.map((definition) =>
            localizePluginMetadata(definition, locale.value),
          ),
        },
    ),
    plugins: computed(() =>
      data.plugins.map((plugin) => ({
        ...plugin,
        devices: plugin.devices.map((definition) =>
          localizePluginMetadata(definition, locale.value),
        ),
      })),
    ),
    devices: computed(() =>
      data.devices.map((device) => ({
        ...device,
        definition:
          device.definition &&
          localizePluginMetadata(device.definition, locale.value),
        configured_outputs:
          device.configured_outputs &&
          localizePluginMetadata(device.configured_outputs, locale.value),
      })),
    ),
  };
  let store: PinpilotState & Record<string, any>;

  function replaceDevices(devices: Device[]) {
    const current = new Map(data.devices.map((device) => [device.id, device]));
    data.devices = devices.map((device) => {
      const previous = current.get(device.id);
      return isOlderState(device, previous)
        ? { ...device, ...previous }
        : device;
    });
  }

  const actions = {
    async checkSession() {
      const session = await $fetch<{
        authenticated: boolean;
        setup_required: boolean;
        web_setup_enabled: boolean;
        user: { id: string; username: string } | null;
      }>('/api/auth/session', { credentials: 'include', cache: 'no-store' });
      if (!session.authenticated) {
        store.actionError = '';
        store.webhookReceipts = [];
        store.recordings = null;
        store.recordingsError = false;
      }
      store.authenticated = session.authenticated;
      store.setupRequired = session.setup_required;
      store.user = session.user;
      return session;
    },
    async login(username: string, password: string, code = '') {
      const result = await $fetch<{ two_factor_required?: boolean }>(
        '/api/auth/login',
        {
          method: 'POST',
          body: { username, password, code },
          credentials: 'include',
        },
      );
      if (result.two_factor_required) return false;
      const session = await store.checkSession();
      if (!session.authenticated)
        throw new Error(t('signedInButTheSessionCookieWas'));
      return true;
    },
    async setup(username: string, password: string) {
      store.user = await $fetch<{ id: string; username: string }>(
        '/api/auth/setup',
        {
          method: 'POST',
          body: { username, password },
          credentials: 'include',
        },
      );
      const session = await store.checkSession();
      if (!session.authenticated)
        throw new Error(t('accountCreatedButTheSessionCookieWas'));
    },
    async logout() {
      await $fetch('/api/auth/logout', {
        method: 'POST',
        credentials: 'include',
      });
      store.authenticated = false;
      store.user = null;
      store.actionError = '';
      store.webhookReceipts = [];
      store.recordings = null;
      store.recordingsError = false;
      disconnectPinpilotLive();
      store.connected = false;
    },
    async refreshRecordings() {
      try {
        store.recordings = await $fetch<Recording[]>(
          '/api/sensors/recordings',
          { cache: 'no-store' },
        );
        store.recordingsError = false;
      } catch {
        store.recordingsError = true;
      }
    },
    async load() {
      try {
        await store.checkSession();
        if (!store.authenticated) return;
        const results = await Promise.allSettled([
          $fetch<Device[]>('/api/devices', { credentials: 'include' }),
          $fetch<Board>('/api/board', { credentials: 'include' }),
          $fetch<PluginCatalog>('/api/plugins', { credentials: 'include' }),
          $fetch<ActivityEntry[]>('/api/activity?limit=120', {
            credentials: 'include',
          }),
          $fetch<Workflow[]>('/api/workflows', { credentials: 'include' }),
          store.refreshRecordings(),
        ]);
        const [devices, board, pluginData, activity, workflows] = results.map(
          (result) =>
            result.status === 'fulfilled' ? result.value : undefined,
        ) as [
          Device[] | undefined,
          Board | undefined,
          PluginCatalog | undefined,
          ActivityEntry[] | undefined,
          Workflow[] | undefined,
        ];
        if (workflows) store.workflows = workflows;
        if (devices) replaceDevices(devices);
        if (board) {
          store.board = board;
          store.gpioMode = board.gpio_mode;
        }
        if (pluginData) {
          store.plugins = pluginData.plugins;
          store.pluginErrors = pluginData.errors;
          store.retiredTimers = pluginData.retired_timers || [];
        }
        if (activity) store.activity = activity;
        store.stateMachines = await $fetch<Machine[]>('/api/state-machines', {
          credentials: 'include',
        }).catch(() => store.stateMachines ?? []);
        const failure = results.find((result) => result.status === 'rejected');
        if (failure?.status === 'rejected') {
          const error: any = failure.reason;
          store.error = apiErrorMessage(
            error,
            t('somePinpilotDataCouldNotBeLoaded'),
          );
          if (error?.status === 401 || error?.statusCode === 401)
            await navigateTo('/login');
        } else store.error = '';
      } catch (error: any) {
        store.error = apiErrorMessage(error, t('couldNotReachPinpilotApi'));
        if (error?.status === 401 || error?.statusCode === 401)
          await navigateTo('/login');
      }
    },
    connectLive() {
      connectPinpilotLive(data, replaceDevices, () => store.load());
    },
    reconnectLive() {
      disconnectPinpilotLive();
      store.connected = false;
      store.connectLive();
    },
    async selectBoard(model: string) {
      await $fetch('/api/board', {
        method: 'PUT',
        body: { model },
        credentials: 'include',
      });
      await store.load();
    },
    async createDevice(payload: object) {
      const device = await $fetch<Device>('/api/devices', {
        method: 'POST',
        body: payload,
        credentials: 'include',
      });
      await store.load();
      return device;
    },
    async updateDevice(id: string, payload: object, refreshFirmware = false) {
      const device = await $fetch<Device>(`/api/devices/${id}`, {
        method: 'PUT',
        query: refreshFirmware ? { refresh_firmware: true } : undefined,
        body: payload,
        credentials: 'include',
      });
      await store.load();
      return device;
    },
    async deleteDevice(id: string) {
      await $fetch(`/api/devices/${id}`, {
        method: 'DELETE',
        credentials: 'include',
      });
      await store.load();
    },
    async executeAction(
      device: Device,
      action: string,
      parameters: Record<string, any> = {},
    ) {
      const previous = data.devices.find((item) => item.id === device.id);
      const response = await $fetch<
        Device & {
          action_result?: unknown;
          execution_output?: {
            result: unknown;
            state: Record<string, unknown>;
          };
        }
      >(`/api/devices/${device.id}/actions`, {
        method: 'POST',
        body: { action, parameters },
        credentials: 'include',
      });
      const index = data.devices.findIndex((item) => item.id === device.id);
      const current = data.devices[index];
      // Live updates may already have delivered this result or a newer one.
      if (
        current &&
        !isOlderState(response, current) &&
        (response.state_at != null || current === previous)
      ) {
        const { action_result, execution_output, ...state } = response;
        data.devices[index] = { ...current, ...state };
      }
      return response;
    },

    async previewHttpSource(options: Record<string, any>, instanceId?: string) {
      return await $fetch<PreviewResult>('/api/sources/http/preview', {
        method: 'POST',
        body: { options, instance_id: instanceId },
        credentials: 'include',
      });
    },
    /** Re-resolve field mappings against a body already fetched, without re-requesting. */
    async resolveHttpFields(options: Record<string, any>, data: any) {
      return await $fetch<{
        ports: Record<string, any>;
        field_errors: Record<string, string>;
      }>('/api/sources/http/resolve', {
        method: 'POST',
        body: { options, data },
        credentials: 'include',
      });
    },
    async evaluateTransform(code: string, data: any) {
      return await $fetch<{
        ok: boolean;
        ports: Record<string, any>;
        error: string | null;
      }>('/api/sources/http/transform', {
        method: 'POST',
        body: { code, data },
        credentials: 'include',
      });
    },

    async installPackage(file: File) {
      await $fetch('/api/plugin-packages', {
        method: 'POST',
        body: file,
        credentials: 'include',
      });
      await store.load();
    },
    async removePlugin(pluginId: string) {
      await $fetch(`/api/plugins/${encodeURIComponent(pluginId)}`, {
        method: 'DELETE',
        credentials: 'include',
      });
      await store.load();
    },
  };

  // Keep functions out of useState: Nuxt serializes that state into the SSR
  // payload, and devalue cannot serialize methods. The facade exposes actions
  // while the underlying state remains plain, serializable data.
  store = new Proxy(data, {
    get(target, key, receiver) {
      if (typeof key === 'string' && key in actions) {
        const action = actions[key as keyof typeof actions];
        if (
          ![
            'selectBoard',
            'createDevice',
            'updateDevice',
            'deleteDevice',
            'executeAction',
            'installPackage',
            'removePlugin',
          ].includes(key)
        )
          return action;
        return async (...args: any[]) => {
          try {
            return await (action as Function)(...args);
          } catch (error) {
            data.actionError = apiErrorMessage(error, t('operationFailed'));
            throw error;
          }
        };
      }
      if (typeof key === 'string' && key in localized)
        return localized[key as keyof typeof localized].value;
      return Reflect.get(target, key, receiver);
    },
    set(target, key, value, receiver) {
      return Reflect.set(target, key, value, receiver);
    },
  }) as PinpilotState & Record<string, any>;
  return store;
}
