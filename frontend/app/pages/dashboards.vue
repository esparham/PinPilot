<script setup lang="ts">
import { usePinpilot, definitionFor } from '~/composables/usePinpilot';
import {
  controlKey,
  dashboardActions,
  dashboardControls,
  dashboardPorts,
  outputWidgetKinds,
  type Dashboard,
  type DashboardWidget,
  type WidgetChoice,
} from '~/utils/dashboard';
import { translatePluginText } from '~/utils/pinpilot/pluginText';
import { apiErrorMessage } from '~/utils/errorHelp';
import { watchDashboardDevices } from '~/services/pinpilotLive';

const { t, locale } = useI18n();
const store = usePinpilot();
const { ask } = useAppConfirm();
const dashboards = ref<Dashboard[]>([]);
const route = useRoute();
const router = useRouter();
const selected = computed(
  () =>
    dashboards.value.find((item) => item.id === route.query.dashboard)?.id ??
    dashboards.value[0]?.id ??
    '',
);

function selectDashboard(id: string) {
  return router.replace({
    query: { ...route.query, dashboard: id || undefined },
    hash: route.hash,
  });
}
const draft = ref<Dashboard>();
const loading = ref(true);
const saving = ref(false);
const error = ref('');
const current = computed(() =>
  dashboards.value.find((item) => item.id === selected.value),
);
const displayed = computed(() => draft.value ?? current.value);
const choices = computed(() =>
  dashboards.value.map((item) => ({ value: item.id!, label: item.name })),
);
const measurementTargets = computed(() =>
  [
    ...new Set(
      (displayed.value?.widgets ?? [])
        .filter((widget) =>
          ['number', 'gauge', 'chart', 'status', 'text'].includes(widget.kind),
        )
        .map((widget) => widget.target_id),
    ),
  ].sort(),
);
watch(measurementTargets, watchDashboardDevices, { immediate: true });
onBeforeUnmount(() => watchDashboardDevices([]));

async function loadDashboards() {
  try {
    dashboards.value = await $fetch<Dashboard[]>('/api/dashboards');
  } catch (failure: any) {
    error.value = apiErrorMessage(failure, t('operationFailed'));
  } finally {
    loading.value = false;
  }
}
onMounted(loadDashboards);

function startNew() {
  draft.value = { name: t('dashboards.newName'), widgets: [] };
  error.value = '';
}
function startEdit() {
  if (!current.value) return;
  draft.value = JSON.parse(JSON.stringify(current.value));
  error.value = '';
}
function cancel() {
  draft.value = undefined;
  error.value = '';
}
async function save() {
  if (!draft.value?.name.trim() || saving.value) return;
  saving.value = true;
  error.value = '';
  try {
    const { id, ...body } = draft.value;
    const item = await $fetch<Dashboard>(
      id ? `/api/dashboards/${id}` : '/api/dashboards',
      {
        method: id ? 'PUT' : 'POST',
        body: { ...body, name: body.name.trim() },
      },
    );
    if (id)
      dashboards.value = dashboards.value.map((entry) =>
        entry.id === id ? item : entry,
      );
    else dashboards.value.push(item);
    await selectDashboard(item.id!);
    draft.value = undefined;
  } catch (failure: any) {
    error.value = apiErrorMessage(failure, t('operationFailed'));
  } finally {
    saving.value = false;
  }
}
async function removeDashboard() {
  const item = current.value;
  if (
    !item?.id ||
    !(await ask({
      title: t('dashboards.deleteTitle'),
      description: item.name,
      action: t('delete'),
    }))
  )
    return;
  saving.value = true;
  error.value = '';
  try {
    await $fetch(`/api/dashboards/${item.id}`, { method: 'DELETE' });
    dashboards.value = dashboards.value.filter((entry) => entry.id !== item.id);
    await selectDashboard('');
  } catch (failure: any) {
    error.value = apiErrorMessage(failure, t('operationFailed'));
  } finally {
    saving.value = false;
  }
}

