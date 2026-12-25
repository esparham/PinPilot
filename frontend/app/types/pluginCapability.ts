export interface CapabilityValue {
  type?: string;
  label?: string;
  unit?: string;
  required?: boolean;
  help?: string;
  default?: unknown;
  min?: number;
  max?: number;
  step?: number;
  options?: { value: unknown; label: string }[];
  show_if?: { field: string; equals: unknown };
  fields?: CapabilityField[];
  items?: CapabilityValue;
  workflow_only?: boolean;
}

export interface CapabilityField extends CapabilityValue {
  name: string;
  hidden?: boolean;
}

export interface PluginFieldDefinition {
  name: string;
  type: string;
  label?: string;
  required?: boolean;
  default?: any;
  help?: string;
  fields?: PluginFieldDefinition[];
  items?: PluginFieldDefinition;
  options?: { label: string; value: any; disabled?: boolean }[];
  saved_credential?: boolean;
  helper_files_field?: string;
  max_length?: number;
  editor?: string;
  multiline?: boolean;
  min?: number;
  max?: number;
  step?: number;
}
