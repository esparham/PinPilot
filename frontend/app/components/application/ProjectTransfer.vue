<script setup lang="ts">
import { usePinpilot } from '~/composables/usePinpilot';

type ProjectDevice = {
  id: string;
  name: string;
  kind: string;
  pins: number[];
  options: Record<string, unknown>;
  omitted_options: string[];
};
type Project = {
  version: number;
  devices: ProjectDevice[];
  workflows: unknown[];
  state_machines?: unknown[];
};
type Preview = {
  errors: string[];
  missing_plugins: string[];
  version_changes: { plugin: string; source: string; destination: string }[];
};
const store = usePinpilot();
const { t } = useI18n();
const project = ref<Project>();
const mapping = reactive<Record<string, string>>({});
const pins = reactive<Record<string, string>>({});
const preview = ref<Preview>();
const busy = ref(false);
const exportError = ref('');
const error = ref('');
const message = ref('');
const { ask } = useAppConfirm();

function transferError(cause: unknown, fallback: string) {
  const detail = (cause as { data?: { detail?: unknown } })?.data?.detail;
  return typeof detail === 'string' && detail.trim() ? detail : fallback;
}
function matching(item: ProjectDevice) {
  return store.devices.filter(
    (device) => device.kind === item.kind && device.available !== false,
  );
}

async function download() {
  busy.value = true;
  exportError.value = '';
  try {
    const data = await $fetch('/api/project/export');
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }),
    );
    const link = document.createElement('a');
    link.href = url;
    link.download = 'pinpilot-project.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (cause) {
    exportError.value = transferError(cause, t('settingsProjectExportFailed'));
  } finally {
    busy.value = false;
  }
}

async function readFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0];
  project.value = undefined;
  preview.value = undefined;
  error.value = message.value = '';
  if (!file) return;
  try {
    if (file.size > 64_000_000) throw new Error();
    const data: Project = JSON.parse(await file.text());
    if (
      data?.version !== 1 ||
      !Array.isArray(data.devices) ||
      !Array.isArray(data.workflows)
    )
      throw new Error();
    for (const key of Object.keys(mapping)) delete mapping[key];
    for (const key of Object.keys(pins)) delete pins[key];
    for (const item of data.devices) {
      if (
        typeof item.id !== 'string' ||
        typeof item.kind !== 'string' ||
        !Array.isArray(item.pins)
      )
        throw new Error();
      pins[item.id] = item.pins.join(', ');
      item.options ||= {};
      item.omitted_options ||= [];
    }
    project.value = data;
    await submit(false);
  } catch {
    error.value = t('projectInvalidFile');
  }
}

