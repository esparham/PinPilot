export type StepKind =
  | 'trigger'
  | 'action'
  | 'fields'
  | 'if'
  | 'show'
  | 'switch'
  | 'transform'
  | 'foreach'
  | 'wait'
  | 'wait_event'
  | 'wait_form'
  | 'merge'
  | 'gap'
  | 'call'
  | 'return';

const stepIcons: Record<StepKind, string> = {
  trigger: '↯',
  action: '↗',
  fields: '≡',
  if: '⑂',
  show: '▤',
  switch: '⑃',
  transform: '{ }',
  foreach: '↻',
  wait: '◷',
  wait_event: '◷',
  wait_form: '◷',
  merge: '⋈',
  gap: '+',
  call: '↳',
  return: '↩',
};
const capabilityIcons = new Map([
  ['__subworkflow', '↳'],
  ['manual', '▶'],
  ['__schedule', '◷'],
  ['__threshold', '≥'],
  ['__mqtt_message', '⇄'],
  ['__mqtt_publish', '⇄'],
  ['__state_machine_event', '⇢'],
  ['__webhook_received', '↙'],
  ['__form_submission', '▤'],
  ['__webhook_send', '↗'],
  ['__record_reading', '▥'],
]);

export function workflowIcon(
  kind: StepKind,
  capability?: string | null,
  pluginIcon?: string,
) {
  return pluginIcon || capabilityIcons.get(capability ?? '') || stepIcons[kind];
}

export type Route =
  'next' | 'true' | 'false' | 'each' | 'default' | 'received' | 'timeout' | `case_${number}`;

export type ConditionMode =
  'comparison' | 'javascript' | 'all' | 'any' | 'cases' | 'match';
export interface SwitchCase {
  id: `case_${number}`;
  name: string;
  comparison?: string;
}
export interface ComparisonRule {
  id: `rule_${number}`;
  comparison: string;
}
export type OutputPath = (string | number)[];
export interface Binding {
  $ref: { step: string; path: OutputPath };
}
export interface StepPosition {
  x: number;
  y: number;
}
export interface WorkflowStep {
  id: string;
  name: string;
  kind: StepKind;
  after: string | null;
  route: Route;
  merge_from?: string[];
  device_id: string | null;
  capability: string | null;
  inputs: Record<string, any>;
  comparison: string;
  condition_mode?: ConditionMode;
  condition_js?: string;
  cases?: SwitchCase[];
  rules?: ComparisonRule[];
  position?: StepPosition | null;
}
export interface WorkflowDraft {
  name: string;
  steps: WorkflowStep[];
  pins: Record<string, Record<string, any>>;
}
export interface Workflow {
  id: string;
  draft: WorkflowDraft;
  revision: number;
  published_revision: number | null;
  published_device_ids?: string[];
  subworkflow?: {
    name: string;
    inputs: Record<string, any>;
    outputs: string[];
  } | null;
  enabled: boolean;
  manual_trigger: boolean;
  webhook_trigger: boolean;
  form_trigger?: string | null;
  next_run?: number | null;
  schedule_timezone?: string | null;
  schedule_interval_seconds?: number | null;
}

export function isManualTrigger(step?: WorkflowStep) {
  return (
    step?.kind === 'trigger' && !step.device_id && step.capability === 'manual'
  );
}
export function usesSharedValue(step?: WorkflowStep) {
  return (
    step?.kind === 'switch' ||
    (step?.kind === 'if' && step.condition_mode === 'match')
  );
}
export interface StepRun {
  kind?: 'foreach' | 'show';
  status: 'succeeded' | 'failed' | 'pinned' | 'skipped' | 'waiting' | 'cancelled' | 'interrupted';
  inputs?: Record<string, any>;
  output?: Record<string, any>;
  error?: string;
  duration_ms?: number;
  name?: string;
  input_errors?: Record<string, string>;
  subworkflow_run?: {
    id: string;
    workflow_id: string;
    revision: number;
    status: string;
    steps?: Record<string, StepRun>;
  };
  script_output?: string;
}
export interface WorkflowRun {
  id: string;
  status: string;
  revision: number | null;
  started_at: number;
  duration_ms?: number;
  steps: Record<string, StepRun>;
  trigger_id?: string;
  waiting?: {
    step_id: string;
    device_id?: string;
    event?: string;
    deadline: number | null;
  };
  form_invite?: string;
  form_origin?: string;
}
export type ActiveWorkflowRun = Pick<WorkflowRun, 'id' | 'status' | 'waiting' | 'form_invite' | 'form_origin'>;
export interface FieldChoice {
  value: string;
  label: string;
  binding: Binding;
}

