<script setup lang="ts">
import { isPicoInterface } from '~/utils/pinpilot/devices';
import { apiErrorMessage } from '~/utils/errorHelp';
import { usePinpilot, type Device } from '~/composables/usePinpilot';

const props = defineProps<{ device: Device; standalone?: boolean }>();
const { t } = useI18n();
const store = usePinpilot();

const operation = ref('');
const inputs = ref<Record<string, any>>({});
const busy = ref(false);
const message = ref('');
const result = ref<{ result: unknown; state: Record<string, unknown> }>();
const resultPanel = ref<HTMLElement | null>(null);
const operations = computed(
  () =>
    props.device.definition?.actions?.filter((action) => !action.hidden) || [],
);
const selected = computed(() =>
  operations.value.find((item) => item.name === operation.value),
);
const choices = computed(() =>
  operations.value.map((item) => ({
    value: item.name,
    label: item.name === '__read_state' ? t('readCurrentState') : item.label,
  })),
);
const unavailable = computed(() => props.device.available === false);
const canRun = computed(
  () => !busy.value && !unavailable.value && !!selected.value,
);

function select(name: string) {
  operation.value = name;
  inputs.value = {};
  result.value = undefined;
  message.value = '';
}

watch(
  operations,
  (items) => {
    if (!items.some((item) => item.name === operation.value))
      select(items[0]?.name || '');
  },
  { immediate: true },
);

async function invoke() {
  if (!canRun.value) return;
  if (isPicoInterface(props.device.kind) && ['reset', 'soft_reset', 'bootloader'].includes(operation.value)
    && !window.confirm(t('picoCommands.restart'))) return
  busy.value = true;
  message.value = '';
  result.value = undefined;
  try {
    const response = await store.executeAction(
      props.device,
      operation.value,
      inputs.value,
    );
    result.value = response.execution_output;
  } catch (error: any) {
    message.value = apiErrorMessage(error, t('operationFailed'));
  } finally {
    busy.value = false;
  }
  if (props.standalone) {
    await nextTick();
    resultPanel.value?.scrollIntoView({ block: 'nearest' });
  }
}

defineExpose({ busy });
</script>

<template>
  <div
    class="grid items-start gap-4"
    :class="{ 'xl:grid-cols-2': standalone && operations.length }"
  >
    <AppForm
      variant="plain"
      class="min-w-0 space-y-4"
      :class="{ panel: standalone }"
      @submit.prevent="invoke"
    >
      <div
        v-if="standalone"
        class="flex flex-wrap items-center justify-between gap-2"
      >
        <AppText variant="plain" as="h3" class="section-title">
          {{ $t('runSourceAction') }}
        </AppText>
        <AppButton
          variant="plain"
          v-if="operations.length"
          type="submit"
          class="device-action device-action-on min-h-10 min-w-24 disabled:opacity-50"
          :disabled="!canRun"
        >
          {{ busy ? $t('running2') : $t('run') }}
        </AppButton>
      </div>
      <template v-if="operations.length">
        <AppText
          variant="plain"
          v-if="standalone && choices.length === 1"
          class="text-sm text-slate-300"
        >
          {{ choices[0]?.label }}
        </AppText>
        <div v-else class="field-label">
          {{ $t('action') }}
          <AppSelect
            :label="$t('action')"
            :options="choices"
            :model-value="operation"
            :disabled="busy || unavailable"
            @update:model-value="select"
          />
        </div>
        <fieldset
          v-if="selected?.parameters?.length"
          class="min-w-0"
          :disabled="busy || unavailable"
        >
          <PicoCommandInput
            v-if="isPicoInterface(device.kind) && ['exec', 'eval', 'run', 'mount', 'repl'].includes(operation)"
            :key="operation"
            v-model="inputs"
            :operation="operation"
          />
          <PluginFields
            v-else
            :key="operation"
            v-model="inputs"
            :schema="selected.parameters"
          />
        </fieldset>
      </template>
      <AppText variant="plain" v-else class="text-sm text-slate-400">
        {{ $t('sourceHasNoManualActions') }}
      </AppText>
      <div v-if="!standalone" class="flex flex-wrap gap-2">
        <AppButton
          variant="plain"
          v-if="operations.length"
          type="submit"
          class="device-action device-action-on disabled:opacity-50"
          :disabled="!canRun"
        >
          {{ busy ? $t('running2') : $t('run') }}
        </AppButton>
        <slot name="actions" :busy="busy" />
      </div>
    </AppForm>

    <section
      v-if="(standalone && operations.length) || busy || result || message"
      ref="resultPanel"
      class="min-w-0 scroll-mt-20 space-y-3"
      :class="standalone ? 'panel' : 'rounded-lg border border-white/10 p-3'"
      aria-live="polite"
    >
      <AppText
        variant="plain"
        as="h3"
        :class="standalone ? 'section-title' : 'text-sm font-semibold'"
      >
        {{ $t('latestManualResult') }}
      </AppText>
      <AppText variant="plain" v-if="busy" class="text-sm text-slate-400">
        {{ $t('running2') }}
      </AppText>
      <ErrorNotice v-else-if="message" :message="message" />
      <template v-else-if="result">
        <AppText
          variant="plain"
          v-if="operation === '__read_state' && result.result === null"
          class="text-sm"
        >
          {{ $t('noPluginReading') }}
        </AppText>
        <ResultValue v-else-if="result.result != null" :value="result.result" />
        <template v-else>
          <AppText variant="plain" class="text-sm">
            {{ $t('completed') }}
          </AppText>
          <ResultValue
            v-if="result.state.last_read_at != null"
            :value="result.state.ports || result.state.value"
          />
        </template>
      </template>
      <AppText variant="plain" v-else class="text-sm text-slate-400">
        {{ $t('sourceNoManualResult') }}
      </AppText>
    </section>
  </div>
</template>
