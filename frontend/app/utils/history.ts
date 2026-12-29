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
  sample_ids: number[];
  has_older: boolean;
  chart: Sample[];
  chart_start: number;
  chart_bucket_seconds: number;
  cleared_at: number;
  start: number;
  end: number;
};
