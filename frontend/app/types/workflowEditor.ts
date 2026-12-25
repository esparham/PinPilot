export type WorkflowStage =
  'trigger' | 'sample' | 'pick' | 'configure' | 'test' | 'review' | 'runs';
export interface WorkflowReplay {
  id: string;
  inputs: string;
  fixtures: string;
  sample: string;
}
export interface WorkflowRevision {
  revision: number;
  published_at: number;
}
export interface Focusable {
  focus(options?: FocusOptions): void;
}