const dialogOpen = ref(false);
const widgetDraft = ref<DashboardWidget>();
const target = ref('');
const binding = ref('');
const targetOptions = computed(() => [
  ...store.devices.map((device) => ({
    value: `device:${device.id}`,
    label: device.name,
  })),
  ...store.workflows.map((workflow) => ({
    value: `workflow:${workflow.id}`,
    label: `${t('automations')} · ${workflow.draft.name}`,
  })),
]);
const widgetChoices = computed<WidgetChoice[]>(() => {
  const [type, ...parts] = target.value.split(':');
  const id = parts.join(':');
  if (type === 'workflow') {
    const workflow = store.workflows.find((item) => item.id === id);
    return workflow
      ? [{ kind: 'workflow', binding: '', label: workflow.draft.name }]
      : [];
  }
  const device = store.devices.find((item) => item.id === id);
  if (!device) return [];
  const definition = definitionFor(store.board, device);
  return [
    ...dashboardPorts(store.board, device).flatMap((port) =>
      outputWidgetKinds(port.type).map((kind) => ({
        kind,
        binding: port.name,
        label: port.label || port.name,
      })),
    ),
    ...dashboardControls(store.board, device).map((control) => ({
      kind: 'control' as const,
      binding: controlKey(control),
      label: control.label
        ? translatePluginText(t, control.label, locale.value, [device.name])
        : (definition?.actions?.find((action) => action.name === control.action)
            ?.label ?? control.action),
      typeLabel: `dashboards.controlTypes.${control.type ?? 'action'}`,
    })),
    ...dashboardActions(store.board, device).map((action) => ({
      kind: 'action' as const,
      binding: action.name,
      label: action.label,
    })),
  ];
});
const choiceKey = (choice: WidgetChoice) =>
  JSON.stringify([choice.kind, choice.binding]);
const widgetOptions = computed(() =>
  widgetChoices.value.map((choice) => ({
    value: choiceKey(choice),
    label: `${choice.label} · ${t(choice.typeLabel ?? `dashboards.kinds.${choice.kind}`)}`,
  })),
);
const chosen = computed(() =>
  widgetChoices.value.find((choice) => choiceKey(choice) === binding.value),
);
const canApply = computed(
  () =>
    !!widgetDraft.value?.title.trim() &&
    !!chosen.value &&
    (chosen.value.kind !== 'gauge' ||
      (Number.isFinite(widgetDraft.value.minimum) &&
        Number.isFinite(widgetDraft.value.maximum) &&
        widgetDraft.value.minimum < widgetDraft.value.maximum)),
);

function openWidget(widget?: DashboardWidget) {
  widgetDraft.value = widget
    ? { ...widget }
    : {
        id: crypto.randomUUID?.() ?? `${Date.now()}-${Math.random()}`,
        title: '',
        kind: 'number',
        target_id: '',
        binding: '',
        width: 1,
        height: 1,
        minimum: 0,
        maximum: 100,
        hours: 24,
      };
  target.value = widget
    ? `${widget.kind === 'workflow' ? 'workflow' : 'device'}:${widget.target_id}`
    : '';
  binding.value = widget
    ? choiceKey({
        kind: widget.kind,
        binding: widget.binding,
        label: widget.title,
      })
    : '';
  dialogOpen.value = true;
}
function chooseTarget(value: string) {
  target.value = value;
  binding.value = '';
}
function chooseBinding(value: string) {
  binding.value = value;
  if (widgetDraft.value && chosen.value) {
    widgetDraft.value.title = chosen.value.label;
    if (chosen.value.kind === 'chart') {
      widgetDraft.value.width = 2;
      widgetDraft.value.height = 2;
    }
    if (chosen.value.kind === 'gauge') {
      const device = store.devices.find(
        (item) => `device:${item.id}` === target.value,
      );
      const definition = definitionFor(store.board, device);
      const control = definition?.controls?.find(
        (item) =>
          item.type === 'range' && item.output === chosen.value?.binding,
      );
      const parameter = definition?.actions
        ?.find((item) => item.name === control?.action)
        ?.parameters?.find((item) => item.name === control?.parameter);
      const bounded =
        Number.isFinite(parameter?.min) &&
        Number.isFinite(parameter?.max) &&
        parameter.min < parameter.max;
      widgetDraft.value.minimum = bounded ? parameter.min : 0;
      widgetDraft.value.maximum = bounded ? parameter.max : 100;
    }
  }
}
function applyWidget() {
  if (!draft.value || !widgetDraft.value || !chosen.value || !canApply.value)
    return;
  const widget = {
    ...widgetDraft.value,
    title: widgetDraft.value.title.trim(),
    kind: chosen.value.kind,
    target_id: target.value.slice(target.value.indexOf(':') + 1),
    binding: chosen.value.binding,
  };
  const index = draft.value.widgets.findIndex((item) => item.id === widget.id);
  if (index >= 0) draft.value.widgets.splice(index, 1, widget);
  else draft.value.widgets.push(widget);
  dialogOpen.value = false;
}
function removeWidget(id: string) {
  if (draft.value)
    draft.value.widgets = draft.value.widgets.filter((item) => item.id !== id);
}
function moveWidget(from: number, to: number) {
  const widgets = draft.value?.widgets;
  if (
    !widgets ||
    saving.value ||
    from < 0 ||
    to < 0 ||
    to >= widgets.length ||
    from === to
  )
    return;
  const [widget] = widgets.splice(from, 1);
  if (widget) widgets.splice(to, 0, widget);
}
const dragging = ref('');
function startDrag(event: DragEvent, id: string) {
  dragging.value = id;
  event.dataTransfer?.setData('text/plain', id);
  if (event.dataTransfer) event.dataTransfer.effectAllowed = 'move';
}
function dropWidget(index: number) {
  const from =
    draft.value?.widgets.findIndex((widget) => widget.id === dragging.value) ??
    -1;
  moveWidget(from, index);
  dragging.value = '';
}
const widths = computed(() =>
  [1, 2, 3, 4].map((value) => ({
    value: String(value),
    label: t('dashboards.columns', { count: value }),
  })),
);
const heights = computed(() =>
  [1, 2, 3].map((value) => ({
    value: String(value),
    label: t(`dashboards.heights.${value}`),
  })),
);
const ranges = computed(() => [
  { value: String(5 / 60), label: t('historyLastFiveMinutes') },
  { value: '24', label: t('last24Hours') },
  { value: '168', label: t('last7Days') },
]);
</script>

