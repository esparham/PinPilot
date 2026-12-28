import { localizePluginMetadata } from '../../frontend/app/utils/pinpilot/pluginText'
import catalog from '../.generated/catalog.json'
import hostThemeCSS from '../../frontend/app/assets/css/themes.css?raw'
import { generatedPanel } from './generated'
import { buildPluginPanel } from '../src/pluginPanelBuild'
import { pluginPanelPreview } from '../src/pluginPanelPreview'
const api = (window as any).acquireVsCodeApi()
const root = document.querySelector('#app')!
const isWorkbench = document.body.dataset.pinpilotView === 'workbench'
const settingIds = ['options', 'parameters', 'kind', 'panel', 'locale', 'theme', 'accent', 'mockPins', 'pin', 'direction']
root.innerHTML = `<style>body{font:13px var(--vscode-font-family);color:var(--vscode-foreground);background:var(--vscode-editor-background)}button,input,select,textarea{box-sizing:border-box;width:100%;margin:4px 0;padding:7px;background:var(--vscode-input-background);color:var(--vscode-input-foreground);border:1px solid var(--vscode-panel-border)}button{cursor:pointer}button:disabled{cursor:wait;opacity:.65}[data-state="error"]{color:var(--vscode-errorForeground)}[data-state="connected"]{color:var(--vscode-testing-iconPassed)}#connection-status{overflow-wrap:anywhere;line-height:1.5}iframe{width:100%;height:500px;background:white;border:0}details{margin:12px 0}pre{white-space:pre-wrap}label{display:block;margin-top:8px}[hidden]{display:none!important}.tabs{display:flex;gap:8px;border-bottom:1px solid var(--vscode-panel-border);position:sticky;top:0;background:var(--vscode-editor-background);z-index:1}.tabs button{width:auto;border:0;border-bottom:2px solid transparent}.tabs [aria-selected="true"]{border-bottom-color:var(--vscode-focusBorder)}#directory{overflow-wrap:anywhere;font-size:12px;color:var(--vscode-descriptionForeground)}</style>
<section id="authoring"><details open><summary>Connection</summary><label>PinPilot URL<input id="url" value="http://127.0.0.1:8000"></label><label>Username<input id="user"></label><label>Password<input id="password" type="password"></label><button data-command="connect">Connect</button><p id="connection-status" role="status" aria-live="polite" data-state="idle">Enter your Pi URL and credentials to connect.</p></details><p id="directory">Create or open a plugin folder.</p>
<label>Plugin type<select id="type"><option value="source">Data source</option><option value="hardware">Hardware</option><option value="interface">Hardware interface</option></select></label><label>UI authoring<select id="mode"><option value="vue">Vue</option><option value="html">HTML / CSS / JS</option><option value="generated">App generated</option></select></label><button data-command="new">New plugin</button><button data-command="open">Open plugin</button><button data-command="import">Import ZIP</button><button data-command="copy">Copy or recover plugin</button>
<button data-command="resolve">Resolve dynamic definition</button><button data-command="preview">Live preview</button><button data-command="bindings">Generate Python action bindings</button><button data-command="validate">Validate</button><button data-command="export">Export ZIP</button><button data-command="install">Build and install</button><button data-command="test">Run mock test</button><button data-command="runPluginTests">Run plugin tests</button>
</section><p role="status" id="status"></p><nav class="tabs" role="tablist" aria-label="PinPilot tools"><button id="tab-preview" role="tab" aria-selected="true" aria-controls="pane-preview" data-tab="preview">Live preview</button><button id="tab-components" role="tab" aria-selected="false" aria-controls="pane-components" data-tab="components" tabindex="-1">Components</button><button id="tab-hardware" role="tab" aria-selected="false" aria-controls="pane-hardware" data-tab="hardware" tabindex="-1">Hardware</button></nav><section id="pane-preview" role="tabpanel" aria-labelledby="tab-preview"><p id="preview-empty">Create or open a plugin to start live preview.</p><details><summary>Preview settings</summary><label>Options JSON<textarea id="options">{}</textarea></label><label>Device kind<select id="kind"></select></label><label>Panel<select id="panel"><option>setup</option></select></label><label>Language<select id="locale"><option value="en">en</option></select></label><label>Theme<select id="theme"><option>emerald</option><option>daylight</option><option>ocean</option><option>dusk</option></select></label><label>Accent<select id="accent"><option value="">Theme default</option><option value="#6ee7b7">Green</option><option value="#7dbeff">Blue</option><option value="#c6a6ff">Violet</option><option value="#fba0cc">Pink</option><option value="#fcc46a">Amber</option></select></label>
</details><iframe title="Plugin preview" sandbox="allow-scripts" id="frame"></iframe></section><section id="pane-hardware" role="tabpanel" aria-labelledby="tab-hardware" hidden><label>Mock BCM pins<input id="mockPins" placeholder="17,27"></label><label>Action parameters JSON<textarea id="parameters">{}</textarea></label><button data-command="devices">Select active device</button><button data-command="action">Run active device action</button><label>BCM pin<input id="pin" type="number" value="17"></label><label>Direction<select id="direction"><option>input</option><option>output</option></select></label><button data-command="claim">Claim unused pin</button><button data-command="read">Read pin</button><button data-command="toggle">Toggle output</button><button data-command="pulse">Pulse for 250 ms</button><button data-command="release">Release pin</button></section>
<section id="pane-components" role="tabpanel" aria-labelledby="tab-components" hidden><p id="catalog-status" role="status"></p><select id="component" aria-label="Component"></select><pre id="catalog"></pre></section>`
document.getElementById('authoring')!.hidden = isWorkbench
const tabs = [...document.querySelectorAll<HTMLButtonElement>('[data-tab]')]
function selectTab(selected: HTMLButtonElement) {
  for (const tab of tabs) {
    const active = tab === selected
    tab.setAttribute('aria-selected', String(active))
    tab.tabIndex = active ? 0 : -1
    document.getElementById('pane-' + tab.dataset.tab)!.hidden = !active
  }
}
for (const tab of tabs) {
  tab.addEventListener('click', () => selectTab(tab))
  tab.addEventListener('keydown', event => {
    const index = tabs.indexOf(tab)
    const next = event.key === 'ArrowRight' ? tabs[(index + 1) % tabs.length]
      : event.key === 'ArrowLeft' ? tabs[(index + tabs.length - 1) % tabs.length]
      : event.key === 'Home' ? tabs[0] : event.key === 'End' ? tabs[tabs.length - 1] : undefined
    if (next) { event.preventDefault(); selectTab(next); next.focus() }
  })
}
if (!isWorkbench) {
  document.querySelector<HTMLElement>('.tabs')!.hidden = true
  for (const tab of tabs) document.getElementById('pane-' + tab.dataset.tab)!.hidden = true
}
const value = (id: string) => (document.getElementById(id) as HTMLInputElement).value
const status = (text: string) => document.querySelector('#status')!.textContent = text
let connectionEdited = false
function connection(state: string, message: string) {
  const feedback = document.getElementById('connection-status')!
  feedback.dataset.state = state
  feedback.textContent = message
  const button = document.querySelector<HTMLButtonElement>('[data-command="connect"]')!
  button.disabled = state === 'connecting'
  button.textContent = state === 'connecting' ? 'Connecting…' : state === 'connected' ? 'Reconnect' : 'Connect'
}
const componentSelect = document.getElementById('component') as HTMLSelectElement
componentSelect.replaceChildren(new Option('SDK reference', ''), ...catalog.components.map(component => new Option(component.name, component.name)))
componentSelect.value = 'AppButton'
function showComponent() {
  const component = catalog.components.find(component => component.name === componentSelect.value)
  document.getElementById('catalog')!.textContent = component
    ? `${component.name}\n\nUsage\n${component.example}\n\nProps, events, slots, and implementation\n${component.source}`
    : catalog.reference
}
componentSelect.addEventListener('change', showComponent)
document.getElementById('catalog-status')!.textContent = `${catalog.components.length} bundled components available`
showComponent()

