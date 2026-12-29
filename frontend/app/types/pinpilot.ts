import type { Machine } from '~/utils/stateMachine';
import type { Workflow, WorkflowDraft } from '~/utils/workflow';

export interface Device {
  id: string;
  name: string;
  kind: string;
  direction?: string;
  pin: number | null;
  pins?: number[];
  shared_i2c_pins?: number[];
  value: any;
  ports?: Record<string, any>;
  mock: boolean;
  available?: boolean;
  workflow_only?: boolean;
  error?: string;
  options?: Record<string, any>;
  field_errors?: Record<string, string>;
  connection?: { interface_id: string; terminals: Record<string, string> };
  upstream_pins?: number[];
  configured_secret_options?: string[];
  state_at?: number | null;
  last_read_at?: number | null;
  status_code?: number | null;
  ok?: boolean;
  sensor_error?: string | null;
  waiting_for_data?: boolean;
  /** Ports this configured device publishes, including mapped fields. */
  definition?: DeviceDefinition;
  configured_outputs?: Array<{
    name: string;
    label?: string;
    type?: string;
    unit?: string;
    min?: number;
    max?: number;
  }>;
}
export interface WorkflowWebhookReceipt {
  workflow_id: string;
  received_at: number;
  payload: Record<string, unknown>;
}
export interface ActivityEntry {
  id: string;
  seq: number;
  at: number;
  kind: string;
  level: string;
  message: string;
  device_id: string | null;
  device_name: string | null;
  detail: Record<string, any>;
}
export interface PortDefinition {
  name: string;
  label: string;
  type: string;
  unit?: string;
  min?: number;
  max?: number;
  hidden?: boolean;
  workflow_only?: boolean;
  nullable?: boolean;
}
export interface StatusOutput {
  output: string;
  labels?: Partial<Record<'true' | 'false', PluginText>>;
  format?: 'percent' | 'rgb' | 'text' | 'count';
}
export type DeviceStatus = (
  StatusOutput | { outputs: Array<string | StatusOutput> }
) & {
  message?: PluginText;
  waiting?: PluginText;
  error?: PluginText;
};
export interface DeviceControl {
  type?: 'action' | 'toggle' | 'hold' | 'range' | 'color';
  action: string;
  parameter?: string;
  output?: string;
  off_action?: string;
  label?: PluginText;
  off_label?: PluginText;
  mock_only?: boolean;
}
export interface HardwareInterface {
  pin_state?: boolean;
  layout?: 'block' | 'dual_inline';
  pins: Array<{
    id: string;
    label: string;
    position: number;
    role: string;
    functions?: string[];
  }>;
  upstream?: string[];
  endpoints: Array<{ id: string; pin: string; capabilities: string[] }>;
}
export type PinStateSource = 'commanded' | 'measured' | 'cached';
export interface HardwarePinState {
  mode?: 'addressable_led_output';
  frequency_hz?: number;
  level?: boolean | null;
  duty_cycle?: number;
  voltage?: number;
  source?: PinStateSource;
  normalized_value?: number;
  active?: boolean;
  high_impedance?: boolean;
}
export interface PinStateSnapshot {
  pins: Record<string, HardwarePinState>;
  status: 'ready' | 'busy' | 'unavailable' | 'unsupported';
  source?: PinStateSource;
  simulated: boolean;
}
export interface HardwarePinConnection {
  label: string;
  capability?: string;
}
export type PluginText = string | Record<string, string>;
export interface PluginSetupAction {
  name: string;
  label: PluginText;
  confirm: PluginText;
}
export type PluginTranslations = Record<string, Record<string, string>>;
export interface DeviceDefinition {
  translations?: PluginTranslations;
  setup_help?: {
    title: PluginText;
    description: PluginText;
    links: Array<{ label: PluginText; url: string; download?: string }>;
    actions?: PluginSetupAction[];
  };
  hardware_interface?: HardwareInterface;
  pico_extensions?: Array<{
    id: string;
    version: string;
    revision: string;
    boards: string[];
    capabilities: Record<string, string[]>;
  }>;
  terminals?: Array<{
    id: string;
    label: string;
    capability: string;
    pin?: string;
    optional_capabilities?: string[];
  }>;
  kind: string;
  name: string;
  direction: string;
  interface: string;
  pins: number;
  virtual?: boolean;
  description: string;
  icon?: string;
  protocol?: number;
  bundled?: boolean;
  setup_editor?: string;
  panels?: { setup?: string; live?: string; source?: string };
  preview?: boolean;
  events?: Array<{
    name: string;
    label: string;
    payload?: PortDefinition[];
    sample_from_outputs?: boolean;
  }>;
  actions?: Array<{
    name: string;
    label: string;
    parameters?: any[];
    result?: PortDefinition[];
    publish_result?: boolean;
    dynamic_result?: boolean;
    hidden?: boolean;
    sample_interval_ms?: number;
    always_sample?: boolean;
  }>;
  outputs?: PortDefinition[];
  status?: DeviceStatus;
  controls?: DeviceControl[];
  pin_ui?: {
    labels?: PluginText[];
    hint?: PluginText;
    warnings?: Record<string, PluginText>;
  };
  options_schema?: any[];
  pin_roles?: string[];
  pin_constraints?: Record<string, any>;
}
export interface PluginSummary {
  plugin_id: string;
  name: string;
  version: string;
  requires_pinpilot?: string;
  author?: string;
  author_url?: string;
  repository_url?: string;
  builtin: boolean;
  editable?: boolean;
  file: string;
  group: 'data_sources' | 'hardware' | 'hardware_interfaces';
  devices: DeviceDefinition[];
}
export interface PluginCatalog {
  plugins: PluginSummary[];
  errors: { file: string; error: string; plugin_id?: string }[];
  retired_timers: {
    id: string;
    name: string;
    interval_seconds: number;
    action: string;
  }[];
}
export interface Board {
  model: string;
  name: string;
  detected: boolean;
  detected_model?: string;
  header_size: number;
  gpio_mode: string;
  i2c_routes?: Array<{ bus: number; pins: [number, number] }>;
  pins: Array<{
    physical: number;
    label: string;
    bcm: number | null;
    kind: string;
    signal?: string | null;
    functions: string[];
    reserved: boolean;
  }>;
  models: Array<{ model: string; name: string }>;
  devices: DeviceDefinition[];
}
export interface PreviewResult {
  status_code: number;
  ok: boolean;
  content_type: string;
  data: any;
  paths: string[];
  fields?: any[];
  ports?: Record<string, any>;
  field_errors?: Record<string, string>;
}

export interface FieldMapping {
  name: string;
  path: string;
  type: string;
  reduce: string;
  map: string;
  label: string;
  unit: string;
}

export type Recording = { device_id: string; port: string };

export type WorkflowStepProgress = {
  workflow_id: string | null;
  progress_id: string | null;
  run_id: string;
  step_id: string;
  running: boolean;
};

export type PinpilotState = {
  devices: Device[];
  workflows: Workflow[];
  stateMachines?: Machine[];
  board: Board | null;
  plugins: PluginSummary[];
  pluginErrors: PluginCatalog['errors'];
  retiredTimers: PluginCatalog['retired_timers'];
  activity: ActivityEntry[];
  webhookReceipts: WorkflowWebhookReceipt[];
  actionError: string;
  connected: boolean;
  gpioMode: string;
  error: string;
  workflowStepProgress: Record<string, WorkflowStepProgress>;
  authenticated: boolean;
  setupRequired: boolean;
  recordings: Recording[] | null;
  recordingsError: boolean;
  user: { id: string; username: string } | null;
  [key: string]: any;
};