<template>
  <div class="space-y-5">
    <div class="flex flex-wrap items-end justify-between gap-3">
      <div class="w-full min-w-0 sm:flex-1 sm:max-w-md">
        <AppInput
          v-if="draft"
          v-model="draft.name"
          :label="$t('dashboards.name')"
          maxlength="120"
          :disabled="saving"
        />
        <template v-else-if="choices.length">
          <label class="field-label">{{ $t('dashboards.title') }}</label>
          <AppSelect
            :model-value="selected"
            :label="$t('dashboards.title')"
            :options="choices"
            :disabled="saving"
            @update:model-value="selectDashboard"
          />
        </template>
        <h2 v-else class="text-xl font-semibold">
          {{ $t('dashboards.title') }}
        </h2>
      </div>
      <div class="flex flex-wrap gap-2">
        <template v-if="draft">
          <AppButton
            :disabled="saving || draft.widgets.length >= 100"
            @click="openWidget()"
          >
            + {{ $t('dashboards.addWidget') }}
          </AppButton>
          <AppButton :disabled="saving" @click="cancel">
            {{ $t('cancel') }}
          </AppButton>
          <AppButton
            variant="accent"
            :disabled="saving || !draft.name.trim()"
            @click="save"
          >
            {{ $t('save') }}
          </AppButton>
        </template>
        <template v-else>
          <AppButton v-if="current" :disabled="saving" @click="startEdit">
            {{ $t('edit') }}
          </AppButton>
          <AppButton
            v-if="current"
            variant="ghost"
            :disabled="saving"
            @click="removeDashboard"
          >
            {{ $t('delete') }}
          </AppButton>
          <AppButton
            variant="accent"
            :disabled="loading || saving"
            @click="startNew"
          >
            + {{ $t('dashboards.new') }}
          </AppButton>
        </template>
      </div>
    </div>
    <ErrorNotice v-if="error" :message="error" />
    <AppLoader v-if="loading" />
    <AppEmptyState
      v-else-if="!displayed?.widgets.length"
      :title="
        $t(displayed ? 'dashboards.noWidgets' : 'dashboards.noDashboards')
      "
      :description="$t(displayed ? 'dashboards.addHint' : 'dashboards.newHint')"
    >
      <template #actions>
        <AppButton v-if="draft" variant="accent" @click="openWidget()">
          {{ $t('dashboards.addWidget') }}
        </AppButton>
        <AppButton v-else-if="current" @click="startEdit">
          {{ $t('edit') }}
        </AppButton>
        <AppButton v-else variant="accent" @click="startNew">
          {{ $t('dashboards.new') }}
        </AppButton>
      </template>
    </AppEmptyState>
    <div v-else class="dashboard-grid">
      <AppCard
        v-for="(widget, index) in displayed.widgets"
        :key="widget.id"
        as="article"
        class="dashboard-cell min-w-0"
        :style="{
          '--widget-width': widget.width,
          minHeight: `${widget.height * 7 + 3}rem`,
        }"
        :class="{ 'opacity-60': dragging === widget.id }"
        @dragover.prevent
        @drop.prevent="dropWidget(index)"
      >
        <template #header>
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h3 class="min-w-0 font-semibold wrap-anywhere">
              {{ widget.title }}
            </h3>
            <div v-if="draft" class="flex flex-wrap items-center gap-1">
              <AppButton
                variant="ghost"
                draggable="true"
                class="cursor-grab"
                :aria-label="$t('dashboards.drag')"
                :title="$t('dashboards.drag')"
                @dragstart="startDrag($event, widget.id)"
                @dragend="dragging = ''"
                @keydown.left.prevent="moveWidget(index, index - 1)"
                @keydown.right.prevent="moveWidget(index, index + 1)"
              >
                ⠿
              </AppButton>
              <AppButton
                variant="ghost"
                :disabled="saving"
                @click="openWidget(widget)"
              >
                {{ $t('edit') }}
              </AppButton>
              <AppButton
                variant="ghost"
                :disabled="saving"
                @click="removeWidget(widget.id)"
              >
                {{ $t('delete') }}
              </AppButton>
            </div>
          </div>
        </template>
        <DashboardWidgetContent :widget="widget" />
      </AppCard>
    </div>

    <AppDialog
      v-model:open="dialogOpen"
      :label="$t('dashboards.configureWidget')"
      class="w-full max-w-lg"
    >
      <AppForm
        v-if="widgetDraft"
        class="space-y-4"
        @submit.prevent="applyWidget"
      >
        <h2 class="text-lg font-semibold">
          {{ $t('dashboards.configureWidget') }}
        </h2>
        <div class="space-y-1">
          <label class="field-label">{{ $t('dashboards.target') }}</label>
          <AppSelect
            :model-value="target"
            :label="$t('dashboards.target')"
            :options="targetOptions"
            @update:model-value="chooseTarget"
          />
        </div>
        <div class="space-y-1">
          <label class="field-label">{{ $t('dashboards.binding') }}</label>
          <AppSelect
            :model-value="binding"
            :label="$t('dashboards.binding')"
            :options="widgetOptions"
            :disabled="!widgetOptions.length"
            @update:model-value="chooseBinding"
          />
        </div>
        <AppInput
          v-model="widgetDraft.title"
          :label="$t('dashboards.widgetTitle')"
          maxlength="120"
          required
        />
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-label">{{ $t('dashboards.width') }}</label>
            <AppSelect
              :model-value="String(widgetDraft.width)"
              :label="$t('dashboards.width')"
              :options="widths"
              @update:model-value="widgetDraft.width = Number($event)"
            />
          </div>
          <div>
            <label class="field-label">{{ $t('dashboards.height') }}</label>
            <AppSelect
              :model-value="String(widgetDraft.height)"
              :label="$t('dashboards.height')"
              :options="heights"
              @update:model-value="widgetDraft.height = Number($event)"
            />
          </div>
        </div>
        <div v-if="chosen?.kind === 'gauge'" class="grid grid-cols-2 gap-3">
          <div>
            <AppInput
              v-model.number="widgetDraft.minimum"
              :label="$t('dashboards.minimum')"
              type="number"
              step="any"
              required
            />
          </div>
          <div>
            <AppInput
              v-model.number="widgetDraft.maximum"
              :label="$t('dashboards.maximum')"
              type="number"
              step="any"
              required
            />
          </div>
        </div>
        <div v-if="chosen?.kind === 'chart'">
          <label class="field-label">{{ $t('dashboards.timeRange') }}</label>
          <AppSelect
            :model-value="String(widgetDraft.hours)"
            :label="$t('dashboards.timeRange')"
            :options="ranges"
            @update:model-value="widgetDraft.hours = Number($event)"
          />
        </div>
        <div class="flex justify-end gap-2">
          <AppButton @click="dialogOpen = false">{{ $t('cancel') }}</AppButton>
          <AppButton type="submit" variant="accent" :disabled="!canApply">
            {{ $t('save') }}
          </AppButton>
        </div>
      </AppForm>
    </AppDialog>
  </div>
</template>

<style scoped>
.dashboard-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
  gap: 1rem;
}
.dashboard-cell {
  grid-column: span 1;
}
@media (min-width: 640px) {
  .dashboard-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .dashboard-cell {
    grid-column: span min(2, var(--widget-width));
  }
}
@media (min-width: 1280px) {
  .dashboard-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
  .dashboard-cell {
    grid-column: span var(--widget-width);
  }
}
</style>
