export const formTrigger = '__form_submission';
export const formKinds = [
  'text', 'textarea', 'number', 'email', 'date', 'time', 'checkbox',
  'select', 'radio', 'multiple', 'heading', 'paragraph', 'divider',
] as const;

export interface FormField {
  key: string;
  kind: (typeof formKinds)[number];
  label: string;
  help: string;
  required: boolean;
  options: string[];
}

export interface FormDesign {
  title: string;
  description: string;
  access: 'link' | 'admin';
  fields: FormField[];
}

export interface PublishedForm {
  id: string;
  revision: number;
  draft: FormDesign;
  published: FormDesign | null;
  key: string | null;
  origin?: string;
}

export function isFormLayout(field: FormField) {
  return ['heading', 'paragraph', 'divider'].includes(field.kind);
}

export function hasFormChoices(field: Pick<FormField, 'kind'>) {
  return ['select', 'radio', 'multiple'].includes(field.kind);
}

export function formSample(design?: FormDesign | null) {
  return Object.fromEntries(design?.fields.filter((field) => !isFormLayout(field)).map((field) => [
    field.key,
    ({
      checkbox: true, number: 1, email: 'respondent@example.com',
      date: '2027-01-01', time: '12:00', select: field.options[0],
      radio: field.options[0], multiple: field.options.slice(0, 1),
    } as Partial<Record<FormField['kind'], unknown>>)[field.kind] ?? field.label,
  ]) ?? []);
}

export function respondentPath(params: Record<string, string>, origin = '') {
  return `${origin}/respond/#${new URLSearchParams(params)}`;
}
