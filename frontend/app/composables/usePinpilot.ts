import { io, type Socket } from 'socket.io-client'
import type { Workflow, WorkflowDraft } from '~/utils/workflow'

export interface Device {
  id: string; name: string; kind: string; direction?: string; pin: number | null; pins?: number[]; shared_i2c_pins?: number[]
  value: any; ports?: Record<string, any>; mock: boolean; available?: boolean; workflow_only?: boolean
  error?: string; options?: Record<string, any>; field_errors?: Record<string, string>
  connection?: { interface_id: string; terminals: Record<string, string> }
  upstream_pins?: number[]
  configured_secret_options?: string[]
  state_at?: number | null
  last_read_at?: number | null
  status_code?: number | null; ok?: boolean
  sensor_error?: string | null; waiting_for_data?: boolean
  /** Ports this configured device publishes, including mapped fields. */
  definition?: DeviceDefinition
  configured_outputs?: Array<{ name: string; label?: string; type?: string; unit?: string }>
}
export interface WorkflowWebhookReceipt {
  workflow_id: string
  received_at: number
  payload: Record<string, unknown>
}
export interface ActivityEntry {
  id: string; seq: number; at: number; kind: string; level: string
  message: string; device_id: string | null; device_name: string | null
  detail: Record<string, any>
}
export interface PortDefinition {
  name: string; label: string; type: string; unit?: string; hidden?: boolean; workflow_only?: boolean; nullable?: boolean
}
interface StatusOutput {
  output: string
  labels?: Partial<Record<'true' | 'false', string>>
  format?: 'percent' | 'rgb' | 'text' | 'count'
}
type DeviceStatus = (StatusOutput | { outputs: Array<string | StatusOutput> }) & {
  message?: string
  waiting?: string
  error?: string
}
export interface DeviceControl {
  type?: 'action' | 'toggle' | 'hold' | 'range' | 'color'
  action: string
  parameter?: string
  output?: string
  off_action?: string
  label?: string
  off_label?: string
  mock_only?: boolean
}
export interface HardwareInterface {
  layout?: 'block' | 'dual_inline'
  pins: Array<{ id: string; label: string; position: number; role: string; functions?: string[] }>
  upstream?: string[]
  endpoints: Array<{ id: string; pin: string; capabilities: string[] }>
}
export interface HardwarePinConnection {
  label: string
  capability?: string
}
export type PluginText = string | Record<string, string>
export interface PluginSetupAction {
  name: string
  label: PluginText
  confirm: PluginText
}
export interface DeviceDefinition {
  setup_help?: {
    title: PluginText
    description: PluginText
    links: Array<{ label: PluginText; url: string; download?: string }>
    actions?: PluginSetupAction[]
  }
  hardware_interface?: HardwareInterface
  terminals?: Array<{ id: string; label: string; capability: string; pin?: string; optional_capabilities?: string[] }>
  kind: string; name: string; direction: string; interface: string; pins: number
  virtual?: boolean; description: string; icon?: string
  protocol?: number; bundled?: boolean; setup_editor?: string; panels?: { setup?: string; live?: string; source?: string }; preview?: boolean
  events?: Array<{ name: string; label: string; payload?: PortDefinition[]; sample_from_outputs?: boolean }>
  actions?: Array<{ name: string; label: string; parameters?: any[]; result?: PortDefinition[]; publish_result?: boolean; dynamic_result?: boolean; hidden?: boolean; sample_interval_ms?: number }>
  outputs?: PortDefinition[]
  status?: DeviceStatus
  controls?: DeviceControl[]
  pin_ui?: { labels?: string[]; hint?: string; warnings?: Record<string, string> }
  options_schema?: any[]
  pin_roles?: string[]; pin_constraints?: Record<string, any>
}
export interface PluginSummary {
  plugin_id: string
  name: string
  version: string
  author?: string
  author_url?: string
  repository_url?: string
  builtin: boolean
  editable?: boolean
  file: string
  group: 'data_sources' | 'hardware'
  devices: DeviceDefinition[]
}
interface PluginCatalog {
  plugins: PluginSummary[]
  errors: { file: string; error: string; plugin_id?: string }[]
  retired_timers: { id: string; name: string; interval_seconds: number; action: string }[]
}
export interface Board {
  model: string; name: string; detected: boolean; detected_model?: string
  header_size: number; gpio_mode: string
  i2c_routes?: Array<{ bus: number; pins: [number, number] }>
  pins: Array<{ physical: number; label: string; bcm: number | null; kind: string; signal?: string | null; functions: string[]; reserved: boolean }>
  models: Array<{ model: string; name: string }>
  devices: DeviceDefinition[]
}
export interface PreviewResult {
  status_code: number; ok: boolean; content_type: string; data: any
  paths: string[]
  fields?: any[]
  ports?: Record<string, any>
  field_errors?: Record<string, string>
}

