<script setup lang="ts">
import { apiErrorMessage } from '~/utils/errorHelp';
import { translatePluginText } from '~/utils/pinpilot/pluginText';
import {
  controlActive,
  definitionFor,
  rgbHex,
  usePinpilot,
  type Device,
  type DeviceControl,
} from '~/composables/usePinpilot';

const props = defineProps<{
  device: Device;
  control: DeviceControl;
  dashboard?: boolean;
  disabled?: boolean;
}>();
const store = usePinpilot();
const { t, locale } = useI18n();
const action = computed(() =>
  definitionFor(store.board, props.device)?.actions?.find(
    (item) => item.name === props.control.action,
  ),
);
const fields = computed(() =>
  (action.value?.parameters ?? []).map((field) => ({
    ...field,
    required: field.required ?? !Object.hasOwn(field, 'default'),
  })),
);
const parameter = computed(() =>
  fields.value.find((field) => field.name === props.control.parameter),
);
const reading = computed(() =>
  props.control.output ? props.device.ports?.[props.control.output] : undefined,
);
const active = computed(() => controlActive(props.device, props.control));
const retryableAction = computed(
  () =>
    props.dashboard &&
    definitionFor(store.board, props.device)?.direction === 'source' &&
    (props.control.type ?? 'action') === 'action',
);
const unavailable = computed(
  () =>
    props.disabled ||
    (props.device.available === false && !retryableAction.value),
);
const label = computed(() => {
  const key =
    active.value && props.control.type === 'toggle' && props.control.off_label
      ? props.control.off_label
      : props.control.label;
  return key
    ? translatePluginText(t, key, locale.value, [props.device.name])
    : action.value?.label;
});

const inputs = ref<Record<string, any>>({});
const result = ref<unknown>();
const error = ref('');
const busy = ref(false);
const completed = ref(false);
const pendingColor = ref<string>();
let held = false;
let holdQueue = Promise.resolve();

async function execute(name: string, values: Record<string, unknown> = {}) {
  error.value = '';
  result.value = undefined;
  completed.value = false;
  try {
    const response = await store.executeAction(props.device, name, values);
    result.value = response.action_result ?? response.execution_output?.result;
    completed.value = true;
  } catch (failure: any) {
    error.value = apiErrorMessage(failure, t('operationFailed'));
  }
}

async function submit() {
  if (busy.value || unavailable.value) return;
  busy.value = true;
  const { action, type, off_action, parameter } = props.control;
  try {
    if (type === 'toggle') {
      await execute(
        active.value && off_action ? off_action : action,
        parameter ? { [parameter]: !active.value } : {},
      );
    } else {
      await execute(action, inputs.value);
    }
  } finally {
    busy.value = false;
  }
}

function setValue(value: unknown) {
  return execute(props.control.action, { [props.control.parameter!]: value });
}

async function setColor(color: string) {
  const sending = pendingColor.value !== undefined;
  pendingColor.value = color;
  if (sending) return;
  let sent: string;
  do {
    sent = pendingColor.value;
    await setValue(sent);
  } while (pendingColor.value !== sent);
  pendingColor.value = undefined;
}

function hold(pressed: boolean) {
  if (held === pressed || (pressed && unavailable.value)) return;
  held = pressed;
  holdQueue = holdQueue.then(() => setValue(pressed));
}

function startHold(event: PointerEvent) {
  if (event.button !== 0 || !event.isPrimary) return;
  const button = event.currentTarget as HTMLButtonElement;
  button.setPointerCapture(event.pointerId);
  hold(true);
}

onBeforeUnmount(() => hold(false));
</script>

<template>
  <div v-if="action && (!control.mock_only || device.mock)" class="min-w-0">
    <AppSwitch
      v-if="dashboard && control.type === 'toggle'"
      :label="label"
      :model-value="active"
      :disabled="busy || unavailable || reading == null"
      @update:model-value="submit"
    />
    <AppInput
      variant="plain"
      v-else-if="control.type === 'range' && parameter"
      type="range"
      :value="
        typeof reading === 'number'
          ? reading
          : (parameter.default ?? parameter.min)
      "
      :min="parameter.min"
      :max="parameter.max"
      :step="parameter.step ?? (parameter.type === 'integer' ? 1 : 'any')"
      :aria-label="label"
      :disabled="unavailable"
      class="accent-emerald-300"
      :class="dashboard ? 'w-full' : 'w-24'"
      @change="setValue(($event.target as HTMLInputElement).valueAsNumber)"
    />
    <AppInput
      variant="plain"
      v-else-if="control.type === 'color'"
      type="color"
      :value="pendingColor ?? rgbHex(reading)"
      :aria-label="label"
      :disabled="unavailable"
      class="size-7 cursor-pointer rounded border-0 bg-transparent"
      @input="setColor(($event.target as HTMLInputElement).value)"
    />
    <AppButton
      variant="plain"
      v-else-if="control.type === 'hold'"
      type="button"
      class="device-action touch-none"
      :disabled="unavailable"
      @pointerdown="startHold"
      @lostpointercapture="hold(false)"
      @keydown.space.enter.prevent="hold(true)"
      @keyup.space.enter.prevent="hold(false)"
      @blur="hold(false)"
    >
      {{ label }}
    </AppButton>
    <AppButton
      variant="plain"
      v-else-if="control.type === 'toggle' || !fields.length"
      type="button"
      class="device-action"
      :class="
        control.type === 'toggle' &&
        (active ? 'device-action-off' : 'device-action-on')
      "
      :disabled="busy || unavailable"
      @click="submit"
    >
      {{ label }}
    </AppButton>
    <AppForm variant="plain" v-else class="space-y-2" @submit.prevent="submit">
      <fieldset :disabled="busy || unavailable">
        <PluginFields v-model="inputs" :schema="fields" />
      </fieldset>
      <AppButton
        variant="plain"
        type="submit"
        class="device-action"
        :disabled="busy || unavailable"
      >
        {{ label }}
      </AppButton>
    </AppForm>
    <ErrorNotice v-if="error" :message="error" class="mt-1" />
    <ResultValue
      v-else-if="result != null"
      class="mt-2"
      :value="result"
      aria-live="polite"
    />
    <AppText
      v-else-if="
        dashboard && completed && (control.type ?? 'action') === 'action'
      "
      class="mt-2 text-sm text-slate-400"
      role="status"
    >
      {{ $t('completed') }}
    </AppText>
  </div>
</template>
