import * as Vue from 'vue';
import { createI18n } from 'vue-i18n';
import './theme.css';
import '../assets/css/controls.css';

type PanelTheme = {
  colorScheme?: string;
  colors?: Record<string, string>;
  appearance?: {
    size?: string;
    density?: string;
    motion?: string;
    contrast?: string;
  };
  font?: {
    family: string;
    face?: { name: string; source: string; weight: string };
  };
};

const installedFonts = new Set<string>();

function applyTheme(theme?: PanelTheme) {
  if (!theme) return;
  const root = document.documentElement;
  root.style.colorScheme = theme.colorScheme || '';
  for (const [name, color] of Object.entries(theme.colors || {})) {
    if (color) root.style.setProperty('--pp-' + name, color);
  }
  const { size, density, motion, contrast } = theme.appearance || {};
  for (const [name, value] of Object.entries({
    colorScheme: theme.colorScheme,
    uiSize: size,
    density,
    motion,
    contrast,
  })) {
    if (value) root.dataset[name] = value;
    else delete root.dataset[name];
  }
  root.style.setProperty('--pp-font', theme.font?.family || '');
  const face = theme.font?.face;
  if (face && !installedFonts.has(face.name)) {
    const bytes = Uint8Array.from(atob(face.source.split(',')[1]!), (char) =>
      char.charCodeAt(0),
    );
    document.fonts.add(
      new FontFace(face.name, bytes, { weight: face.weight, display: 'swap' }),
    );
    installedFonts.add(face.name);
  }
}

function onPanelMessage(handler?: (message: Record<string, any>) => void) {
  function receive({ source, data }: MessageEvent) {
    if (source !== window.parent || data?.protocol !== 2) return;
    if (data.type === 'init' || data.type === 'theme') applyTheme(data.theme);
    if ((data.type === 'init' || data.type === 'locale') && data.locale)
      document.documentElement.lang = data.locale;
    handler?.(data);
  }
  window.addEventListener('message', receive);
  return () => window.removeEventListener('message', receive);
}

/** One locale implementation for Vue and plain JavaScript plugin panels. */
function usePluginI18n() {
  const { locale, t, rt, setLocaleMessage } = createI18n({
    legacy: false,
    locale: 'en',
    fallbackLocale: 'en',
    missingWarn: false,
    fallbackWarn: false,
  }).global;
  const stop = onPanelMessage((message) => {
    if (message.type !== 'init' && message.type !== 'locale') return;
    for (const [language, messages] of Object.entries(
      message.translations ?? {},
    )) {
      setLocaleMessage(language, messages as Record<string, string>);
    }
    if (message.locale) locale.value = message.locale;
  });
  if (Vue.getCurrentInstance()) Vue.onBeforeUnmount(stop);
  return { locale, t, rt, stop };
}

function sendPanelMessage(type: string, payload: Record<string, unknown> = {}) {
  window.parent.postMessage({ ...payload, protocol: 2, type }, '*');
}

/** Correlate source actions with host replies and keep the live snapshot separate. */
function useSourcePanel(titleKey = 'title') {
  const { locale, t } = usePluginI18n();
  const panel = Vue.reactive({
    locale,
    t,
    options: {} as Record<string, any>,
    ports: {} as Record<string, any>,
    ready: false,
    available: true,
    busy: false,
    error: '',
    sourceError: '',
    completed: false,
    get disabled() {
      return !this.ready || this.busy;
    },
    run,
    dismissError() {
      panel.error = '';
      panel.sourceError = '';
    },
  });
  let sequence = 0;
  let pending:
    | {
        id: number;
        timer: ReturnType<typeof setTimeout>;
        resolve: (value: any) => void;
        reject: (error: Error) => void;
      }
    | undefined;
  const stop = onPanelMessage((message) => {
    if (message.type === 'init' || message.type === 'locale') {
      document.title = t(titleKey);
      if (message.type === 'init') {
        panel.options = message.options || {};
        panel.ready = true;
      }
    } else if (message.type === 'state') {
      panel.ports = message.state?.ports || {};
      panel.available = message.state?.available !== false;
      panel.sourceError = message.state?.error || '';
    } else if (
      pending &&
      message.id === pending.id &&
      ['actionResult', 'error'].includes(message.type)
    ) {
      const request = pending;
      pending = undefined;
      clearTimeout(request.timer);
      if (message.type === 'error')
        request.reject(new Error(message.message || t('operationFailed')));
      else request.resolve(message.result);
    }
  });
  async function run(action: string, parameters: Record<string, unknown> = {}) {
    if (panel.disabled) return;
    panel.busy = true;
    panel.error = '';
    panel.completed = false;
    try {
      const result = await new Promise<any>((resolve, reject) => {
        const id = ++sequence;
        const timer = setTimeout(() => {
          pending = undefined;
          reject(new Error(t('operationFailed')));
        }, 75_000);
        pending = { id, timer, resolve, reject };
        sendPanelMessage('action', { id, action, parameters });
      });
      panel.completed = true;
      return result;
    } catch (failure) {
      panel.error =
        failure instanceof Error ? failure.message : t('operationFailed');
    } finally {
      if (pending) {
        clearTimeout(pending.timer);
        pending = undefined;
      }
      panel.busy = false;
    }
  }
  Vue.onBeforeUnmount(() => {
    stop();
    if (pending) {
      clearTimeout(pending.timer);
      pending.reject(new Error(t('operationFailed')));
      pending = undefined;
    }
  });
  return panel;
}