export interface FieldMapping {
  name: string
  path: string
  type: string
  reduce: string
  map: string
  label: string
  unit: string
}

type Recording = { device_id: string; port: string }

type WorkflowStepProgress = {
  workflow_id: string | null; progress_id: string | null; run_id: string; step_id: string; running: boolean
}

type PinpilotState = {
  devices: Device[]; workflows: Workflow[]; board: Board | null
  plugins: PluginSummary[]; pluginErrors: PluginCatalog['errors']; retiredTimers: PluginCatalog['retired_timers']; activity: ActivityEntry[]; webhookReceipts: WorkflowWebhookReceipt[]
  connected: boolean; gpioMode: string; error: string
  workflowStepProgress: Record<string, WorkflowStepProgress>
  authenticated: boolean; setupRequired: boolean
  recordings: Recording[] | null; recordingsError: boolean
  user: { id: string; username: string } | null
  [key: string]: any
}

let liveSocket: Socket | null = null

export function usePinpilot() {
  const { t } = useI18n()
  const state = useState<PinpilotState>('pinpilot-state', () => ({
    devices: [], workflows: [], board: null, plugins: [], pluginErrors: [], retiredTimers: [],
    activity: [], webhookReceipts: [], workflowStepProgress: {}, connected: false, gpioMode: 'unknown', error: '',
    authenticated: false, setupRequired: false, user: null, recordings: null, recordingsError: false,
  }))
  const data = state.value
  let store: PinpilotState & Record<string, any>

  function isOlderState(incoming: Device, current?: Device) {
    return incoming.state_at != null && current?.state_at != null && incoming.state_at < current.state_at
  }

  function replaceDevices(devices: Device[]) {
    const current = new Map(store.devices.map(device => [device.id, device]))
    store.devices = devices.map(device => {
      const previous = current.get(device.id)
      return isOlderState(device, previous) ? { ...device, ...previous } : device
    })
  }

  const actions = {
    async checkSession() {
      const session = await $fetch<{ authenticated: boolean; setup_required: boolean; web_setup_enabled: boolean; user: { id: string; username: string } | null }>(
        '/api/auth/session', { credentials: 'include', cache: 'no-store' },
      )
      if (!session.authenticated) {
        store.webhookReceipts = []
        store.recordings = null
        store.recordingsError = false
      }
      store.authenticated = session.authenticated
      store.setupRequired = session.setup_required
      store.user = session.user
      return session
    },
    async login(username: string, password: string) {
      store.user = await $fetch('/api/auth/login', { method: 'POST', body: { username, password }, credentials: 'include' }) as { id: string; username: string }
      const session = await store.checkSession()
      if (!session.authenticated) throw new Error(t('signedInButTheSessionCookieWas'))
    },
    async setup(username: string, password: string) {
      store.user = await $fetch('/api/auth/setup', { method: 'POST', body: { username, password }, credentials: 'include' }) as { id: string; username: string }
      const session = await store.checkSession()
      if (!session.authenticated) throw new Error(t('accountCreatedButTheSessionCookieWas'))
    },
    async logout() {
      await $fetch('/api/auth/logout', { method: 'POST', credentials: 'include' })
      store.authenticated = false; store.user = null
      store.webhookReceipts = []
      store.recordings = null; store.recordingsError = false
      liveSocket?.disconnect(); liveSocket = null; store.connected = false
    },
    async refreshRecordings() {
      try {
        store.recordings = await $fetch<Recording[]>('/api/sensors/recordings', { cache: 'no-store' })
        store.recordingsError = false
      } catch {
        store.recordingsError = true
      }
    },
    async load() {
      try {
        await store.checkSession()
        if (!store.authenticated) return
        const results = await Promise.allSettled([
          $fetch<Device[]>('/api/devices', { credentials: 'include' }),
          $fetch<Board>('/api/board', { credentials: 'include' }),
          $fetch<PluginCatalog>('/api/plugins', { credentials: 'include' }),
          $fetch<ActivityEntry[]>('/api/activity?limit=120', { credentials: 'include' }),
          $fetch<Workflow[]>('/api/workflows', { credentials: 'include' }),
          store.refreshRecordings(),
        ])
        const [devices, board, pluginData, activity, workflows] = results.map(
          result => result.status === 'fulfilled' ? result.value : undefined,
        ) as [Device[] | undefined, Board | undefined, PluginCatalog | undefined, ActivityEntry[] | undefined, Workflow[] | undefined]
        if (workflows) store.workflows = workflows
        if (devices) replaceDevices(devices)
        if (board) { store.board = board; store.gpioMode = board.gpio_mode }
        if (pluginData) { store.plugins = pluginData.plugins; store.pluginErrors = pluginData.errors; store.retiredTimers = pluginData.retired_timers || [] }
        if (activity) store.activity = activity
        const failure = results.find(result => result.status === 'rejected')
        if (failure?.status === 'rejected') {
          const error: any = failure.reason
          store.error = error?.data?.detail || error?.message || t('somePinpilotDataCouldNotBeLoaded')
          if (error?.status === 401 || error?.statusCode === 401) await navigateTo('/login')
        } else store.error = ''
      } catch (error: any) {
        store.error = error?.data?.detail || t('couldNotReachPinpilotApi')
        if (error?.status === 401 || error?.statusCode === 401) await navigateTo('/login')
      }
    },
    connectLive() {
      if (liveSocket) return
      // In `nuxt dev` the Vite proxy mishandles socket.io's websocket upgrade
      // and kills the dev server with EPIPE. Long-polling goes through the same
      // proxy cleanly, so development stays on polling; the packaged build is
      // served by FastAPI itself and upgrades normally.
      liveSocket = io(undefined, {
        path: '/socket.io',
        withCredentials: true,
        ...(import.meta.dev ? { transports: ['polling'] } : {}),
      })
      liveSocket.on('connect', () => { store.connected = true })
      liveSocket.on('disconnect', () => {
        store.connected = false
        store.workflowStepProgress = {}
      })
      liveSocket.on('device_snapshot', ({ devices }: { devices: Device[] }) => { replaceDevices(devices) })
      liveSocket.on('device_state', ({ device }: { device: Device }) => {
        const index = store.devices.findIndex((item: Device) => item.id === device.id)
        const current = store.devices[index]
        if (!current) void store.load()
        else if (!isOlderState(device, current)) store.devices[index] = { ...current, ...device }
      })
      liveSocket.on('device_removed', ({ id }: { id: string }) => {
        store.devices = store.devices.filter((device: Device) => device.id !== id)
        if (store.recordings) store.recordings = store.recordings.filter(recording => recording.device_id !== id)
      })
      liveSocket.on('workflow_webhook_received', (receipt: WorkflowWebhookReceipt) => {
        store.webhookReceipts = [receipt, ...store.webhookReceipts.filter(item => item.workflow_id !== receipt.workflow_id)].slice(0, 30)
      })
      liveSocket.on('workflow_step_progress', (event: WorkflowStepProgress) => {
        const key = `${event.run_id}:${event.step_id}`
        store.workflowStepProgress[key] = event
        if (!event.running) {
          const entry = store.workflowStepProgress[key]
          setTimeout(() => {
            if (store.workflowStepProgress[key] === entry) delete store.workflowStepProgress[key]
          }, 450)
        }
      })
      liveSocket.on('activity', (entry: ActivityEntry) => {
        store.activity = [entry, ...store.activity].slice(0, 200)
      })
    },
    async selectBoard(model: string) { await $fetch('/api/board', { method: 'PUT', body: { model }, credentials: 'include' }); await store.load() },
    async createDevice(payload: object) {
      const device = await $fetch<Device>('/api/devices', { method: 'POST', body: payload, credentials: 'include' })
      await store.load()
      return device
    },
    async updateDevice(id: string, payload: object) {
      const device = await $fetch<Device>(`/api/devices/${id}`, { method: 'PUT', body: payload, credentials: 'include' })
      await store.load()
      return device
    },
    async deleteDevice(id: string) { await $fetch(`/api/devices/${id}`, { method: 'DELETE', credentials: 'include' }); await store.load() },
    async executeAction(device: Device, action: string, parameters: Record<string, any> = {}) {
      const previous = store.devices.find(item => item.id === device.id)
      const response = await $fetch<Device & { action_result?: unknown; execution_output?: { result: unknown; state: Record<string, unknown> } }>(`/api/devices/${device.id}/actions`, { method: 'POST', body: { action, parameters }, credentials: 'include' })
      const index = store.devices.findIndex(item => item.id === device.id)
      const current = store.devices[index]
      // Live updates may already have delivered this result or a newer one.
      if (current && !isOlderState(response, current) && (response.state_at != null || current === previous)) {
        const { action_result, execution_output, ...state } = response
        store.devices[index] = { ...current, ...state }
      }
      return response
    },

    async previewHttpSource(options: Record<string, any>, instanceId?: string) {
      return await $fetch<PreviewResult>('/api/sources/http/preview', {
        method: 'POST', body: { options, instance_id: instanceId }, credentials: 'include',
      })
    },
    /** Re-resolve field mappings against a body already fetched, without re-requesting. */
    async resolveHttpFields(options: Record<string, any>, data: any) {
      return await $fetch<{ ports: Record<string, any>; field_errors: Record<string, string> }>('/api/sources/http/resolve', {
        method: 'POST', body: { options, data }, credentials: 'include',
      })
    },
    async evaluateTransform(code: string, data: any) {
      return await $fetch<{ ok: boolean; ports: Record<string, any>; error: string | null }>(
        '/api/sources/http/transform', { method: 'POST', body: { code, data }, credentials: 'include' },
      )
    },

    async installPackage(file: File) {
      await $fetch('/api/plugin-packages', { method: 'POST', body: file, credentials: 'include' })
      await store.load()
    },
    async removePlugin(pluginId: string) {
      await $fetch(`/api/plugins/${encodeURIComponent(pluginId)}`, { method: 'DELETE', credentials: 'include' })
      await store.load()
    },
  }

  // Keep functions out of useState: Nuxt serializes that state into the SSR
  // payload, and devalue cannot serialize methods. The facade exposes actions
  // while the underlying state remains plain, serializable data.
  store = new Proxy(data, {
    get(target, key, receiver) {
      if (typeof key === 'string' && key in actions) return actions[key as keyof typeof actions]
      return Reflect.get(target, key, receiver)
    },
    set(target, key, value, receiver) {
      return Reflect.set(target, key, value, receiver)
    },
  }) as PinpilotState & Record<string, any>
  return store
}

