import type { Device, DeviceDefinition } from './pinpilot';
import type {
  Binding,
  FieldChoice,
  StepRun,
  WorkflowStep,
} from '../utils/workflow';

export interface SourceBuilderProps {
  device?: Device | null;
  kind: string;
  kindName: string;
  initialName?: string;
  kindDescription: string;
  definition?: DeviceDefinition | null;
  workflowSource?: boolean;
  copyFrom?: Device;
  sharedSource?: boolean;
  embedded?: boolean;
  disabled?: boolean;
  workflowOutput?: StepRun['output'];
  actionFields?: NonNullable<DeviceDefinition['actions']>[number]['parameters'];
  actionInputs?: WorkflowStep['inputs'];
  inputErrors?: Record<string, string>;
  bindingChoices?: FieldChoice[];
  picked?: Binding | null;
  bindingLabel?: (binding: Binding) => string | undefined;
  resolveSample?: (binding: Binding) => unknown;
  canRun?: boolean;
}

export interface SourceBuilderEvents {
  close: () => void;
  saved: (deviceId: string) => void;
  settingsPending: (pending: boolean) => void;
  input: (name: string, value: unknown) => void;
  run: () => void;
}
