<script setup lang="ts">
import type {
  Machine,
  MachineAttempt,
  MachineDraft,
  MachineRevision,
  MachineState,
  MachineTransition,
} from '~/utils/stateMachine';
import { automationQuery } from '~/utils/automationLocation';
import { definitionFor } from '~/utils/pinpilot/devices';
const { t } = useI18n();
const store = usePinpilot();
const route = useRoute();
const router = useRouter();
const { ask } = useAppConfirm();
const machines = ref<Machine[]>([]);
const current = ref<Machine>();
const draft = ref<MachineDraft>();
const selected = ref('');
const search = ref('');
const busy = ref(false);
const invalidInputs = reactive(new Set<string>());
function markInvalid(key: string, value: boolean) {
  if (value) invalidInputs.add(key);
  else invalidInputs.delete(key);
}
watch(selected, () => invalidInputs.clear());
const error = ref('');
const history = ref<MachineAttempt[]>([]);
const revisions = ref<MachineRevision[]>([]);
const details = ref('diagram');
const inspectorOpen = ref(false);
const wide = useAutomationDesktop();
const inspectorExpanded = ref(false);
const docked = computed(() => wide.value && !inspectorExpanded.value);
const inspectorHeading = ref<{ focus: (options?: FocusOptions) => void }>();
watch(docked, () =>
  nextTick(() => inspectorHeading.value?.focus({ preventScroll: true })),
);
const transitionSource = ref<string>();
const transitionTarget = ref<string>();
const pickerHeading = ref<HTMLElement>();
const pickerTitle = useId();
let pickerOpener: HTMLElement | null = null;
let inspectorOpener: HTMLElement | null = null;
const previewOpen = ref(false);
const eventName = ref('');
const eventPayload = ref('{}');
const previewKind = ref<'event' | 'device' | 'timeout'>('event');
const previewDevice = ref('');
const previewTimeout = ref('');
const previewState = ref('');
const previewResult = ref('');
const previewConditions = ref<{ id: string; passed: boolean }[]>([]);
const runDetails = ref('');
const dirty = computed(
  () =>
    !!draft.value &&
    JSON.stringify(draft.value) !== JSON.stringify(current.value?.draft),
);
const state = computed(() =>
  draft.value?.states.find((item) => item.id === selected.value),
);
const edge = computed(() =>
  draft.value?.transitions.find((item) => item.id === selected.value),
);
const states = computed(
  () =>
    draft.value?.states.map((item) => ({ value: item.id, label: item.name })) ??
    [],
);
const devices = computed(() =>
  store.devices.map((item) => ({ value: item.id, label: item.name })),
);
const events = (id: string | null) =>
  definitionFor(
    store.board,
    store.devices.find((item) => item.id === id),
  )?.events?.map((item) => ({ value: item.name, label: item.label })) ?? [];
const transitionKinds = [
  { value: 'event', icon: '↯' },
  { value: 'device', icon: '⌁' },
  { value: 'timeout', icon: '◷' },
] as const;
const kindOptions = computed(() =>
  transitionKinds.map(({ value, icon }) => ({
    value,
    icon,
    label: t('smKind' + value),
  })),
);
const draftIsPublished = computed(
  () =>
    !!current.value?.published &&
    !dirty.value &&
    JSON.stringify(current.value.draft) ===
      JSON.stringify(current.value.published),
);
const filtered = computed(() =>
  machines.value.filter((item) =>
    item.draft.name.toLowerCase().includes(search.value.toLowerCase()),
  ),
);
const nameOf = (id: string | null) =>
  draft.value?.states.find((item) => item.id === id)?.name ?? id ?? '—';
const previewRows = computed(() =>
  previewConditions.value.map((item) => {
    const transition = draft.value?.transitions.find(
      (edge) => edge.id === item.id,
    );
    return {
      id: item.id,
      transition: transition
        ? nameOf(transition.source) + ' → ' + nameOf(transition.target)
        : item.id,
      passed: t(item.passed ? 'smPassed' : 'smNotPassed'),
    };
  }),
);
const currentName = (item: Machine) =>
  item.published?.states.find((state) => state.id === item.current_state)
    ?.name ?? '—';
const api = '/api/state-machines';
let ticker: ReturnType<typeof setInterval> | undefined;

function newId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), (byte) =>
    byte.toString(16).padStart(2, '0'),
  ).join('');
}

function machineLocation(id?: string) {
  return {
    path: route.path,
    query: automationQuery(route.query, 'machines', id),
    hash: route.hash,
  };
}

function loadMachineFromRoute() {
  const item =
    !route.query.workflow &&
    machines.value.find((machine) => machine.id === route.query.machine);
  if (item && item.id !== current.value?.id) open(item);
  else if (!item && current.value) {
    current.value = undefined;
    draft.value = undefined;
    previewOpen.value = false;
  }
}