/** Shared helpers used across pages. */
export function definitionFor(board: Board | null, device: Device | undefined): DeviceDefinition | undefined {
  return device ? device.definition || board?.devices.find(item => item.kind === device.kind) : undefined
}

export function exportedDevicePorts(board: Board | null, device?: Device) {
  return device?.configured_outputs ?? definitionFor(board, device)?.outputs ?? []
}

export function numericDevicePorts(board: Board | null, device?: Device) {
  return exportedDevicePorts(board, device).filter(port => port.type === 'number' || port.type === 'integer')
}

export function deviceNameTaken(devices: Device[], name: string, editingId?: string | null): boolean {
  const key = name.trim().toLowerCase()
  if (devices.find(device => device.id === editingId)?.name.trim().toLowerCase() === key) return false
  return devices.some(device => device.name.trim().toLowerCase() === key)
}

export function isSource(device: Device): boolean {
  return device.direction === 'source'
}

export function usesPin(device: Device, bcm: number): boolean {
  return (device.pins || [device.pin]).includes(bcm) || Boolean(device.shared_i2c_pins?.includes(bcm))
}

export function hardwarePinCapability(device: Device, definition: DeviceDefinition | undefined, bcm: number, upstream: boolean) {
  if (device.shared_i2c_pins?.includes(bcm)) return 'i2c_transfer'
  const gpioPins = device.pins?.length ? device.pins : [device.pin]
  const role = definition?.pin_roles?.[gpioPins.indexOf(bcm)]
  if (role || !upstream) return role
  if (definition?.interface === 'spi') return 'spi_transfer'
  if (device.kind === 'pico_interface' && device.options?.transport === 'uart') return 'uart_serial'
}

