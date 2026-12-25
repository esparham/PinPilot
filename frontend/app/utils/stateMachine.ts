export interface MachineAction {
  workflow_id: string;
  inputs: Record<string, unknown>;
}
export interface MachineState {
  id: string;
  name: string;
  position: { x: number; y: number } | null;
  entry: MachineAction | null;
  exit: MachineAction | null;
}
export interface MachineRule {
  left: unknown;
  comparison: 'eq' | 'ne' | 'gt' | 'ge' | 'lt' | 'le';
  right: unknown;
}
export interface MachineCondition {
  mode: 'all' | 'any' | 'javascript';
  rules: MachineRule[];
  javascript: string;
}
export interface MachineTransition {
  id: string;
  source: string;
  target: string;
  kind: 'event' | 'device' | 'timeout';
  event: string;
  device_id: string | null;
  seconds: number;
  condition: MachineCondition | null;
  action: MachineAction | null;
}
export interface MachineDraft {
  name: string;
  initial: string;
  states: MachineState[];
  transitions: MachineTransition[];
}
export interface Machine {
  id: string;
  revision: number;
  published_revision: number | null;
  status: 'draft' | 'running' | 'paused' | 'faulted';
  current_state: string | null;
  entered_at: number | null;
  generation: number;
  draft: MachineDraft;
  published: MachineDraft | null;
}
export interface MachineAttempt {
  id: string;
  revision: number;
  source_name: string | null;
  target_name: string;
  event: string;
  payload?: Record<string, unknown>;
  device_id?: string | null;
  started_at: number;
  finished_at?: number;
  status: string;
  error?: string;
  phases: Array<{
    name: string;
    workflow_id: string;
    run_id?: string;
    revision?: number;
    status: string;
  }>;
}
export interface MachineRevision {
  revision: number;
  published_at: number;
  draft: MachineDraft;
}