function open(item: Machine) {
  current.value = item;
  draft.value = structuredClone(toRaw(item.draft));
  selected.value = draft.value.initial;
  closeInspector(false);
  closePicker(false);
  previewState.value = draft.value.initial;
  previewResult.value = '';
  previewConditions.value = [];
  details.value = 'diagram';
  previewOpen.value = false;
  history.value = [];
  revisions.value = [];
}
async function refresh() {
  const list = await $fetch<Machine[]>(api);
  machines.value = list;
  store.stateMachines = list;
  loadMachineFromRoute();
  const active = list.find((item) => item.id === current.value?.id);
  if (active && current.value) {
    // Preserve the local draft and its optimistic revision while updating runtime information.
    current.value = {
      ...active,
      draft: current.value.draft,
      revision: current.value.revision,
    };
    const root = api + '/' + active.id;
    if (details.value === 'history')
      history.value = await $fetch<MachineAttempt[]>(root + '/history');
    if (details.value === 'revisions')
      revisions.value = await $fetch<MachineRevision[]>(root + '/revisions');
  }
}
async function work(task: () => Promise<void>) {
  busy.value = true;
  error.value = '';
  try {
    await task();
    await refresh();
  } catch (err: any) {
    error.value =
      typeof err?.data?.detail === 'string'
        ? err.data.detail
        : t('smRequestFailed');
  } finally {
    busy.value = false;
  }
}
async function create() {
  await work(async () => {
    const id = newId();
    const item = await $fetch<Machine>(api, {
      method: 'POST',
      body: {
        name: t('smNewMachine'),
        initial: id,
        states: [
          {
            id,
            name: t('smDefaultState'),
            position: { x: 60, y: 60 },
            entry: null,
            exit: null,
          },
        ],
        transitions: [],
      },
    });
    machines.value = [...machines.value, item];
    await router.push(machineLocation(item.id));
  });
}
async function save() {
  if (!current.value || !draft.value) return;
  const saved = await $fetch<Machine>(api + '/' + current.value.id, {
    method: 'PUT',
    body: { ...draft.value, revision: current.value.revision },
  });
  current.value = saved;
  draft.value = structuredClone(toRaw(saved.draft));
}
async function publish() {
  if (!current.value || !draft.value) return;
  const reset =
    !!current.value.current_state &&
    !draft.value.states.some(
      (item) => item.id === current.value?.current_state,
    );
  if (
    reset &&
    !(await ask({
      title: t('smReset'),
      description: t('smResetConfirm'),
      action: t('smReset'),
    }))
  )
    return;
  await work(async () => {
    if (dirty.value) await save();
    current.value = await $fetch<Machine>(
      api + '/' + current.value!.id + '/publish',
      { method: 'POST', body: { revision: current.value!.revision, reset } },
    );
  });
}
async function command(action: string, item = current.value) {
  if (!item) return;
  if (
    action === 'reset' &&
    !(await ask({
      title: t('smReset'),
      description: t('smResetConfirm'),
      action: t('smReset'),
    }))
  )
    return;
  await work(async () => {
    const updated = await $fetch<Machine>(api + '/' + item.id + '/' + action, {
      method: 'POST',
    });
    if (current.value?.id === item.id)
      current.value = {
        ...updated,
        draft: current.value.draft,
        revision: current.value.revision,
      };
  });
}
async function remove(item = current.value) {
  if (!item || !(await ask({ title: t('smDelete'), action: t('smDelete') })))
    return;
  await work(async () => {
    await $fetch(api + '/' + item.id, { method: 'DELETE' });
    if (current.value?.id === item.id) {
      current.value = undefined;
      draft.value = undefined;
      await router.replace(machineLocation());
    }
  });
}
function addState() {
  if (!draft.value || busy.value || draft.value.states.length >= 50) return;
  const id = newId();
  const n = draft.value.states.length;
  let number = n + 1;
  while (
    draft.value.states.some(
      (item) => item.name === t('smStateNumber', { number }),
    )
  )
    number++;
  draft.value.states.push({
    id,
    name: t('smStateNumber', { number }),
    position: { x: 65 + (n % 3) * 230, y: 58 + Math.floor(n / 3) * 145 },
    entry: null,
    exit: null,
  });
  editItem(id);
}
function editItem(id: string) {
  if (busy.value || (selected.value === id && inspectorOpen.value)) return;
  inspectorOpener =
    pickerOpener ?? (document.activeElement as HTMLElement | null);
  closePicker(false);
  selected.value = id;
  inspectorOpen.value = true;
  nextTick(() => inspectorHeading.value?.focus({ preventScroll: true }));
}
function closeInspector(restoreFocus = true) {
  inspectorOpen.value = false;
  inspectorExpanded.value = false;
  invalidInputs.clear();
  const opener = inspectorOpener;
  inspectorOpener = null;
  if (restoreFocus) nextTick(() => opener?.focus({ preventScroll: true }));
}
function chooseTransition(sourceId?: string, targetId?: string) {
  if (!draft.value || busy.value || draft.value.transitions.length >= 200)
    return;
  pickerOpener = document.activeElement as HTMLElement | null;
  closeInspector(false);
  transitionSource.value = sourceId ?? state.value?.id ?? draft.value.initial;
  transitionTarget.value = targetId;
  nextTick(() => pickerHeading.value?.focus());
}
function closePicker(restoreFocus = true) {
  transitionSource.value = undefined;
  transitionTarget.value = undefined;
  const opener = pickerOpener;
  pickerOpener = null;
  if (restoreFocus) nextTick(() => opener?.focus({ preventScroll: true }));
}
function addTransition(kind: MachineTransition['kind']) {
  const source = transitionSource.value;
  if (
    !draft.value ||
    !source ||
    busy.value ||
    draft.value.transitions.length >= 200
  )
    return;
  const id = newId();
  const target =
    transitionTarget.value ??
    draft.value.states.find((item) => item.id !== source)?.id ??
    source;
  draft.value.transitions.push({
    id,
    source,
    target,
    kind,
    event: '',
    device_id: null,
    seconds: 60,
    condition: null,
    action: null,
  });
  editItem(id);
}
function move(id: string, position: NonNullable<MachineState['position']>) {
  const item = draft.value?.states.find((item) => item.id === id);
  if (item) item.position = position;
}
function removeSelected() {
  if (!draft.value || busy.value) return;
  if (state.value && draft.value.states.length > 1) {
    draft.value.states = draft.value.states.filter(
      (item) => item.id !== selected.value,
    );
    draft.value.transitions = draft.value.transitions.filter(
      (item) =>
        item.source !== selected.value && item.target !== selected.value,
    );
    if (draft.value.initial === selected.value)
      draft.value.initial = draft.value.states[0]!.id;
  } else if (edge.value)
    draft.value.transitions = draft.value.transitions.filter(
      (item) => item.id !== selected.value,
    );
  closeInspector(false);
  if (transitionSource.value) closePicker(false);
  selected.value = draft.value.initial;
}
function reorder(delta: number) {
  if (!draft.value || !edge.value) return;
  const index = draft.value.transitions.indexOf(edge.value);
  const next = index + delta;
  if (next < 0 || next >= draft.value.transitions.length) return;
  const [item] = draft.value.transitions.splice(index, 1);
  draft.value.transitions.splice(next, 0, item!);
}
function condition(mode: string) {
  if (!edge.value) return;
  edge.value.condition =
    mode === 'none'
      ? null
      : {
          mode: mode as 'all' | 'any' | 'javascript',
          rules: edge.value.condition?.rules ?? [],
          javascript:
            edge.value.condition?.javascript ||
            'function condition(data) { return true }',
        };
}
function ruleValue(
  rule: { left: unknown; right: unknown },
  key: 'left' | 'right',
  value: string,
) {
  const field =
    'rule-' + edge.value?.condition?.rules.indexOf(rule as any) + '-' + key;
  try {
    rule[key] = JSON.parse(value);
    markInvalid(field, false);
    error.value = '';
  } catch {
    markInvalid(field, true);
    error.value = t('smInvalidJson');
  }
}
async function send(preview: boolean) {
  if (!current.value || !draft.value) return;
  await work(async () => {
    previewConditions.value = [];
    const body = {
      name: eventName.value || 'timeout',
      payload: JSON.parse(eventPayload.value),
    };
    if (preview) {
      const result = await $fetch<{
        target: string;
        transition: string | null;
        conditions: { id: string; passed: boolean }[];
      }>(api + '/preview', {
        method: 'POST',
        body: {
          ...body,
          draft: draft.value,
          state: previewState.value,
          device_id:
            previewKind.value === 'device' ? previewDevice.value : null,
          timeout:
            previewKind.value === 'timeout' ? previewTimeout.value : null,
        },
      });
      previewConditions.value = result.conditions;
      previewResult.value = result.transition
        ? t('smPreviewTarget', { state: nameOf(result.target) })
        : t('smNoTransition');
    } else {
      await $fetch(api + '/' + current.value!.id + '/events', {
        method: 'POST',
        body: { ...body, name: eventName.value },
      });
      previewResult.value = t('smEventAccepted');
    }
  });
}
async function restore(revision: number) {
  if (
    !current.value ||
    !(await ask({ title: t('smRestore'), action: t('smRestore') }))
  )
    return;
  await work(async () => {
    current.value = await $fetch<Machine>(
      api + '/' + current.value!.id + '/revisions/' + revision + '/restore',
      { method: 'POST' },
    );
  });
}
async function inspectRun(workflow: string, run: string) {
  await work(async () => {
    const runs = await $fetch<Record<string, unknown>[]>(
      '/api/workflows/' + workflow + '/runs',
    );
    runDetails.value = JSON.stringify(
      runs.find((item) => item.id === run) ?? {
        id: run,
        status: t('smRunUnavailable'),
      },
      null,
      2,
    );
  });
}
watch(
  () => store.stateMachines,
  (items) => {
    if (!items) return;
    machines.value = items;
    if (!busy.value) loadMachineFromRoute();
    const active = items.find((item) => item.id === current.value?.id);
    if (active && current.value && !busy.value) {
      current.value = {
        ...active,
        draft: current.value.draft,
        revision: current.value.revision,
      };
      if (details.value === 'history')
        void $fetch<MachineAttempt[]>(api + '/' + active.id + '/history')
          .then((items) => {
            history.value = items;
          })
          .catch(() => {});
      if (details.value === 'revisions')
        void $fetch<MachineRevision[]>(api + '/' + active.id + '/revisions')
          .then((items) => {
            revisions.value = items;
          })
          .catch(() => {});
    }
  },
);
watch(() => route.query.machine, loadMachineFromRoute);
onBeforeRouteUpdate(async (to, from) => {
  if (to.query.machine === from.query.machine || !dirty.value) return;
  return await ask({ title: t('smDiscard'), action: t('smDiscard') });
});
watch(details, () => {
  closeInspector(false);
  closePicker(false);
  if (current.value) void refresh().catch(() => {});
});
onMounted(() => {
  void work(refresh);
  ticker = setInterval(() => {
    if (!busy.value && !store.connected) void refresh().catch(() => {});
  }, 5000);
});
onBeforeRouteLeave(
  async () =>
    !store.authenticated ||
    !dirty.value ||
    (await ask({ title: t('smDiscard'), action: t('smDiscard') })),
);
onBeforeUnmount(() => {
  if (ticker) clearInterval(ticker);
});
</script>