export function usesDataSourcesPage(component: Device | DeviceDefinition, board: Board | null = null): boolean {
  if (component.direction === 'source') return true
  const definition = 'pin' in component ? definitionFor(board, component) : component
  if (definition?.hardware_interface || definition?.terminals?.length || ('connection' in component && component.connection)) return false
  if (definition?.interface && definition.interface !== 'virtual') return false
  if ('pin' in component) return component.pin === null && !component.pins?.length
  return component.pins === 0
}

export function standaloneSources(devices: Device[], board: Board | null): Device[] {
  return devices.filter(device => !device.workflow_only && usesDataSourcesPage(device, board))
}

export function excludeUnusedWorkflowDevices(devices: Device[], workflows: Workflow[], currentDraft?: WorkflowDraft | null): Device[] {
  const referenced = new Set([
    ...workflows.flatMap(workflow => [
      ...workflow.draft.steps.map(step => step.device_id),
      ...(workflow.published_device_ids ?? []),
    ]),
    ...(currentDraft?.steps.map(step => step.device_id) ?? []),
  ])
  return devices.filter(device => !device.workflow_only || referenced.has(device.id))
}

/** Status keys the backend reports alongside ports; never shown as values. */
const STATUS_KEYS = ['status_code', 'ok', 'error', 'field_errors', 'waiting_for_data', 'available']

