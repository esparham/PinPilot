import * as Vue from 'vue'
import AppAccordion from '../components/AppAccordion.vue'
import AppButton from '../components/AppButton.vue'
import AppDrawer from '../components/AppDrawer.vue'
import AppText from '../components/AppText.vue'
import AppSelect from '../components/AppSelect.vue'
import AppRadioGroup from '../components/AppRadioGroup.vue'
import './theme.css'
import '../assets/css/controls.css'

type PanelTheme = {
  colorScheme?: string
  colors?: Record<string, string>
  appearance?: { size?: string; density?: string; motion?: string; contrast?: string }
  font?: { family: string; face?: { name: string; source: string; weight: string } }
}

const installedFonts = new Set<string>()

function applyTheme(theme?: PanelTheme) {
  if (!theme) return
  const root = document.documentElement
  root.style.colorScheme = theme.colorScheme || ''
  for (const [name, color] of Object.entries(theme.colors || {})) {
    if (color) root.style.setProperty('--pp-' + name, color)
  }
  const { size, density, motion, contrast } = theme.appearance || {}
  for (const [name, value] of Object.entries({ colorScheme: theme.colorScheme, uiSize: size, density, motion, contrast })) {
    if (value) root.dataset[name] = value
    else delete root.dataset[name]
  }
  root.style.setProperty('--pp-font', theme.font?.family || '')
  const face = theme.font?.face
  if (face && !installedFonts.has(face.name)) {
    const bytes = Uint8Array.from(atob(face.source.split(',')[1]!), char => char.charCodeAt(0))
    document.fonts.add(new FontFace(face.name, bytes, { weight: face.weight, display: 'swap' }))
    installedFonts.add(face.name)
  }
}

function onPanelMessage(handler?: (message: Record<string, any>) => void) {
  function receive({ source, data }: MessageEvent) {
    if (source !== window.parent || data?.protocol !== 2) return
    if (data.type === 'init' || data.type === 'theme') applyTheme(data.theme)
    if ((data.type === 'init' || data.type === 'locale') && data.locale) document.documentElement.lang = data.locale
    handler?.(data)
  }
  window.addEventListener('message', receive)
  return () => window.removeEventListener('message', receive)
}

function sendPanelMessage(type: string, payload: Record<string, unknown> = {}) {
  window.parent.postMessage({ ...payload, protocol: 2, type }, '*')
}

export { Vue, AppAccordion, AppButton, AppDrawer, AppRadioGroup, AppSelect, AppText, onPanelMessage, sendPanelMessage }

export { default as AppToggle } from '../components/AppToggle.vue'
export { default as AppDialog } from '../components/AppDialog.vue'
export { default as AppTabs } from '../components/AppTabs.vue'
export { default as AppCodeEditor } from '../components/AppCodeEditor.vue'
export { default as AppDataGrid } from '../components/AppDataGrid.vue'
export { default as AppDropzone } from '../components/AppDropzone.vue'
export { default as AppMenu } from '../components/AppMenu.vue'
export { default as AppRangeSlider } from '../components/AppRangeSlider.vue'
export { default as AppAlert } from '../components/AppAlert.vue'
export { default as AppAspectRatio } from '../components/AppAspectRatio.vue'
export { default as AppAvatar } from '../components/AppAvatar.vue'
export { default as AppBadge } from '../components/AppBadge.vue'
export { default as AppBox } from '../components/AppBox.vue'
export { default as AppBreadcrumb } from '../components/AppBreadcrumb.vue'
export { default as AppCard } from '../components/AppCard.vue'
export { default as AppCheckbox } from '../components/AppCheckbox.vue'
export { default as AppCheckboxGroup } from '../components/AppCheckboxGroup.vue'
export { default as AppDivider } from '../components/AppDivider.vue'
export { default as AppEmptyState } from '../components/AppEmptyState.vue'
export { default as AppFileInput } from '../components/AppFileInput.vue'
export { default as AppFlex } from '../components/AppFlex.vue'
export { default as AppForm } from '../components/AppForm.vue'
export { default as AppGrid } from '../components/AppGrid.vue'
export { default as AppIcon } from '../components/AppIcon.vue'
export { default as AppIconButton } from '../components/AppIconButton.vue'
export { default as AppInput } from '../components/AppInput.vue'
export { default as AppLink } from '../components/AppLink.vue'
export { default as AppLoader } from '../components/AppLoader.vue'
export { default as AppList } from '../components/AppList.vue'
export { default as AppMedia } from '../components/AppMedia.vue'
export { default as AppNavbar } from '../components/AppNavbar.vue'
export { default as AppPagination } from '../components/AppPagination.vue'
export { default as AppPopover } from '../components/AppPopover.vue'
export { default as AppProgress } from '../components/AppProgress.vue'
export { default as AppScrollArea } from '../components/AppScrollArea.vue'
export { default as AppShell } from '../components/AppShell.vue'
export { default as AppSidebar } from '../components/AppSidebar.vue'
export { default as AppSkeleton } from '../components/AppSkeleton.vue'
export { default as AppSpacer } from '../components/AppSpacer.vue'
export { default as AppSpinner } from '../components/AppSpinner.vue'
export { default as AppStack } from '../components/AppStack.vue'
export { default as AppStat } from '../components/AppStat.vue'
export { default as AppStepper } from '../components/AppStepper.vue'
export { default as AppTable } from '../components/AppTable.vue'
export { default as AppTextarea } from '../components/AppTextarea.vue'
export { default as AppTimeline } from '../components/AppTimeline.vue'
export { default as AppToast } from '../components/AppToast.vue'
export { default as AppTooltip } from '../components/AppTooltip.vue'
