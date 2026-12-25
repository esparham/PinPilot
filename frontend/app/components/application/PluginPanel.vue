<script setup lang="ts">
import { usePinpilot, type Device } from '~/composables/usePinpilot';
import { getAppearanceFont } from '~/composables/useAppearancePreferences';
import { onDeviceEvent } from '~/services/pinpilotLive';

const props = defineProps<{
  url?: string;
  kind: string;
  mode: 'setup' | 'live' | 'source';
  device?: Device | null;
  options?: Record<string, any>;
}>();
const emit = defineEmits<{
  draft: [options: Record<string, any>];
  valid: [valid: boolean];
}>();
const frame = ref<HTMLIFrameElement>();
const { locale } = useI18n();
const store = usePinpilot();
const editor = ref<{ id: number | string; title: string }>();
const editorValue = ref('');
const editorError = ref(false);
const codeEditor = useTemplateRef('codeEditor');
const editorTitle = useId();
const credentialRequest = ref<{ id: number; label: string }>();
const selectedCredential = ref('');
const credentialTitle = useId();
let loaded = false;
let ready = false;
let busy = false;
let themeObserver: MutationObserver | undefined;
let stopDeviceEvents: (() => void) | undefined;

const themeColors = {
  canvas: '--color-canvas',
  panel: '--color-panel',
  dialog: '--color-dialog',
  control: '--color-control',
  input: '--color-input',
  text: '--page-ink',
  mutedText: '--color-slate-400',
  brand: '--brand',
  accent: '--accent-rgb',
  accentText: '--primary-ink',
};

function send(type: string, body: object = {}) {
  // Public device options and ports can contain Vue proxies, which postMessage cannot clone.
  const message = JSON.parse(JSON.stringify({ protocol: 2, type, ...body }));
  frame.value?.contentWindow?.postMessage(message, '*');
}
function readHostTheme() {
  const root = document.documentElement;
  const { theme, accent, uiSize, density, motion, contrast, uiFont } =
    root.dataset;
  const font = getAppearanceFont(uiFont);
  const style = getComputedStyle(root);
  const colors = Object.fromEntries(
    Object.entries(themeColors).map(([name, token]) => {
      const value = style.getPropertyValue(token).trim();
      return [name, name === 'accent' ? `rgb(${value})` : value];
    }),
  );
  return {
    name: theme,
    accent: accent || 'theme',
    colorScheme: style.colorScheme,
    appearance: { size: uiSize, density, motion, contrast },
    colors,
    font,
  };
}
function sendState() {
  if (ready && props.mode !== 'setup')
    send('state', {
      state: {
        ports: props.device?.ports || {},
        available: props.device?.available,
        error: props.device?.sensor_error,
      },
    });
}
function initialize() {
  if (loaded) {
    ready = false;
    editor.value = undefined;
    credentialRequest.value = undefined;
    themeObserver?.disconnect();
    if (props.mode === 'setup') emit('valid', false);
    return;
  }
  loaded = true;
  ready = true;
  // Setup frames start from saved public options. Draft credentials stay in the editing frame.
  send('init', {
    kind: props.kind,
    options: props.device?.options ?? {},
    theme: readHostTheme(),
    locale: locale.value,
    translations:
      (
        props.device?.definition ??
        store.board?.devices.find((device) => device.kind === props.kind)
      )?.translations ?? {},
  });
  // Read the applied CSS after the host updates its root attributes and accent style.
  themeObserver = new MutationObserver(() =>
    send('theme', { theme: readHostTheme() }),
  );
  themeObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: [
      'data-theme',
      'data-accent',
      'style',
      'data-ui-size',
      'data-density',
      'data-motion',
      'data-contrast',
      'data-ui-font',
    ],
  });
  sendState();
}

