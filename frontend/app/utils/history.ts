export type Sample = {
  id: number;
  at: number;
  value: unknown;
  unit: string | null;
  interval_seconds: number | null;
  published: 0 | 1;
};
export type RecordingSettings = {
  enabled: boolean;
  interval_seconds: number;
  polling_interval_ms: number | null;
  use_polling_interval: boolean;
  mode: 'sampled' | 'published';
};
export type History = RecordingSettings & {
  unit: string | null;
  samples: Sample[];
  start: number;
  end: number;
};