async function submit(apply: boolean) {
  if (!project.value) return;
  if (
    apply &&
    !(await ask({
      title: t('importProject'),
      description: t('projectImportDescription'),
      action: t('importProject'),
    }))
  )
    return;
  busy.value = true;
  error.value = '';
  preview.value = undefined;
  try {
    const body = {
      project: {
        ...project.value,
        devices: project.value.devices.map((item) => {
          const raw = pins[item.id]?.trim();
          if (raw && !/^\d+(?:\s*,\s*\d+)*$/.test(raw))
            throw new Error(t('projectPinsInvalid'));
          return { ...item, pins: raw ? raw.split(',').map(Number) : [] };
        }),
      },
      mapping: Object.fromEntries(
        Object.entries(mapping).filter(([, value]) => value),
      ),
    };
    if (apply) {
      const result = await $fetch<{
        devices: number;
        workflows: number;
        state_machines?: number;
      }>('/api/project/import', { method: 'POST', body });
      message.value =
        t('projectImported', [result.workflows, result.devices]) +
        (result.state_machines
          ? ' ' + t('smImported', { count: result.state_machines })
          : '');
      project.value = undefined;
      await store.load();
    } else {
      preview.value = await $fetch<Preview>('/api/project/preview', {
        method: 'POST',
        body,
      });
    }
  } catch (cause) {
    if (cause instanceof Error && cause.message === t('projectPinsInvalid'))
      error.value = cause.message;
    else error.value = transferError(cause, t('projectFailed'));
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="space-y-6">
    <AppCard variant="plain" as="section" class="panel space-y-3">
      <AppText variant="plain" as="h2" class="section-title">
        {{ $t('exportProject') }}
      </AppText>
      <AppText variant="plain" class="text-sm text-slate-400">
        {{ $t('projectExportDescription') }}
      </AppText>
      <AppButton
        variant="plain"
        type="button"
        class="secondary"
        :disabled="busy"
        @click="download"
      >
        {{ $t('exportProject') }}
      </AppButton>
      <AppText
        v-if="exportError"
        variant="plain"
        role="alert"
        class="text-sm text-rose-300"
      >
        {{ exportError }}
      </AppText>
    </AppCard>
    <AppCard variant="plain" as="section" class="panel space-y-4">
      <AppText variant="plain" as="h2" class="section-title">
        {{ $t('importProject') }}
      </AppText>
      <AppText variant="plain" as="label" class="field-label">
        {{ $t('projectFile') }}
        <AppFileInput
          type="file"
          accept=".json,application/json"
          class="field-control"
          :disabled="busy"
          @change="readFile"
        />
      </AppText>
      <AppText
        variant="plain"
        v-if="error"
        role="alert"
        class="text-sm text-rose-300"
      >
        {{ error }}
      </AppText>
      <AppText
        variant="plain"
        v-if="message"
        role="status"
        class="text-sm text-emerald-300"
      >
        {{ message }}
      </AppText>
      <template v-if="project">
        <AppText variant="plain" class="text-sm text-slate-400">
          {{ $t('projectImportDescription') }}
        </AppText>
        <ProjectDeviceMapping
          v-for="item in project.devices"
          :key="item.id"
          :name="item.name"
          :kind="item.kind"
          :options="item.options"
          :omitted-options="item.omitted_options"
          :busy="busy"
          :secret-options="
            store.board?.devices
              .find((device) => device.kind === item.kind)
              ?.options_schema?.filter((field) => field.type === 'secret')
              .map((field) => field.name) || []
          "
          :mapping="mapping[item.id] || ''"
          :pin-text="pins[item.id]"
          :show-pins="
            !!(
              item.pins.length ||
              store.board?.devices.some(
                (device) => device.kind === item.kind && device.pins,
              )
            )
          "
          :matching="[
            { value: '', label: $t('projectCreateDevice') },
            ...matching(item).map((device) => ({
              value: device.id,
              label: device.name,
            })),
          ]"
          @map="
            mapping[item.id] = $event;
            preview = undefined;
          "
          @pins="
            pins[item.id] = $event;
            preview = undefined;
          "
          @option="
            (field, value) => {
              item.options[field] = value;
              preview = undefined;
            }
          "
          @invalidate="preview = undefined"
        />
        <div
          v-if="preview"
          role="status"
          class="space-y-1 text-sm"
          :class="
            preview.errors.length || preview.missing_plugins.length
              ? 'text-amber-200'
              : 'text-emerald-300'
          "
        >
          <AppText variant="plain" v-if="preview.missing_plugins.length">
            {{
              $t('projectMissingPlugins', [preview.missing_plugins.join(', ')])
            }}
          </AppText>
          <AppText
            variant="plain"
            v-for="(issue, index) in preview.errors"
            :key="index"
          >
            {{ issue }}
          </AppText>
          <AppText
            variant="plain"
            v-for="revision in preview.version_changes"
            :key="revision.plugin"
            class="text-amber-200"
          >
            {{
              $t('projectPluginVersion', [
                revision.plugin,
                revision.source,
                revision.destination,
              ])
            }}
          </AppText>
          <AppText
            variant="plain"
            v-if="!preview.errors.length && !preview.missing_plugins.length"
          >
            {{ $t('projectPreviewReady') }}
          </AppText>
        </div>
        <div class="flex flex-wrap gap-2">
          <AppButton
            variant="plain"
            type="submit"
            class="secondary"
            :disabled="busy"
            @click="submit(false)"
          >
            {{ $t('previewImport') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="submit"
            class="primary"
            :disabled="
              busy ||
              !preview ||
              !!preview.errors.length ||
              !!preview.missing_plugins.length
            "
            @click="submit(true)"
          >
            {{ $t('importProject') }}
          </AppButton>
        </div>
      </template>
    </AppCard>
  </div>
</template>