async function receive(event: MessageEvent) {
  if (
    !ready ||
    event.origin !== 'null' ||
    event.source !== frame.value?.contentWindow ||
    event.data?.protocol !== 2
  )
    return;
  const { type, options, action, parameters, id } = event.data;
  if (props.mode === 'setup' && type === 'invalidDraft') emit('valid', false);
  if (
    props.mode === 'setup' &&
    type === 'draft' &&
    options &&
    typeof options === 'object' &&
    !Array.isArray(options)
  ) {
    emit('draft', options);
    emit('valid', true);
  }
  if (busy || editor.value || credentialRequest.value) return;
  if (
    props.mode !== 'setup' &&
    type === 'selectCredential' &&
    typeof id === 'number'
  ) {
    const field = props.device?.definition?.actions
      ?.find((spec) => spec.name === action)
      ?.parameters?.find(
        (field) => field.name === event.data.field && field.type === 'secret',
      );
    if (!field) return;
    selectedCredential.value = '';
    credentialRequest.value = {
      id,
      label: typeof field.label === 'string' ? field.label : field.name,
    };
    return;
  }
  if (props.mode === 'source' && type === 'editJson') {
    const { value, title } = event.data;
    if (
      (typeof id !== 'number' && typeof id !== 'string') ||
      typeof value !== 'string' ||
      value.length > 256_000 ||
      (title !== undefined && typeof title !== 'string')
    ) {
      send('error', { id, message: 'Invalid editor request' });
      return;
    }
    editorValue.value = value;
    editorError.value = false;
    editor.value = { id, title: title?.slice(0, 120) ?? '' };
    nextTick(() => codeEditor.value?.focus());
    return;
  }
  const preview = props.mode === 'setup' && type === 'preview';
  const invoke =
    props.mode !== 'setup' &&
    type === 'action' &&
    props.device?.definition?.actions?.some((spec) => spec.name === action);
  if (!preview && !invoke) return;
  busy = true;
  const source = frame.value;
  try {
    if (preview) {
      const result = await $fetch(
        '/api/plugin-packages/preview/' + encodeURIComponent(props.kind),
        {
          method: 'POST',
          body: { options: props.options || {}, instance_id: props.device?.id },
          credentials: 'include',
        },
      );
      if (source === frame.value) send('previewResult', { id, result });
    } else {
      const state = await $fetch<Device & { action_result: any }>(
        `/api/devices/${props.device!.id}/actions`,
        {
          method: 'POST',
          body: { action, parameters },
          credentials: 'include',
        },
      );
      if (source === frame.value)
        send('actionResult', { id, result: state.action_result });
    }
  } catch (error: any) {
    if (source === frame.value)
      send('error', { id, message: error?.data?.detail || error.message });
  } finally {
    busy = false;
  }
}
function finishCredential(accepted: boolean) {
  if (!credentialRequest.value) return;
  send('credentialSelection', {
    id: credentialRequest.value.id,
    accepted,
    ...(accepted ? { credentialId: selectedCredential.value } : {}),
  });
  credentialRequest.value = undefined;
}
function finishEdit(accepted: boolean) {
  if (!editor.value) return;
  let value: unknown;
  if (accepted) {
    try {
      value = JSON.parse(editorValue.value, (_key, item) => {
        if (typeof item === 'number' && !Number.isFinite(item))
          throw new TypeError();
        return item;
      });
    } catch {
      editorError.value = true;
      return;
    }
  }
  const { id } = editor.value;
  editor.value = undefined;
  send('editJsonResult', { id, accepted, value });
}
watch(() => props.device, sendState, { deep: true });
watch(locale, (value) => {
  if (ready) send('locale', { locale: value });
});
onMounted(() => {
  window.addEventListener('message', receive);
  stopDeviceEvents = onDeviceEvent((message) => {
    if (
      ready &&
      props.mode !== 'setup' &&
      message.device.id === props.device?.id
    ) {
      send('event', { event: message.event, payload: message.payload });
    }
  });
});
onBeforeUnmount(() => {
  themeObserver?.disconnect();
  stopDeviceEvents?.();
  window.removeEventListener('message', receive);
});
</script>

<template>
  <iframe
    ref="frame"
    :src="url"
    :title="$t('valueValuePanel', [kind, mode])"
    sandbox="allow-scripts"
    class="w-full rounded-lg border border-white/10 bg-dialog"
    :class="
      mode === 'source'
        ? 'h-[75vh] min-h-96'
        : mode === 'setup'
          ? 'h-[520px]'
          : 'h-64'
    "
    @load="initialize"
  />
  <AppModalTransition>
    <AppModal
      v-if="credentialRequest"
      :aria-labelledby="credentialTitle"
      class="panel w-full max-w-md space-y-4"
      @dismiss="finishCredential(false)"
    >
      <AppText :id="credentialTitle" as="h3" variant="heading">
        {{ $t('savedCredentialForField', [credentialRequest.label]) }}
      </AppText>
      <CredentialPicker v-model="selectedCredential" />
      <div class="flex justify-end gap-2">
        <AppButton @click="finishCredential(false)">
          {{ $t('cancel') }}
        </AppButton>
        <AppButton variant="primary" @click="finishCredential(true)">
          {{ $t('select') }}
        </AppButton>
      </div>
    </AppModal>
  </AppModalTransition>
  <AppModalTransition>
    <AppModal
      v-if="editor"
      :aria-labelledby="editorTitle"
      class="max-h-[calc(100dvh-1.5rem)] w-full max-w-xl overflow-y-auto rounded-2xl border border-white/10 bg-dialog p-5 shadow-2xl"
      @dismiss="finishEdit(false)"
    >
      <AppText variant="plain" as="h3" :id="editorTitle" class="section-title">
        {{ editor.title || $t('pluginJsonEditor.label') }}
      </AppText>
      <div class="mt-4 space-y-3">
        <JsCodeEditor
          ref="codeEditor"
          v-model="editorValue"
          language="json"
          :label="$t('pluginJsonEditor.label')"
          :max-length="256000"
        />
        <AppText
          variant="plain"
          v-if="editorError"
          role="alert"
          class="text-sm text-rose-300"
        >
          {{ $t('pluginJsonEditor.invalid') }}
        </AppText>
        <div class="flex justify-end gap-2">
          <AppButton
            variant="plain"
            type="button"
            class="device-action"
            @click="finishEdit(false)"
          >
            {{ $t('cancel') }}
          </AppButton>
          <AppButton
            variant="plain"
            type="button"
            class="device-action device-action-on"
            @click="finishEdit(true)"
          >
            {{ $t('save') }}
          </AppButton>
        </div>
      </div>
    </AppModal>
  </AppModalTransition>
</template>