export function useWorkflowLabels() {
  const { t, te } = useI18n();

  function stepLabel(kind: StepKind) {
    const keys: Record<StepKind, string> = {
      trigger: 'deviceEvent',
      action: 'deviceAction',
      fields: 'editFields',
      if: 'if',
      show: 'showResult',
      switch: 'switch',
      transform: 'transform',
      foreach: 'forEach',
      wait: 'workflowWait',
      wait_event: 'workflowWaitEvent',
      wait_form: 'workflowWaitEvent',
      merge: 'mergeBranches',
      gap: 'emptyWorkflowStep',
      call: 'callSubworkflow',
      return: 'returnOutputs',
    };
    return t(keys[kind]);
  }

  function branchOptions(
    step?: WorkflowStep,
  ): { value: Route; label: string }[] {
    if (
      step &&
      (usesSharedValue(step) ||
        (step.kind === 'if' && step.condition_mode === 'cases'))
    )
      return [
        ...(step.cases || []).map((item, index) => ({
          value: item.id,
          label: item.name.trim() || t('caseValue', [index + 1]),
        })),
        { value: 'default', label: t('default') },
      ];
    if (step?.kind === 'if')
      return [
        { value: 'true', label: t('whenTrue') },
        { value: 'false', label: t('whenFalse') },
      ];
    if (step?.kind === 'foreach')
      return [
        { value: 'each', label: t('forEveryItem') },
        { value: 'next', label: t('afterTheLoop') },
      ];
    if (step?.kind === 'wait_event' || step?.kind === 'wait_form')
      return [
        { value: 'received', label: t('workflowEventReceived') },
        { value: 'timeout', label: t('workflowEventTimedOut') },
      ];
    return [];
  }

  function branchLabel(parent: WorkflowStep | undefined, route: Route) {
    return branchOptions(parent).find((option) => option.value === route)
      ?.label;
  }

  function runStatusLabel(status: string) {
    const key = `runStatus.${status}`;
    return te(key) ? t(key) : status;
  }

  return { stepLabel, branchOptions, branchLabel, runStatusLabel };
}

export function bindingFor(step: string, path: OutputPath): Binding {
  return { $ref: { step, path } };
}

export function loopOutputPathAvailable(
  path: OutputPath,
  inside: boolean,
): boolean {
  return (
    !path.length ||
    (path[0] === 'result' &&
      (path.length === 1 ||
        (inside ? ['item', 'index'] : ['count', 'iterations']).includes(
          String(path[1]),
        )))
  );
}

export const workflowOutputDragType = 'application/x-pinpilot-output';

export function readDraggedOutput(event: DragEvent): Binding | undefined {
  const raw = event.dataTransfer?.getData(workflowOutputDragType);
  if (!raw) return;
  const value = JSON.parse(raw);
  if (bindingValue(value)) return value;
}

export function bindingKey(binding: Binding) {
  return JSON.stringify([binding.$ref.step, ...binding.$ref.path]);
}

export function pathLabel(path: OutputPath) {
  return path
    .map((part, index) =>
      typeof part === 'number'
        ? `[${part}]`
        : /^[A-Za-z_]\w*$/.test(part)
          ? `${index ? '.' : ''}${part}`
          : `[${JSON.stringify(part)}]`,
    )
    .join('');
}

export function bindingValue(value: any): value is Binding {
  return (
    !!value &&
    typeof value === 'object' &&
    !Array.isArray(value) &&
    Object.keys(value).length === 1 &&
    typeof value.$ref?.step === 'string' &&
    Array.isArray(value.$ref.path)
  );
}
