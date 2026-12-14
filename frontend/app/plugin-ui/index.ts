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