export { Vue, onPanelMessage, sendPanelMessage, usePluginI18n, useSourcePanel };

export { default as AppAccordion } from '../components/ui/AppAccordion.vue';
export { default as AppButton } from '../components/ui/AppButton.vue';
export { default as AppDrawer } from '../components/ui/AppDrawer.vue';
export { default as AppText } from '../components/ui/AppText.vue';
export { default as AppSelect } from '../components/ui/AppSelect.vue';
export { default as AppRadioGroup } from '../components/ui/AppRadioGroup.vue';
export { default as AppToggle } from '../components/ui/AppToggle.vue';
export { default as AppDialog } from '../components/ui/AppDialog.vue';
export { default as AppTabs } from '../components/ui/AppTabs.vue';
export { default as AppCodeEditor } from '../components/ui/AppCodeEditor.vue';
export { default as AppDataGrid } from '../components/ui/AppDataGrid.vue';
export { default as AppDropzone } from '../components/ui/AppDropzone.vue';
export { default as AppMenu } from '../components/ui/AppMenu.vue';
export { default as AppRangeSlider } from '../components/ui/AppRangeSlider.vue';
export { default as AppAlert } from '../components/ui/AppAlert.vue';
export { default as AppAspectRatio } from '../components/ui/AppAspectRatio.vue';
export { default as AppAvatar } from '../components/ui/AppAvatar.vue';
export { default as AppBadge } from '../components/ui/AppBadge.vue';
export { default as AppBox } from '../components/ui/AppBox.vue';
export { default as AppBreadcrumb } from '../components/ui/AppBreadcrumb.vue';
export { default as AppCard } from '../components/ui/AppCard.vue';
export { default as AppCheckbox } from '../components/ui/AppCheckbox.vue';
export { default as AppCheckboxGroup } from '../components/ui/AppCheckboxGroup.vue';
export { default as AppDivider } from '../components/ui/AppDivider.vue';
export { default as AppEmptyState } from '../components/ui/AppEmptyState.vue';
export { default as AppFileInput } from '../components/ui/AppFileInput.vue';
export { default as AppFlex } from '../components/ui/AppFlex.vue';
export { default as AppForm } from '../components/ui/AppForm.vue';
export { default as AppGrid } from '../components/ui/AppGrid.vue';
export { default as AppIcon } from '../components/ui/AppIcon.vue';
export { default as AppIconButton } from '../components/ui/AppIconButton.vue';
export { default as AppInput } from '../components/ui/AppInput.vue';
export { default as AppLink } from '../components/ui/AppLink.vue';
export { default as AppLoader } from '../components/ui/AppLoader.vue';
export { default as AppList } from '../components/ui/AppList.vue';
export { default as AppMedia } from '../components/ui/AppMedia.vue';
export { default as AppNavbar } from '../components/ui/AppNavbar.vue';
export { default as AppPagination } from '../components/ui/AppPagination.vue';
export { default as AppPopover } from '../components/ui/AppPopover.vue';
export { default as AppProgress } from '../components/ui/AppProgress.vue';
export { default as AppScrollArea } from '../components/ui/AppScrollArea.vue';
export { default as AppShell } from '../components/ui/AppShell.vue';
export { default as AppSidebar } from '../components/ui/AppSidebar.vue';
export { default as AppSkeleton } from '../components/ui/AppSkeleton.vue';
export { default as AppSpacer } from '../components/ui/AppSpacer.vue';
export { default as AppSpinner } from '../components/ui/AppLoader.vue';
export { default as AppStack } from '../components/ui/AppStack.vue';
export { default as AppStat } from '../components/ui/AppStat.vue';
export { default as AppStepper } from '../components/ui/AppStepper.vue';
export { default as AppTable } from '../components/ui/AppTable.vue';
export { default as AppTextarea } from '../components/ui/AppTextarea.vue';
export { default as AppTimeline } from '../components/ui/AppTimeline.vue';
export { default as AppToast } from '../components/ui/AppToast.vue';
export { default as AppTooltip } from '../components/ui/AppTooltip.vue';