export function publishedSourcePorts(device: Device) {
  const configured = device.configured_outputs ?? device.definition?.outputs ?? []
  const ports = Object.entries(device.ports || {})
  if (device.definition?.actions?.some(action => action.publish_result && action.dynamic_result)) return ports
  return ports.filter(([name]) => !STATUS_KEYS.includes(name)
    || (device.definition?.setup_editor !== 'http' && configured.some(port => port.name === name)))
}

type Translate = ReturnType<typeof useI18n>['t']

function formatPort(t: Translate, value: any, unit?: string): string {
  if (value === null || value === undefined) return '—'
  if (Array.isArray(value)) {
    // Summarise rather than dump: a status line is a glance, not a payload.
    const scalar = value.every(item => item === null || typeof item !== 'object')
    if (!scalar) return t('itemCount', value.length)
    const shown = value.slice(0, 3).map(item => String(item))
    return `${shown.join(', ')}${value.length > 3 ? ', …' : ''}`
  }
  if (typeof value === 'object') return t('fieldCount', Object.keys(value).length)
  const text = String(value)
  const clipped = text.length > 40 ? `${text.slice(0, 40)}…` : text
  return unit ? `${clipped} ${unit}` : clipped
}

/**
 * One-line status for any source, built from the ports it actually publishes.
 *
 * Deliberately not per-kind: a source is a plugin, so a third-party plugin with
 * no frontend changes gets a real status line. Declared outputs give the labels
 * and units; the live ports give the values. A single-output source reads as a
 * plain reading (``21.5 °C``), a multi-output source as a short list.
 */
function sourceStatusText(t: Translate, device: Device, board: Board | null): string {
  const ports = device.ports || {}
  const definition = definitionFor(board, device)
  const declared = device.configured_outputs ?? definition?.outputs ?? []
  const names = publishedSourcePorts(device).map(([name]) => name)

  // A plugin can report its own health; say so plainly rather than showing "—".
  if (device.available === false) return t('unavailableOnThisHost')
  if (device.error) return String(device.error).slice(0, 90)
  if (!names.length) {
    if (definition?.actions?.some(action => action.publish_result)) return t('waitingForFirstRun')
    return device.waiting_for_data ? t('waitingForFirstReading') : t('noPortsPublished')
  }

  if (names.length === 1) {
    const only = declared.find(output => output.name === names[0])
    const value = ports[names[0]]
    if (value === null || value === undefined) return t('valueUnavailable', [only?.label || names[0]])
    return formatPort(t, value, only?.unit)
  }

  const shown = names.slice(0, 3).map((name) => {
    const output = declared.find(item => item.name === name)
    return `${output?.label || name}: ${formatPort(t, ports[name], output?.unit)}`
  })
  return `${shown.join(' · ')}${names.length > 3 ? t('valueMore', [names.length - 3]) : ''}`
}