let files: any = {}, manifest: any, sdk = '', css = '', formatter = '', generation = 0, directory = ''
const frame = document.querySelector('iframe')!
const tokens = document.createElement('div')
tokens.id = 'theme-tokens'
tokens.style.display = 'none'
document.body.append(tokens)
const themeStyle = document.createElement('style')
themeStyle.textContent = hostThemeCSS.replaceAll(':root', '#theme-tokens')
document.head.append(themeStyle)
function theme() {
  tokens.dataset.theme = value('theme')
  const style = getComputedStyle(tokens)
  const token = (name: string) => style.getPropertyValue(name).trim()
  return { colorScheme: value('theme') === 'daylight' ? 'light' : 'dark', colors: {
    canvas: token('--theme-canvas'), panel: token('--theme-panel'), dialog: token('--color-dialog') || token('--theme-panel'), control: token('--theme-control'), input: token('--color-input') || token('--theme-control'), text: token('--theme-page-ink'), mutedText: token('--label-ink'), accent: value('accent') || `rgb(${token('--accent-rgb')})`, accentText: token('--primary-ink'),
  } }
}
function translations() {
  return Object.fromEntries(Object.entries(files).flatMap(([path, content]) => {
    const match = /^locales\/([^/]+)\.json$/.exec(path)
    return match && typeof content === 'string' ? [[match[1], JSON.parse(content)]] : []
  }))
}
function localizedDevice(device: any) {
  const locale = value('locale')
  const messages = translations()
  const localized = localizePluginMetadata(device, locale, messages)
  if (typeof localized.name === 'string') {
    const name = localized.name
    localized.name = messages[locale]?.[name] ?? messages[locale.split('-')[0]]?.[name] ?? messages.en?.[name] ?? name
  }
  return localized
}
function updateDeviceKinds() {
  const select = document.getElementById('kind') as HTMLSelectElement
  const previous = select.value
  select.replaceChildren(...manifest.devices.map((device: any) => new Option(localizedDevice(device).name, device.kind)))
  if (manifest.devices.some((device: any) => device.kind === previous)) select.value = previous
}
function initialize() {
  try {
    frame.contentWindow?.postMessage({ protocol: 2, type: 'init', kind: value('kind'),
    options: JSON.parse(value('options')), locale: value('locale'), theme: theme(), translations: translations() }, '*')
  } catch (error) { status(String(error)) }
}
frame.onload = initialize
async function render() {
  if (!isWorkbench || !manifest || !sdk) return
  document.getElementById('preview-empty')!.hidden = true
  const version = ++generation
  try {
    updateDeviceKinds()
    const device: any = localizedDevice(manifest.devices.find((d: any) => d.kind === value('kind')) || manifest.devices[0])
    const panelSelect = document.getElementById('panel') as HTMLSelectElement
    const modes = device.category === 'source' ? ['setup', 'source'] : ['setup', 'live']
    const previousPanel = panelSelect.value
    panelSelect.replaceChildren(...modes.map(mode => new Option(mode, mode)))
    panelSelect.value = modes.includes(previousPanel) ? previousPanel : 'setup'
    const panel = device.panels?.[panelSelect.value]
    let html: string
    if (panel) {
      const name = 'web/' + panel
      if (typeof files[name] !== 'string') throw new Error(`Missing preview panel ${name}`)
      const compiled = await buildPluginPanel(name, files)
      if (version !== generation) return
      files = { ...files, ...compiled }
      html = pluginPanelPreview(files[name], name, files, 'https://sdk.invalid')
      html = html.replace(/<meta[^>]*http-equiv="Content-Security-Policy"[^>]*>/i, '')
      html = html.replaceAll(/(?:https:\/\/sdk.invalid)?\/plugin-ui\/v1\/sdk.js/g, 'data:text/javascript;base64,' + sdk).replaceAll(/(?:https:\/\/sdk.invalid)?\/plugin-ui\/v1\/sdk.css/g, 'data:text/css;base64,' + css)
    } else {
      html = `<link rel="stylesheet" href="data:text/css;base64,${css}"><script src="data:text/javascript;base64,${sdk}"></script><main id="generated"></main><script>(${generatedPanel.toString()})(${JSON.stringify(device).replaceAll('<', '\\u003c')},${JSON.stringify(value('panel'))})</script>`
    }
    // Provide the lazy formatter without a server URL in the offline, sandboxed preview.
    html = html.replace(/<script\b/i, `<script data-pinpilot-formatter="data:text/javascript;base64,${formatter}"`)
    frame.srcdoc = html
    status('Preview updated')
  } catch (error) { status(String(error)) }
}
document.querySelectorAll('[data-command]').forEach(button => button.addEventListener('click', async () => {
  try {
    if ((button as HTMLElement).dataset.command === 'connect') connection('connecting', `Connecting to ${value('url')}…`)
    if (['validate','install','export'].includes((button as HTMLElement).dataset.command!)) {
      for (const device of manifest?.devices || []) for (const panel of Object.values(device.panels || {})) {
        Object.assign(files, await buildPluginPanel('web/' + panel, files))
      }
    }
    api.postMessage({ command: (button as HTMLElement).dataset.command, url: value('url'), username: value('user'), password: value('password'), type: value('type'), mode: value('mode'), options: value('options'), parameters: value('parameters'), kind: value('kind'), pin: Number(value('pin')), direction: value('direction'), files })
  } catch (error) { status(String(error)) }
}))
for (const id of ['url', 'user', 'password']) document.getElementById(id)!.addEventListener('input', () => {
  connectionEdited = true
  api.postMessage({ command: 'saveConnection', url: value('url'), username: value('user'), password: value('password') })
})
for (const id of settingIds) document.getElementById(id)!.addEventListener('change', () => {
  const settings = Object.fromEntries(settingIds.map(id => [id, value(id)]))
  api.postMessage({ command: 'settings', settings })
  void render()
})
window.addEventListener('message', async event => {
  if (event.source === frame.contentWindow) {
    if (event.data.protocol !== 2) return
    if (event.data.type === 'draft') {
      (document.getElementById('options') as HTMLTextAreaElement).value = JSON.stringify(event.data.options, null, 2)
      api.postMessage({ command: 'settings', settings: Object.fromEntries(settingIds.map(id => [id, value(id)])) })
    }
    if (event.data.type === 'preview') api.postMessage({ command: 'panelPreview', kind: value('kind'), options: value('options'), id: event.data.id })
    if (event.data.type === 'editJson') api.postMessage({ command: 'editJson', value: event.data.value, title: event.data.title, id: event.data.id })
    if (event.data.type === 'action') api.postMessage({ command: 'panelAction', action: event.data.action, parameters: event.data.parameters, id: event.data.id, options: value('options'), kind: value('kind'), pins: value('mockPins') })
    return
  }
  const message = event.data
  if (message.url && !connectionEdited) (document.getElementById('url') as HTMLInputElement).value = message.url
  if (message.credentials && !connectionEdited) {
    if (message.credentials.url) (document.getElementById('url') as HTMLInputElement).value = message.credentials.url
    const user = document.getElementById('user') as HTMLInputElement
    const password = document.getElementById('password') as HTMLInputElement
    user.value = message.credentials.username
    password.value = message.credentials.password
    if (message.credentials.url) connection('idle', 'Saved connection settings restored. Connect to verify the backend.')
  }
  if (message.status) status(message.status)
  if (message.connection) connection(message.connection.state, message.connection.message)
  if (message.reply) frame.contentWindow?.postMessage(message.reply, '*')
  if (message.sdk) { sdk = message.sdk; css = message.css; formatter = message.formatter }
  if (message.directory) {
    if (directory !== message.directory) {
      directory = message.directory
      const options = document.getElementById('options') as HTMLTextAreaElement
      const parameters = document.getElementById('parameters') as HTMLTextAreaElement
      options.value = '{}'
      parameters.value = '{}'
    }
    document.getElementById('directory')!.textContent = message.directory
  }
  if (message.definition && manifest) {
    const device = manifest.devices.find((device: any) => device.kind === value('kind'))
    if (device) Object.assign(device, { options: message.definition.options_schema, actions: message.definition.actions, outputs: message.definition.outputs, hardware_interface: message.definition.hardware_interface })
    await render()
  }
  if (message.files) {
    try {
      manifest = JSON.parse(message.files['plugin.json'])
      if (!Array.isArray(manifest.devices) || !manifest.devices.length) throw new Error('Declare a device in plugin.json to preview it')
      files = message.files
      const select = document.getElementById('locale') as HTMLSelectElement
      const previous = select.value
      const languages = [...new Set(['en', ...Object.keys(translations())])]
      select.replaceChildren(...languages.map(language => new Option(language, language)))
      select.value = languages.includes(previous) ? previous : 'en'
      updateDeviceKinds()
    } catch (error) { status(String(error)); return }
  }
  let settingsChanged = false
  if (message.settings) {
    for (const id of settingIds) {
      const input = document.getElementById(id) as HTMLInputElement
      if (message.settings[id] !== undefined && input.value !== message.settings[id]) {
        input.value = message.settings[id]
        if (id === 'locale' && !input.value) input.value = 'en'
        settingsChanged = true
      }
    }
  }
  if (message.sdk || message.files || settingsChanged) await render()
})
api.postMessage({ command: 'ready' })
