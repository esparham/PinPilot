<script setup lang="ts">
import { usePinpilot } from '~/composables/usePinpilot';
import type { Workflow, WorkflowStep } from '~/utils/workflow';

const store = usePinpilot();
const { t } = useI18n();
const recipes = [
  {
    id: 'button',
    label: 'buttonLightRecipe',
    kinds: ['button', 'led'],
    steps: [
      ['button', 'pressed'],
      ['led', 'toggle'],
    ],
  },
  {
    id: 'motion',
    label: 'motionLightRecipe',
    kinds: ['pir', 'led'],
    steps: [
      ['pir', 'motion'],
      ['led', 'on'],
    ],
  },
  {
    id: 'temperature',
    label: 'temperatureRecipe',
    kinds: ['dht22'],
    steps: [
      ['', '__schedule'],
      ['dht22', '__record_reading'],
    ],
  },
];
const recipeId = ref('button');
const recipe = computed(() =>
  recipes.find((item) => item.id === recipeId.value)!,
);
const assigned = reactive<Record<string, string>>({});
const busy = ref(false);
const error = ref('');
const available = (kind: string) =>
  store.devices.filter(
    (device) => device.kind === kind && device.available !== false,
  );
const used = computed(
  () =>
    new Map(
      store.devices.flatMap((device) =>
        (device.pins || []).map((pin) => [pin, device.name] as const),
      ),
    ),
);
const freePins = computed(() =>
  (store.board?.pins || []).filter(
    (pin) =>
      pin.kind === 'gpio' &&
      pin.bcm !== null &&
      !pin.reserved &&
      !used.value.has(pin.bcm),
  ),
);
const occupiedPins = computed(() =>
  (store.board?.pins || []).filter(
    (pin) => pin.bcm !== null && used.value.has(pin.bcm),
  ),
);

watch(
  [recipe, () => store.devices],
  () => {
    for (const kind of recipe.value.kinds) {
      if (!available(kind).some((device) => device.id === assigned[kind]))
        assigned[kind] = available(kind)[0]?.id || '';
    }
  },
  { immediate: true },
);
function pinLabel(bcm: number | null, physical: number) {
  return t('recipePinLabel', [physical, bcm]);
}

async function create() {
  const selected = recipe.value;
  if (selected.kinds.some((kind) => !assigned[kind])) return;
  busy.value = true;
  error.value = '';
  try {
    const steps: WorkflowStep[] = selected.steps.map(
      ([kind, capability], index) => ({
        id: index === 0 ? 'trigger' : 'action',
        kind: index === 0 ? 'trigger' : 'action',
        name: '',
        after: index === 0 ? null : 'trigger',
        route: 'next',
        device_id: kind ? assigned[kind] || null : null,
        capability: capability || null,
        comparison: 'eq',
        inputs:
          capability === '__schedule'
            ? { mode: 'interval', minutes: 5 }
            : capability === '__record_reading'
              ? { port: 'temperature_c' }
              : {},
      }),
    );
    const drafts = [{ name: t(selected.label), steps, pins: {} }];
    if (selected.id === 'motion')
      drafts.push({
        name: t('motionRecipeOff'),
        pins: {},
        steps: steps.map((node) => ({
          ...node,
          capability: node.kind === 'trigger' ? 'clear' : 'off',
        })),
      });
    const [workflow, ...companions] = await $fetch<Workflow[]>(
      '/api/workflows/batch',
      { method: 'POST', body: drafts },
    );
    if (!workflow) throw new Error();
    store.workflows = [...store.workflows, workflow, ...companions];
    await navigateTo({
      path: '/automations',
      query: { workflow: workflow.id },
    });
  } catch (cause) {
    const detail = (cause as { data?: { detail?: unknown } })?.data?.detail;
    error.value = typeof detail === 'string' ? detail : t('operationFailed');
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <AppCard variant="plain" as="section" class="panel space-y-5">
    <div class="field-label">
      {{ $t('starterProject') }}
      <AppSelect
        v-model="recipeId"
        :label="$t('starterProject')"
        :disabled="busy"
        :options="
          recipes.map((item) => ({ value: item.id, label: $t(item.label) }))
        "
      />
    </div>
    <AppText
      variant="plain"
      class="mb-4 rounded-lg border border-amber-400/30 p-3 text-sm leading-relaxed"
    >
      {{ $t('wiringSafetyWarning') }}
      <NuxtLink to="/help" class="underline">
        {{ $t('safetyDisclaimerTitle') }}
      </NuxtLink>
    </AppText>
    <div class="grid gap-4 md:grid-cols-2">
      <div class="space-y-3">
        <AppText variant="plain" as="h3" class="font-semibold">
          {{ $t('wiringGuide') }}
        </AppText>
        <AppText
          variant="plain"
          v-for="kind in recipe.kinds"
          :key="kind"
          class="text-sm text-slate-300"
        >
          {{ $t('recipeWiring.' + kind) }}
        </AppText>
        <AppText
          variant="plain"
          v-if="recipe.id === 'motion'"
          class="text-sm text-slate-300"
        >
          {{ $t('motionRecipeClear') }}
        </AppText>
        <details class="detail">
          <summary>{{ $t('recipePinAvailability') }}</summary>
          <AppText variant="plain" class="mt-2 text-sm">
            {{ $t('availableGpio') }}
          </AppText>
          <ul class="mt-1 flex flex-wrap gap-2 text-xs">
            <li
              v-for="pin in freePins"
              :key="pin.physical"
              class="rounded bg-white/5 px-2 py-1"
            >
              {{ pinLabel(pin.bcm, pin.physical) }}
            </li>
          </ul>
          <AppText
            variant="plain"
            v-if="occupiedPins.length"
            class="mt-3 text-sm"
          >
            {{ $t('inUse') }}
          </AppText>
          <ul class="mt-1 flex flex-wrap gap-2 text-xs text-amber-200">
            <li
              v-for="pin in occupiedPins"
              :key="pin.physical"
              class="rounded bg-white/5 px-2 py-1"
            >
              {{ pinLabel(pin.bcm, pin.physical) }} · {{ used.get(pin.bcm!) }}
            </li>
          </ul>
        </details>
      </div>
      <div class="space-y-3">
        <RecipeDeviceAssignment
          v-for="kind in recipe.kinds"
          :key="kind"
          :kind="kind"
          :label="
            store.board?.devices.find((device) => device.kind === kind)?.name ||
            kind
          "
          :model-value="assigned[kind] || ''"
          :busy="busy"
          :options="[
            { value: '', label: $t('chooseADeviceOrDataSource') },
            ...available(kind).map((device) => ({
              value: device.id,
              label: device.name,
            })),
          ]"
          :has-devices="!!available(kind).length"
          @update:model-value="assigned[kind] = $event"
        />
      </div>
    </div>
    <AppText variant="plain" class="text-sm text-slate-400">
      {{
        $t(
          recipe.id === 'temperature'
            ? 'temperatureRecipeNext'
            : 'lightRecipeNext',
        )
      }}
    </AppText>
    <AppText
      variant="plain"
      v-if="error"
      role="alert"
      class="text-sm text-rose-300"
    >
      {{ error }}
    </AppText>
    <AppButton
      variant="plain"
      type="submit"
      class="primary"
      :disabled="busy || recipe.kinds.some((kind) => !assigned[kind])"
      @click="create"
    >
      {{ $t('createRecipeDraft') }}
    </AppButton>
  </AppCard>
</template>