const statusTranslation = { missingWarn: false, fallbackWarn: false }

export function outputStateLabel(t: Translate, status: DeviceStatus | undefined, name: string, value: unknown) {
  if (!status || typeof value !== 'boolean') return
  const entries = 'outputs' in status ? status.outputs : [status]
  const output = entries.find((entry): entry is StatusOutput => typeof entry !== 'string' && entry.output === name)
  const label = output?.labels?.[value ? 'true' : 'false']
  return label ? t(label, [], statusTranslation) : undefined
}

function formatStatusReading(t: Translate, value: unknown, output: StatusOutput, unit: string | undefined, hasMessage: boolean): string {
  if (value === undefined || value === null) return '—'
  const label = outputStateLabel(t, output, output.output, value)
  if (label) return label
  if (output.format === 'percent' && typeof value === 'number') {
    const percent = Math.round(value * 100)
    return hasMessage ? String(percent) : `${percent}%`
  }
  if (output.format === 'rgb') return rgbHex(value)
  if (output.format === 'text') return String(value)
  return formatPort(t, value, unit)
}

function configuredStatusText(t: Translate, device: Device, board: Board | null, status: DeviceStatus): string {
  const error = device.sensor_error || device.error
  if (error && !status.error) return error
  if (device.available === false) return t('unavailableOnThisHost')
  if (error && status.error) return t(status.error, [], statusTranslation)

  const entries = 'outputs' in status ? status.outputs : [status]
  const outputs = entries.map(entry => typeof entry === 'string' ? { output: entry } : entry)
  const values = outputs.map(output => device.ports?.[output.output])
  if (values.every(value => value === undefined || value === null)) {
    return t(status.waiting ?? 'waitingForFirstReading', [], statusTranslation)
  }
  const messageOptions = { ...statusTranslation, default: true }
  if ('output' in status && status.format === 'count' && status.message && typeof values[0] === 'number') {
    return t(status.message, [values[0]], messageOptions)
  }
  const declared = exportedDevicePorts(board, device)
  const readings = outputs.map((output, index) => {
    const unit = declared.find(port => port.name === output.output)?.unit
    return formatStatusReading(t, values[index], output, unit, Boolean(status.message))
  })
  return status.message ? t(status.message, readings, messageOptions) : readings.join(' · ')
}

export function statusText(t: Translate, device: Device, board: Board | null = null): string {
  const definition = definitionFor(board, device)
  const status = definition?.status ?? (device.available === false
    ? board?.devices.find(item => item.kind === device.kind)?.status
    : undefined)
  if (status) return configuredStatusText(t, device, board, status)
  if (isSource(device)) return sourceStatusText(t, device, board)
  if (device.value !== undefined) return typeof device.value === 'string' ? device.value : JSON.stringify(device.value)
  return device.error || t('ready')
}

export function rgbHex(reading: unknown): string {
  if (typeof reading === 'string' && /^#[\da-f]{6}$/i.test(reading)) return reading
  const value = Array.isArray(reading) ? reading : []
  const channels = [0, 1, 2].map(index => {
    const channel = Number(value[index])
    const byte = Number.isFinite(channel) ? Math.round(Math.max(0, Math.min(1, channel)) * 255) : 0
    return byte.toString(16).padStart(2, '0')
  })
  return `#${channels.join('')}`.toUpperCase()
}

export function controlActive(device: Device, control: DeviceControl): boolean {
  const value = control.output ? device.ports?.[control.output] : undefined
  return Array.isArray(value) ? value.some(Boolean) : Boolean(value)
}