<template>
  <AppAlert
    v-if="error && !previewOpen && !inspectorOpen"
    :message="error"
    urgent
  />
  <template v-if="!draft || !current">
    <header class="flex flex-wrap items-center justify-between gap-4 py-2">
      <AppText
        variant="plain"
        as="h2"
        class="text-3xl font-semibold tracking-tight text-white"
      >
        {{ $t('smMachines') }}
      </AppText>
      <AppButton
        variant="plain"
        class="workflow-primary"
        :disabled="busy"
        @click="create"
      >
        {{ $t('smNewMachine') }}
      </AppButton>
    </header>
    <div v-if="machines.length" class="workflow-list">
      <div class="workflow-list-filter">
        <AppInput
          v-model="search"
          type="search"
          class="max-w-sm"
          :aria-label="$t('smSearch')"
          :placeholder="$t('smSearch')"
        />
      </div>
      <AppText
        v-if="!filtered.length"
        variant="plain"
        class="px-5 py-8 text-sm text-slate-400"
        role="status"
      >
        {{ $t('smEmpty') }}
      </AppText>
      <article
        v-for="item in filtered"
        :key="item.id"
        class="workflow-list-row"
      >
        <NuxtLink class="workflow-list-open" :to="machineLocation(item.id)">
          <span aria-hidden="true" class="workflow-list-icon">◇</span>
          <span class="min-w-0">
            <span class="block truncate font-semibold">
              {{ item.draft.name }}
            </span>
            <small class="text-xs text-slate-400">
              {{ $t('smStateCount', item.draft.states.length) }} ·
              {{ $t('smTransitionCount', item.draft.transitions.length) }}
            </small>
          </span>
          <span aria-hidden="true" class="ml-auto text-lg text-slate-400">
            ›
          </span>
        </NuxtLink>
        <div class="workflow-list-actions">
          <span v-if="item.current_state" class="text-xs text-slate-400">
            {{ $t('smCurrent') }}: {{ currentName(item) }}
          </span>
          <AppBadge
            variant="plain"
            class="workflow-status"
            :class="{
              'workflow-status-running': item.status === 'running',
              'text-rose-300': item.status === 'faulted',
            }"
          >
            {{ $t('smStatus' + item.status) }}
          </AppBadge>
          <AppButton
            v-if="
              item.status === 'running' ||
              (item.published_revision &&
                (item.current_state || item.status === 'paused'))
            "
            variant="plain"
            class="workflow-button"
            :disabled="busy"
            @click="
              command(item.status === 'running' ? 'pause' : 'resume', item)
            "
          >
            {{ $t(item.status === 'running' ? 'smStop' : 'smStart') }}
          </AppButton>
          <AppButton
            variant="plain"
            class="workflow-button workflow-button-danger"
            :disabled="busy"
            :aria-label="$t('deleteValue', [item.draft.name])"
            @click="remove(item)"
          >
            {{ $t('delete') }}
          </AppButton>
        </div>
      </article>
    </div>
    <AppCard v-else-if="!busy" variant="plain" class="panel py-10 text-center">
      <AppText variant="plain" class="text-sm text-slate-300">
        {{ $t('smEmpty') }}
      </AppText>
    </AppCard>
  </template>
  <template v-else>
    <header class="workflow-editor-header">
      <div class="workflow-editor-bar">
        <div class="flex min-w-0 flex-wrap items-center gap-2">
          <NuxtLink class="workflow-button" :to="machineLocation()">
            ‹ {{ $t('smMachines') }}
          </NuxtLink>
          <AppBadge
            variant="plain"
            class="workflow-status"
            :class="{
              'workflow-status-running': current.status === 'running',
              'text-rose-300': current.status === 'faulted',
            }"
          >
            {{ $t('smStatus' + current.status) }}
          </AppBadge>
          <span v-if="current.current_state" class="text-xs text-slate-400">
            {{ $t('smCurrent') }}: {{ currentName(current) }}
          </span>
        </div>
        <div class="flex flex-wrap gap-2">
          <AppButton
            v-if="current.status === 'running'"
            variant="plain"
            class="workflow-button"
            :disabled="busy"
            @click="command('pause')"
          >
            {{ $t('smStop') }}
          </AppButton>
          <AppButton
            v-else-if="
              current.published_revision &&
              (current.current_state || current.status === 'paused')
            "
            variant="plain"
            class="workflow-button"
            :disabled="busy"
            @click="command('resume')"
          >
            {{ $t('smStart') }}
          </AppButton>
          <AppButton
            v-if="current.published_revision"
            variant="plain"
            class="workflow-button"
            :disabled="busy"
            @click="command('reset')"
          >
            {{ $t('smReset') }}
          </AppButton>
          <AppButton
            variant="plain"
            class="workflow-button workflow-button-danger"
            :disabled="busy"
            @click="remove()"
          >
            {{ $t('smDelete') }}
          </AppButton>
        </div>
      </div>
      <div class="workflow-toolbar">
        <div class="workflow-identity">
          <AppText
            variant="plain"
            as="label"
            for="machine-name"
            class="text-xs font-medium text-slate-400"
          >
            {{ $t('smMachineName') }}
          </AppText>
          <AppInput
            id="machine-name"
            v-model="draft.name"
            maxlength="100"
            class="workflow-name"
            :disabled="busy"
          />
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <span v-if="dirty" class="mr-1 text-xs text-amber-200">
            {{ $t('unsavedChanges') }}
          </span>
          <AppButton
            variant="plain"
            class="workflow-button"
            :disabled="busy || !!invalidInputs.size"
            @click="previewOpen = true"
          >
            {{ $t('smPreview') }}
          </AppButton>
          <AppButton
            variant="plain"
            class="workflow-button"
            :disabled="
              busy || !dirty || !!invalidInputs.size || !draft.name.trim()
            "
            @click="work(save)"
          >
            {{ $t('smSave') }}
          </AppButton>
          <span v-if="draftIsPublished" class="text-xs text-slate-400">
            {{ $t('published') }}
          </span>
          <AppButton
            v-else
            variant="plain"
            class="workflow-primary"
            :disabled="busy || !!invalidInputs.size || !draft.name.trim()"
            @click="publish"
          >
            {{
              $t(current.published_revision ? 'publishChanges' : 'smPublish')
            }}
          </AppButton>
        </div>
      </div>
    </header>
    <AutomationBoardBar
      :title="
        $t(
          details === 'diagram'
            ? 'smDiagram'
            : details === 'history'
              ? 'smHistory'
              : 'smRevisions',
        )
      "
    >
      <AppButton
        v-if="details !== 'diagram'"
        variant="plain"
        class="workflow-button"
        @click="details = 'diagram'"
      >
        ‹ {{ $t('smDiagram') }}
      </AppButton>
      <AppButton
        v-if="details === 'diagram'"
        variant="plain"
        class="workflow-button"
        :disabled="busy || draft.states.length >= 50"
        @click="addState"
      >
        + {{ $t('smAddState') }}
      </AppButton>
      <AppButton
        v-if="details === 'diagram'"
        variant="plain"
        class="workflow-button"
        :disabled="busy || draft.transitions.length >= 200"
        @click="chooseTransition()"
      >
        + {{ $t('smAddTransition') }}
      </AppButton>
      <AppButton
        v-if="details !== 'history'"
        variant="plain"
        class="workflow-button"
        @click="details = 'history'"
      >
        {{ $t('smHistory') }}
      </AppButton>
      <AppButton
        v-if="details !== 'revisions'"
        variant="plain"
        class="workflow-button"
        @click="details = 'revisions'"
      >
        {{ $t('smRevisions') }}
      </AppButton>
    </AutomationBoardBar>
    <section v-if="details === 'diagram'" class="workflow-workspace">
      <div class="min-w-0">
        <StateMachineCanvas
          :key="current.id"
          :draft="draft"
          :current="current.current_state"
          :selected="selected"
          :disabled="busy"
          @edit="editItem"
          @remove-state="removeSelected"
          @move="move"
          @add-transition="chooseTransition"
        >
          <template #inspector>
            <AutomationInspector
              ref="inspectorHeading"
              :open="inspectorOpen && !!(state || edge)"
              :docked="docked"
              :title="
                state?.name ??
                (edge ? nameOf(edge.source) + ' → ' + nameOf(edge.target) : '')
              "
              modal-class="h-[min(52rem,calc(100dvh-1.5rem))] max-w-[44rem]"
              :close-label="$t('close')"
              :resize-label="
                wide
                  ? $t(
                      docked
                        ? 'expandAutomationSettings'
                        : 'dockAutomationSettings',
                    )
                  : undefined
              "
              :busy="busy"
              @resize="inspectorExpanded = !inspectorExpanded"
              @dismiss="closeInspector()"
            >
              <template #description>
                <div v-if="dirty" class="workflow-unsaved">
                  {{ $t('unsavedChanges') }}
                </div>
                <p class="mt-0.5 break-words text-xs text-slate-400">
                  {{ $t(state ? 'smState' : 'smTransition') }}
                </p>
              </template>
              <AppAlert
                v-if="error"
                class="workflow-dialog-status"
                :message="error"
                urgent
              />
              <section
                v-if="state"
                class="workflow-dialog-body machine-inspector-body"
              >
                <div class="machine-field">
                  <AppInput
                    v-model="state.name"
                    :label="$t('smName')"
                    maxlength="100"
                  />
                </div>
                <AppButton
                  v-if="draft.initial !== state.id"
                  variant="plain"
                  class="workflow-button self-start"
                  @click="draft.initial = state.id"
                >
                  {{ $t('smSetInitial') }}
                </AppButton>
                <AppBadge
                  v-else
                  variant="plain"
                  class="workflow-status workflow-status-running self-start"
                >
                  {{ $t('smInitial') }}
                </AppBadge>
                <StateMachineAction
                  :key="state.id + 'entry'"
                  v-model="state.entry"
                  :label="$t('smEntry')"
                  :workflows="store.workflows"
                  @invalid="markInvalid('entry', $event)"
                />
                <StateMachineAction
                  :key="state.id + 'exit'"
                  v-model="state.exit"
                  :label="$t('smExit')"
                  :workflows="store.workflows"
                  @invalid="markInvalid('exit', $event)"
                />
              </section>
              <section
                v-else-if="edge"
                class="workflow-dialog-body machine-inspector-body"
              >
                <div class="machine-field">
                  <AppText variant="plain" class="field-label">
                    {{ $t('smFrom') }}
                  </AppText>
                  <AppSelect
                    v-model="edge.source"
                    :label="$t('smFrom')"
                    :options="states"
                  />
                </div>
                <div class="machine-field">
                  <AppText variant="plain" class="field-label">
                    {{ $t('smTo') }}
                  </AppText>
                  <AppSelect
                    v-model="edge.target"
                    :label="$t('smTo')"
                    :options="states"
                  />
                </div>
                <div class="machine-field">
                  <AppText variant="plain" class="field-label">
                    {{ $t('smTrigger') }}
                  </AppText>
                  <AppSelect
                    v-model="edge.kind"
                    :label="$t('smTrigger')"
                    :options="kindOptions"
                    @change="edge.event = ''"
                  />
                </div>
                <div v-if="edge.kind === 'event'" class="machine-field">
                  <AppInput v-model="edge.event" :label="$t('smEvent')" />
                </div>
                <template v-else-if="edge.kind === 'device'">
                  <div class="machine-field">
                    <AppText variant="plain" class="field-label">
                      {{ $t('smDevice') }}
                    </AppText>
                    <AppSelect
                      :model-value="edge.device_id ?? ''"
                      :label="$t('smDevice')"
                      :options="devices"
                      @update:model-value="
                        edge.device_id = $event;
                        edge.event = '';
                      "
                    />
                  </div>
                  <div class="machine-field">
                    <AppText variant="plain" class="field-label">
                      {{ $t('smEvent') }}
                    </AppText>
                    <AppSelect
                      v-model="edge.event"
                      :label="$t('smEvent')"
                      :options="events(edge.device_id)"
                    />
                  </div>
                </template>
                <div v-else class="machine-field">
                  <AppInput
                    v-model.number="edge.seconds"
                    type="number"
                    min="0.001"
                    :label="$t('smSeconds')"
                  />
                </div>
                <div class="machine-field">
                  <AppText variant="plain" class="field-label">
                    {{ $t('smCondition') }}
                  </AppText>
                  <AppSelect
                    :label="$t('smCondition')"
                    :model-value="edge.condition?.mode ?? 'none'"
                    :options="
                      ['none', 'all', 'any', 'javascript'].map((value) => ({
                        value,
                        label: $t('smCondition' + value),
                      }))
                    "
                    @update:model-value="condition"
                  />
                </div>
                <template v-if="edge.condition">
                  <AppCodeEditor
                    v-if="edge.condition.mode === 'javascript'"
                    v-model="edge.condition.javascript"
                    :label="$t('smConditionjavascript')"
                  />
                  <template v-else>
                    <div
                      v-for="(rule, index) in edge.condition.rules"
                      :key="index"
                      class="machine-rule machine-field"
                    >
                      <AppInput
                        :model-value="JSON.stringify(rule.left)"
                        :label="$t('smLeft')"
                        @change="ruleValue(rule, 'left', $event.target.value)"
                      />
                      <AppSelect
                        v-model="rule.comparison"
                        :options="
                          ['eq', 'ne', 'gt', 'ge', 'lt', 'le'].map(
                            (value, i) => ({
                              value,
                              label: ['=', '≠', '>', '≥', '<', '≤'][i]!,
                            }),
                          )
                        "
                      />
                      <AppInput
                        :model-value="JSON.stringify(rule.right)"
                        :label="$t('smRight')"
                        @change="ruleValue(rule, 'right', $event.target.value)"
                      />
                      <AppButton
                        variant="plain"
                        class="workflow-secondary"
                        @click="
                          edge.condition.rules.splice(index, 1);
                          invalidInputs.clear();
                        "
                      >
                        {{ $t('smRemoveRule') }}
                      </AppButton>
                    </div>
                    <AppText variant="plain" class="text-xs text-slate-400">
                      {{ $t('smBindingHelp') }}
                    </AppText>
                    <AppButton
                      variant="plain"
                      class="workflow-button self-start"
                      @click="
                        edge.condition.rules.push({
                          left: {
                            $ref: {
                              step: 'event',
                              path: ['payload', 'value'],
                            },
                          },
                          comparison: 'eq',
                          right: true,
                        })
                      "
                    >
                      {{ $t('smAddRule') }}
                    </AppButton>
                  </template>
                </template>
                <StateMachineAction
                  :key="edge.id"
                  v-model="edge.action"
                  :label="$t('smAction')"
                  :workflows="store.workflows"
                  @invalid="markInvalid('action', $event)"
                />
              </section>
              <template v-if="edge" #footer-start>
                <AppMenu
                  :label="
                    $t('workflowStepActions', [
                      nameOf(edge.source) + ' → ' + nameOf(edge.target),
                    ])
                  "
                  :items="[
                    {
                      value: 'earlier',
                      label: $t('smEarlier'),
                      disabled: busy || draft.transitions[0]?.id === edge.id,
                    },
                    {
                      value: 'later',
                      label: $t('smLater'),
                      disabled:
                        busy || draft.transitions.at(-1)?.id === edge.id,
                    },
                    {
                      value: 'remove',
                      label: $t('smRemoveTransition'),
                      disabled: busy,
                    },
                  ]"
                  @select="
                    (value) =>
                      value === 'remove'
                        ? removeSelected()
                        : reorder(value === 'earlier' ? -1 : 1)
                  "
                >
                  <span aria-hidden="true">···</span>
                </AppMenu>
              </template>
              <template #footer-end>
                <AppButton :disabled="busy" @click="closeInspector()">
                  {{ $t('done') }}
                </AppButton>
                <AppButton
                  variant="plain"
                  class="workflow-primary"
                  :disabled="
                    busy || !dirty || !!invalidInputs.size || !draft.name.trim()
                  "
                  @click="work(save)"
                >
                  {{ $t('saveDraft') }}
                </AppButton>
              </template>
            </AutomationInspector>
          </template>
        </StateMachineCanvas>
        <section class="machine-transition-list">
          <div class="flex items-center justify-between gap-2 px-4 py-3">
            <AppText variant="plain" as="h3" class="text-sm font-semibold">
              {{ $t('smTransitions') }}
              <span class="ml-1 text-xs text-slate-400">
                {{ draft.transitions.length }}
              </span>
            </AppText>
          </div>
          <AppText
            v-if="!draft.transitions.length"
            variant="plain"
            class="px-4 pb-4 text-sm text-slate-400"
          >
            {{ $t('smEmptyTransitions') }}
          </AppText>
          <AppButton
            v-for="(item, index) in draft.transitions"
            :key="item.id"
            variant="plain"
            class="machine-transition-row"
            :aria-pressed="selected === item.id"
            @click="editItem(item.id)"
          >
            <span class="text-xs tabular-nums text-slate-400">
              {{ index + 1 }}
            </span>
            <span class="min-w-0 truncate font-medium">
              {{ nameOf(item.source) }} → {{ nameOf(item.target) }}
            </span>
            <span class="truncate text-xs text-slate-400">
              {{
                item.kind === 'timeout'
                  ? $t('smAfterSeconds', { seconds: item.seconds })
                  : item.event || $t('smEvent')
              }}
            </span>
            <span aria-hidden="true" class="ml-auto text-slate-400">›</span>
          </AppButton>
        </section>
      </div>
      <AutomationPicker
        :open="!!transitionSource"
        :labelledby="pickerTitle"
        @dismiss="closePicker()"
      >
        <template #header>
          <div class="min-w-0">
            <h2
              :id="pickerTitle"
              ref="pickerHeading"
              tabindex="-1"
              class="text-base font-semibold"
            >
              {{ $t('smAddTransition') }}
            </h2>
            <p
              v-if="transitionSource"
              class="mt-1 break-words text-xs text-slate-400"
            >
              {{
                transitionTarget
                  ? nameOf(transitionSource) + ' → ' + nameOf(transitionTarget)
                  : $t('smFrom') + ' ' + nameOf(transitionSource)
              }}
            </p>
          </div>
          <AppButton
            variant="plain"
            class="workflow-secondary px-2 text-xl leading-none"
            :aria-label="$t('close')"
            @click="closePicker()"
          >
            ×
          </AppButton>
        </template>
        <div class="workflow-picker-content">
          <div class="workflow-picker-options">
            <WorkflowStepPickerOption
              v-for="option in kindOptions"
              :key="option.value"
              :title="option.label"
              :icon="option.icon"
              :disabled="busy"
              @select="addTransition(option.value)"
            />
          </div>
        </div>
      </AutomationPicker>
    </section>
    <section v-else class="workflow-workspace">
      <template v-if="details === 'history'">
        <AppCard
          variant="plain"
          class="machine-history-row"
          v-for="attempt in history"
          :key="attempt.id"
        >
          <div class="flex flex-wrap items-center gap-2">
            <AppBadge
              :tone="attempt.status === 'succeeded' ? 'accent' : 'danger'"
            >
              {{ $t('smHistory' + attempt.status) }}
            </AppBadge>
            <strong>
              {{ attempt.source_name ?? '—' }} → {{ attempt.target_name }}
            </strong>
            <span>{{ attempt.event }}</span>
            <span class="text-xs text-slate-400">
              {{ new Date(attempt.started_at * 1000).toLocaleString() }}
              <template v-if="attempt.finished_at">
                ·
                {{
                  Math.round((attempt.finished_at - attempt.started_at) * 1000)
                }}
                ms
              </template>
            </span>
          </div>
          <details
            v-if="attempt.payload && Object.keys(attempt.payload).length"
          >
            <summary class="cursor-pointer text-sm">
              {{ $t('smPayload') }}
            </summary>
            <pre class="overflow-auto text-xs">{{
              JSON.stringify(attempt.payload, null, 2)
            }}</pre>
          </details>
          <AppAlert v-if="attempt.error" :message="attempt.error" urgent />
          <div
            v-for="phase in attempt.phases"
            :key="phase.name"
            class="flex flex-wrap items-center gap-2"
          >
            <span>
              {{ $t('smPhase' + phase.name) }} ·
              {{ $t('smHistory' + phase.status) }}
            </span>
            <AppButton
              variant="plain"
              class="workflow-button"
              v-if="phase.run_id"
              @click="inspectRun(phase.workflow_id, phase.run_id)"
            >
              {{ $t('smViewRun') }}
            </AppButton>
          </div>
        </AppCard>
        <AppCard
          variant="plain"
          class="machine-history-row"
          v-if="runDetails"
          :title="$t('smViewRun')"
        >
          <pre class="overflow-auto text-xs">{{ runDetails }}</pre>
          <AppButton
            variant="plain"
            class="workflow-button"
            @click="runDetails = ''"
          >
            {{ $t('smClose') }}
          </AppButton>
        </AppCard>
        <AppText
          v-if="!history.length"
          variant="plain"
          class="p-5 text-sm text-slate-400"
        >
          {{ $t('smNoHistory') }}
        </AppText>
      </template>
      <template v-else>
        <AppCard
          variant="plain"
          class="machine-history-row"
          v-for="revision in revisions"
          :key="revision.revision"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span>
              {{ $t('smRevision', { revision: revision.revision }) }} ·
              {{ new Date(revision.published_at * 1000).toLocaleString() }}
            </span>
            <AppButton
              variant="plain"
              class="workflow-button"
              @click="restore(revision.revision)"
            >
              {{ $t('smRestore') }}
            </AppButton>
          </div>
        </AppCard>
      </template>
    </section>
    <AppDialog
      v-model:open="previewOpen"
      :label="$t('smPreview')"
      class="machine-preview-dialog"
      data-select-overlay
    >
      <div class="workflow-editor-bar border-b border-slate-700">
        <AppText variant="plain" as="h2" class="text-base font-semibold">
          {{ $t('smPreview') }}
        </AppText>
        <AppButton
          variant="plain"
          class="workflow-button"
          @click="previewOpen = false"
        >
          {{ $t('smClose') }}
        </AppButton>
      </div>
      <div class="machine-inspector-body">
        <AppText
          v-if="error"
          variant="plain"
          class="text-sm text-rose-300"
          role="alert"
        >
          {{ error }}
        </AppText>
        <div class="grid gap-3 sm:grid-cols-2">
          <div class="machine-field">
            <AppText variant="plain" class="field-label">
              {{ $t('smState') }}
            </AppText>
            <AppSelect
              v-model="previewState"
              :label="$t('smState')"
              :options="states"
            />
          </div>
          <div class="machine-field">
            <AppText variant="plain" class="field-label">
              {{ $t('smTrigger') }}
            </AppText>
            <AppSelect
              v-model="previewKind"
              :label="$t('smTrigger')"
              :options="kindOptions"
            />
          </div>
          <template v-if="previewKind === 'device'">
            <div class="machine-field">
              <AppText variant="plain" class="field-label">
                {{ $t('smDevice') }}
              </AppText>
              <AppSelect
                v-model="previewDevice"
                :label="$t('smDevice')"
                :options="devices"
              />
            </div>
            <div class="machine-field">
              <AppText variant="plain" class="field-label">
                {{ $t('smEvent') }}
              </AppText>
              <AppSelect
                v-model="eventName"
                :label="$t('smEvent')"
                :options="events(previewDevice)"
              />
            </div>
          </template>
          <div v-else-if="previewKind === 'timeout'" class="machine-field">
            <AppText variant="plain" class="field-label">
              {{ $t('smTransition') }}
            </AppText>
            <AppSelect
              v-model="previewTimeout"
              :label="$t('smTransition')"
              :options="
                draft.transitions
                  .filter((item) => item.kind === 'timeout')
                  .map((item) => ({
                    value: item.id,
                    label: nameOf(item.source) + ' → ' + nameOf(item.target),
                  }))
              "
            />
          </div>
          <div v-else class="machine-field">
            <AppInput v-model="eventName" :label="$t('smEvent')" />
          </div>
        </div>
        <AppTextarea v-model="eventPayload" :label="$t('smPayload')" rows="3" />
        <div class="flex flex-wrap items-center gap-2">
          <AppButton
            variant="plain"
            class="workflow-button"
            :disabled="busy"
            @click="send(true)"
          >
            {{ $t('smPreview') }}
          </AppButton>
          <AppButton
            variant="plain"
            class="workflow-primary"
            :disabled="
              busy ||
              current.status !== 'running' ||
              previewKind !== 'event' ||
              !eventName
            "
            @click="send(false)"
          >
            {{ $t('smSend') }}
          </AppButton>
          <AppText variant="plain">{{ previewResult }}</AppText>
        </div>
        <AppDataGrid
          v-if="previewConditions.length"
          :columns="[
            { key: 'transition', label: $t('smTransition') },
            { key: 'passed', label: $t('smCondition') },
          ]"
          :rows="previewRows"
        />
      </div>
    </AppDialog>
  </template>
</template>
