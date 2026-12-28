import { spawn } from 'node:child_process'
import * as vscode from 'vscode'
import * as fs from 'node:fs/promises'
import * as path from 'node:path'
import { pluginTemplate, pythonBindings, isPythonBindings, updatePythonBindings } from './pluginDevelopment'
import { pluginPanelTemplate } from './pluginPanelTemplate'
import { panelExample } from './panelExample'

type Files = Record<string, string | { base64: string }>
class PluginView implements vscode.WebviewViewProvider, vscode.Disposable {
  private testOutput?: vscode.OutputChannel
  private runningTests = false
  private base = ''
  private cookie = ''
  private directory = ''
  private claim = ''
  private value = false
  private device: any
  private view?: vscode.WebviewView
  private workbench?: vscode.WebviewPanel
  private initialized?: Promise<void>
  private settings: Record<string, string> = {}
  private credentialWrites: Promise<void> = Promise.resolve()
  private watching = false
  private timer?: ReturnType<typeof setTimeout>
  private heartbeat?: ReturnType<typeof setInterval>
  private statePoll?: ReturnType<typeof setInterval>
  constructor(private context: vscode.ExtensionContext) {}
  private send(message: object, target?: vscode.Webview) {
    if (target) {
      void target.postMessage(message)
      return
    }
    void this.view?.webview.postMessage(message)
    void this.workbench?.webview.postMessage(message)
  }
  private initialize() {
    this.initialized ??= (async () => {
      this.base = await this.context.secrets.get('pinpilot.url') || ''
      this.cookie = await this.context.secrets.get('pinpilot.cookie') || ''
      const directory = this.context.globalState.get<string>('pinpilot.pluginDirectory')
      if (directory) {
        try {
          await fs.access(path.join(directory, 'plugin.json'))
          this.directory = directory
          this.watching = true
        } catch {
          await this.context.globalState.update('pinpilot.pluginDirectory', undefined)
        }
      }
      this.context.subscriptions.push(vscode.workspace.onDidChangeTextDocument(event => {
        if (this.watching && event.document.uri.fsPath.startsWith(this.directory + path.sep)) {
          clearTimeout(this.timer)
          this.timer = setTimeout(() => this.load().catch(error => this.send({ status: String(error) })), 250)
        }
      }))
    })()
    return this.initialized
  }
  private saveConnectionFields(fields: { url: string; username: string; password: string }) {
    const saved = JSON.stringify({ url: fields.url, username: fields.username, password: fields.password })
    this.credentialWrites = this.credentialWrites.catch(() => {}).then(() =>
      this.context.secrets.store('pinpilot.connection', saved),
    )
    return this.credentialWrites
  }
  private async request(endpoint: string, method = 'GET', body?: any, timeoutMs = 60000) {
    if (!this.base) throw new Error('Connect to PinPilot first')
    const response = await fetch(this.base + endpoint, { method, signal: AbortSignal.timeout(timeoutMs), headers: { cookie: this.cookie, 'content-type': body instanceof Uint8Array ? 'application/zip' : 'application/json' }, body: body === undefined ? undefined : body instanceof Uint8Array ? new Uint8Array(body).buffer : JSON.stringify(body) })
    if (!response.ok) {
      let detail = response.statusText
      try {
        const payload = await response.json()
        detail = typeof payload.detail === 'string' ? payload.detail
          : Array.isArray(payload.detail) ? payload.detail.map((issue: any) => issue.msg).join('. ')
          : payload.detail?.message || detail
      } catch {
        // A dev proxy or reverse proxy can return an HTML error page.
      }
      throw new Error(`HTTP ${response.status}: ${detail}`)
    }
    return response
  }
  async resolveWebviewView(view: vscode.WebviewView) {
    await this.initialize()
    this.view = view
    view.onDidDispose(() => { this.view = undefined })
    await this.configureWebview(view.webview, 'sidebar')
  }
  private async configureWebview(webview: vscode.Webview, role: 'sidebar' | 'workbench') {
    webview.options = {
      enableScripts: true,
      localResourceRoots: [vscode.Uri.joinPath(this.context.extensionUri, 'media')],
    }
    let html = await fs.readFile(path.join(this.context.extensionPath, 'media/index.html'), 'utf8')
    html = html.replace('<body>', `<body data-pinpilot-view="${role}">`)
    html = html.replace(/(src|href)="\.\/([^\"]+)"/g, (_, attr, name) => `${attr}="${webview.asWebviewUri(vscode.Uri.joinPath(this.context.extensionUri, 'media', name))}"`)
    this.context.subscriptions.push(webview.onDidReceiveMessage(message => this.handle(message, webview).catch(error => {
      this.send({ status: String(error) }, webview)
      if (message.command === 'connect') {
        this.send({ connection: { state: 'error', message: String(error) } }, webview)
      }
      if (['panelAction','panelPreview','editJson'].includes(message.command)) {
        this.send({ reply: { protocol: 2, type: 'error', id: message.id, message: String(error) } }, webview)
      }
    })))
    webview.html = html
  }
  async openWorkbench() {
    await this.initialize()
    if (this.workbench) {
      this.workbench.reveal(undefined, true)
      return
    }
    const panel = vscode.window.createWebviewPanel('pinpilot.workbench', 'PinPilot Preview', {
      viewColumn: vscode.ViewColumn.Beside,
      preserveFocus: true,
    }, { enableScripts: true, retainContextWhenHidden: true })
    this.workbench = panel
    panel.onDidDispose(() => {
      this.workbench = undefined
      clearInterval(this.statePoll)
      void this.release().catch(error => this.send({ status: String(error) }))
    })
    await this.configureWebview(panel.webview, 'workbench')
  }
  private async chooseFolder(defaultDirectory?: string) {
    const selected = await vscode.window.showOpenDialog({ canSelectFolders: true, canSelectFiles: false, canSelectMany: false, defaultUri: defaultDirectory ? vscode.Uri.file(defaultDirectory) : undefined })
    return selected?.[0]?.fsPath
  }
  private async pluginRoot() {
    const starts = [
      ...(vscode.workspace.workspaceFolders || []).map(folder => folder.uri.fsPath),
      ...(this.directory ? [this.directory] : []),
    ]
    for (const start of starts) {
      let directory = start
      while (true) {
        const candidates = [path.join(directory, 'backend', 'plugins')]
        if (path.basename(directory) === 'backend') candidates.push(path.join(directory, 'plugins'))
        if (path.basename(directory) === 'plugins' && path.basename(path.dirname(directory)) === 'backend') candidates.push(directory)
        for (const candidate of candidates) {
          try {
            for (const group of ['data_sources', 'hardware', 'hardware_interfaces']) {
              if (!(await fs.stat(path.join(candidate, group))).isDirectory()) throw new Error('Missing plugin group')
            }
            return candidate
          } catch {
            // Continue toward the workspace's repository root.
          }
        }
        const parent = path.dirname(directory)
        if (parent === directory) break
        directory = parent
      }
    }
  }
  private async metadata(type: string) {
    const name = await vscode.window.showInputBox({
      title: 'New PinPilot plugin · 1 of 7', prompt: 'Plugin name',
      value: type === 'source' ? 'Message source' : type === 'interface' ? 'Hardware interface' : 'GPIO output',
      ignoreFocusOut: true,
      validateInput: value => value.trim() ? undefined : 'Enter a plugin name',
    })
    if (name === undefined) return
    let slug = name.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 70)
    if (!/^[a-z]/.test(slug)) slug = 'plugin-' + slug
    const validateUrl = (value: string) => {
      if (!value) return
      try {
        const url = new URL(value)
        if (value.length <= 2048 && !/[\s\\]/.test(value) && url.protocol === 'https:' && url.hostname && !url.username) return
      } catch {}
      return 'Enter an HTTPS URL or leave this field empty'
    }
    const fields = [
      { key: 'plugin_id', prompt: 'Plugin ID and folder name', value: slug, validateInput: (value: string) => /^[a-z][a-z0-9_.-]{0,79}$/.test(value) ? undefined : 'Use a letter followed by up to 79 lowercase letters, digits, dots, underscores or hyphens' },
      { key: 'version', prompt: 'Version', value: '1.0.0', validateInput: (value: string) => value.trim() ? undefined : 'Enter a version' },
      { key: 'requires_pinpilot', prompt: 'Required PinPilot host version (optional PEP 440 specifier, e.g. >=0.2.0,<1.0)', value: '' },
      { key: 'author', prompt: 'Author (optional)', value: '', validateInput: (value: string) => value.length <= 120 ? undefined : 'Use up to 120 characters' },
      { key: 'author_url', prompt: 'Author or project website (optional, HTTPS)', value: '', validateInput: validateUrl },
      { key: 'repository_url', prompt: 'GitHub or repository URL (optional, HTTPS)', value: '', validateInput: validateUrl },
    ]
    const metadata: Record<string, string> = { name: name.trim() }
    for (const [index, field] of fields.entries()) {
      const value = await vscode.window.showInputBox({ ...field, title: `New PinPilot plugin · ${index + 2} of 7`, ignoreFocusOut: true })
      if (value === undefined) return
      const trimmed = value.trim()
      if (field.key !== 'requires_pinpilot' || trimmed) metadata[field.key] = trimmed
    }
    return metadata
  }
  private async files() {
    if (!this.directory) throw new Error('Open a plugin folder first')
    const files: Files = {}
    const isTestFile = (name: string) => name === 'tests' || name.startsWith('tests/') || name === 'requirements-test.txt'
    const visit = async (directory: string, prefix = '') => {
      for (const entry of await fs.readdir(directory, { withFileTypes: true })) {
        if (entry.name.startsWith('.') || ['node_modules','__pycache__','out'].includes(entry.name)) continue
        const name = path.posix.join(prefix, entry.name)
        if (isTestFile(name)) continue
        if (entry.isDirectory()) await visit(path.join(directory, entry.name), name)
        else if (entry.isFile()) {
          const bytes = await fs.readFile(path.join(directory, entry.name))
          const text = bytes.toString('utf8')
          files[name] = Buffer.from(text).equals(bytes) ? text : { base64: bytes.toString('base64') }
        }
      }
    }
    await visit(this.directory)
    for (const document of vscode.workspace.textDocuments) {
      if (document.uri.scheme === 'file' && document.uri.fsPath.startsWith(this.directory + path.sep)) {
        const name = path.relative(this.directory, document.uri.fsPath).split(path.sep).join('/')
        if (!isTestFile(name)) files[name] = document.getText()
      }
    }
    return files
  }
  private async load() {
    this.send({ files: await this.files(), directory: this.directory, settings: this.settings })
  }
  private async selectDirectory(directory: string) {
    this.directory = directory
    this.settings = {}
    this.watching = true
    await this.context.globalState.update('pinpilot.pluginDirectory', directory)
    await this.openWorkbench()
    await this.load()
  }
  private async saveDraft(files: Files) {
    const manifest = JSON.parse(files['plugin.json'] as string)
    const root = await this.pluginRoot()
    const group = manifest.devices.some((device: any) => device.hardware_interface) ? 'hardware_interfaces'
      : manifest.devices.every((device: any) => device.category === 'source') ? 'data_sources' : 'hardware'
    const directory = root ? path.join(root, group) : await this.chooseFolder()
    if (!directory) return
    if (!/^[a-z][a-z0-9_.-]{0,79}$/.test(manifest.plugin_id)) throw new Error('Invalid plugin ID')
    const target = path.join(directory, manifest.plugin_id)
    await fs.mkdir(target)
    for (const [name, content] of Object.entries(files)) {
      if (path.isAbsolute(name) || name.split(/[\\/]/).some(part => part === '..')) throw new Error('Invalid plugin path')
      const file = path.join(target, name)
      await fs.mkdir(path.dirname(file), { recursive: true })
      await fs.writeFile(file, typeof content === 'string' ? content : Buffer.from(content.base64, 'base64'))
    }
    await this.selectDirectory(target)
    await vscode.commands.executeCommand('vscode.open', vscode.Uri.file(path.join(target, 'plugin.json')))
  }
  private async handle(m: any, source?: vscode.Webview) {
    if (m.command === 'runPluginTests') {
      await this.runPluginTests()
      return
    }
    if (m.command === 'ready') {
      const media = path.join(this.context.extensionPath, 'media/sdk')
      let credentials
      if (source !== this.workbench?.webview) {
        await this.credentialWrites
        credentials = { url: this.base, username: '', password: '' }
        const saved = await this.context.secrets.get('pinpilot.connection')
        if (saved) {
          try { credentials = JSON.parse(saved) } catch {}
        }
      }
      this.send({
        credentials,
        url: this.base,
        directory: this.directory,
        settings: this.settings,
        files: this.directory ? await this.files() : undefined,
        formatter: (await fs.readFile(path.join(media, 'formatter.js'))).toString('base64'),
        sdk: (await fs.readFile(path.join(media, 'sdk.js'))).toString('base64'),
        css: (await fs.readFile(path.join(media, 'sdk.css'))).toString('base64'),
      }, source)
      return
    }
    if (m.command === 'saveConnection') {
      if (source === this.view?.webview) await this.saveConnectionFields(m)
      return
    }
    if (m.command === 'settings') {
      this.settings = m.settings
      for (const webview of [this.view?.webview, this.workbench?.webview]) {
        if (webview && webview !== source) this.send({ settings: this.settings }, webview)
      }
      return
    }
    if (m.command === 'connect') {
      this.send({ connection: { state: 'connecting', message: `Connecting to ${m.url}…` } })
      try {
        const url = new URL(m.url)
        if (!['http:', 'https:'].includes(url.protocol)) throw new Error('Use an HTTP or HTTPS PinPilot URL')
        await this.release()
        clearInterval(this.statePoll)
        this.device = undefined
        this.base = url.href.replace(/\/$/, '')
        this.cookie = ''
        await this.saveConnectionFields(m)
        await this.context.secrets.store('pinpilot.url', this.base)
        await this.context.secrets.store('pinpilot.cookie', '')
        const response = await this.request('/api/auth/login', 'POST', {
          username: m.username, password: m.password,
        }, 15000)
        // PinPilot returns one session cookie. This also supports VS Code hosts
        // whose Headers implementation predates getSetCookie().
        this.cookie = (response.headers.get('set-cookie') || '').split(';', 1)[0]
        if (!this.cookie) throw new Error('PinPilot returned no session cookie. Check the backend URL or the Nuxt /api proxy.')
        const boardResponse = await this.request('/api/board', 'GET', undefined, 15000)
        if (!boardResponse.headers.get('content-type')?.includes('application/json')) {
          throw new Error('The URL returned a web page instead of the PinPilot API. Check the backend URL or the Nuxt /api proxy.')
        }
        const board = await boardResponse.json()
        await this.context.secrets.store('pinpilot.url', this.base)
        await this.context.secrets.store('pinpilot.cookie', this.cookie)
        this.send({ connection: { state: 'connected', message: `Connected to ${this.base} — ${board.name}, ${board.gpio_mode} GPIO` } })
      } catch (error) {
        const failure = error as Error & { cause?: { code?: string } }
        const message = failure.name === 'TimeoutError'
          ? 'Connection timed out. Check that the Pi address and port are reachable from this VS Code workspace.'
          : failure.message === 'fetch failed'
            ? `Cannot reach ${this.base} (${failure.cause?.code || 'network error'}). Check the Pi address, port, and server listen address.`
            : failure.message
        this.cookie = ''
        this.send({ connection: { state: 'error', message } })
      }
      return
    }
    if (m.command === 'open') {
      const root = await this.pluginRoot()
      const group = m.type === 'source' ? 'data_sources' : m.type === 'interface' ? 'hardware_interfaces' : 'hardware'
      const folder = await this.chooseFolder(root ? path.join(root, group) : undefined)
      if (folder) await this.selectDirectory(folder)
      return
    }
    if (m.command === 'new') {
      const metadata = await this.metadata(m.type)
      if (!metadata) return
      const draft = pluginTemplate(m.type !== 'source')
      const manifest = JSON.parse(draft.files['plugin.json'] as string)
      let english = JSON.parse(draft.files['locales/en.json'] as string)
      if (m.type === 'interface') {
        manifest.devices = [{
          kind: `hardware_interface_${draft.id}`, name: 'deviceName', category: 'hardware', direction: 'bus',
          hardware_interface: {
            pin_state: true, layout: 'block',
            pins: [{ id: 'Q0', label: 'endpointQ0', position: 1, role: 'digital_write' }],
            endpoints: [{ id: 'Q0', pin: 'Q0', capabilities: ['digital_write'] }],
          },
        }]
        draft.files['plugin.py'] = `from backend.plugins.sdk import PinStateSnapshot


class Interface:
    def __init__(self):
        self.outputs = {}

    def exchange(self, capability, values):
        if capability != "digital_write":
            raise ValueError("Unsupported capability")
        self.outputs.update(values)
        return self.outputs

    def read_pin_states(self) -> PinStateSnapshot:
        return {"source": "commanded", "pins": {pin: {"level": value} for pin, value in self.outputs.items()}}


def open_device(kind, options, context):
    return Interface()
`
        delete draft.files['requirements.txt']
        english = { endpointQ0: 'Q0' }
      }
      Object.assign(manifest, metadata)
      manifest.devices[0].kind = metadata.plugin_id.replace(/[.-]/g, '_')
      manifest.devices[0].name = 'deviceName'
      english.deviceName = metadata.name
      const repository = await this.pluginRoot()
      if (m.mode !== 'generated') {
        manifest.devices[0].panels = m.type === 'source' ? { source: 'source.html' } : { live: 'live.html' }
        for (const mode of (m.type === 'source' ? ['source'] : ['live']) as ('live' | 'source')[]) {
          const template = pluginPanelTemplate(mode, m.mode === 'vue', mode + '.js')
          const example = panelExample(mode, m.type, metadata.name)
          Object.assign(english, example.translations)
          draft.files[`web/${mode}.html`] = template.html.replace('<main id="panel" style="padding: 1rem"></main>', '<main id="panel" style="padding: 1rem">' + example.html + '</main>')
          draft.files[`web/${mode}.js`] = example.js
          if (m.mode === 'vue') {
            const assets = repository ? `/plugin-ui/v1/panels/${manifest.plugin_id}/` : ''
            draft.files[`web/${mode}.html`] = template.html.replace(mode + '.js', assets + mode + '.panel.js')
            if (repository) {
              draft.files[`web/${mode}.html`] = (draft.files[`web/${mode}.html`] as string).replace('</head>', `  <link rel="stylesheet" href="${assets}${mode}.panel.css">\n</head>`)
            }
            draft.files[`web/${mode}.panel.ts`] = `import Panel from './${mode}.vue'\nconst { Vue } = globalThis.PinPilotUI\nVue.createApp(Panel).mount('#panel')\n`
            draft.files[`web/${mode}.vue`] = example.vue
            delete draft.files[`web/${mode}.js`]
          }
        }
      }
      draft.files['locales/en.json'] = JSON.stringify(english, null, 2) + '\n'
      draft.files['plugin_generated.py'] = pythonBindings(manifest)!
      draft.files['plugin.json'] = JSON.stringify(manifest, null, 2) + '\n'
      await this.saveDraft(draft.files); return
    }
    if (m.command === 'import') {
      const selected = await vscode.window.showOpenDialog({ filters: { 'PinPilot ZIP': ['zip'] }, canSelectMany: false })
      if (selected?.[0]) { const draft = await (await this.request('/api/plugin-development/import', 'POST', await fs.readFile(selected[0].fsPath))).json(); await this.saveDraft(draft.files) }; return
    }
    if (m.command === 'copy') {
      const catalog = await (await this.request('/api/plugins')).json()
      const choices = new Map<string, vscode.QuickPickItem & { id: string }>()
      for (const plugin of catalog.plugins) {
        choices.set(plugin.plugin_id, {
          id: plugin.plugin_id,
          label: plugin.name,
          description: [plugin.plugin_id, plugin.version, plugin.builtin ? 'Bundled' : 'Installed'].join(' · '),
          detail: plugin.requires_pinpilot ? `Requires PinPilot ${plugin.requires_pinpilot}` : undefined,
        })
      }
      for (const issue of catalog.errors ?? []) {
        if (issue.plugin_id && !choices.has(issue.plugin_id)) {
          choices.set(issue.plugin_id, { id: issue.plugin_id, label: issue.plugin_id, description: 'Failed to load', detail: issue.error })
        }
      }
      if (!choices.size) {
        this.send({ status: 'No installed plugin sources are available' })
        return
      }
      const selected = await vscode.window.showQuickPick([...choices.values()], {
        placeHolder: 'Choose a plugin to copy or recover', matchOnDescription: true, matchOnDetail: true,
      })
      if (selected) {
        const draft = await (await this.request(`/api/plugins/${encodeURIComponent(selected.id)}/copy`, 'POST')).json()
        if (draft.originalPluginId) {
          const manifest = JSON.parse(draft.files['plugin.json'])
          if ('bundled_update' in manifest) {
            delete manifest.bundled_update
            draft.files['plugin.json'] = JSON.stringify(manifest, null, 2) + '\n'
          }
        }
        await this.saveDraft(draft.files)
      }
      return
    }
    if (m.command === 'bindings') {
      const files = await this.files()
      const generated = pythonBindings(JSON.parse(files['plugin.json'] as string))
      if (!generated) throw new Error('Fix the manifest action and kind declarations first')
      const current = files['plugin_generated.py']
      if (current !== undefined && !isPythonBindings(current)) throw new Error('plugin_generated.py contains custom code. Choose a different helper filename before generating bindings.')
      const updated = current === undefined ? generated : updatePythonBindings(current as string, generated)
      if (updated === null) throw new Error('The generated ACTIONS table is missing from plugin_generated.py')
      await fs.writeFile(path.join(this.directory, 'plugin_generated.py'), updated)
      this.send({ status: 'Python action bindings updated' })
      return
    }
    if (m.command === 'editJson') {
      if (typeof m.value !== 'string' || m.value.length > 256000) throw new Error('Invalid JSON editor request')
      const document = await vscode.workspace.openTextDocument({ language: 'json', content: m.value })
      await vscode.window.showTextDocument(document)
      const accepted = await vscode.window.showInformationMessage('Apply the JSON currently in this editor to the plugin preview?', 'Apply', 'Cancel')
      const value = document.getText()
      if (accepted === 'Apply') JSON.parse(value)
      this.send({ reply: { protocol: 2, type: 'editJsonResult', id: m.id, accepted: accepted === 'Apply', value } }, source)
      return
    }
    if (m.command === 'panelPreview') {
      const result = await (await this.request('/api/plugin-development/preview', 'POST', { files: await this.files(), kind: m.kind, options: JSON.parse(m.options) })).json()
      this.send({ reply: { protocol: 2, type: 'previewResult', id: m.id, result } }, source)
      return
    }
    if (m.command === 'resolve') {
      const definition = await (await this.request('/api/plugin-development/resolve', 'POST', { files: await this.files(), kind: m.kind, options: JSON.parse(m.options) })).json()
      this.send({ definition, status: 'Resolved plugin definition' })
      return
    }
    if (m.command === 'preview') { await this.openWorkbench(); if (this.directory) await this.load(); return }
    if (['validate','export','install','test'].includes(m.command)) {
      await vscode.workspace.saveAll()
      const files = { ...await this.files(), ...Object.fromEntries(Object.entries(m.files || {}).filter(([name]) => /\.(?:html|panel\.js|panel\.css)$/.test(name))) }
      if (m.command === 'test') {
        const manifest = JSON.parse(files['plugin.json'] as string)
        const device = manifest.devices.find((d: any) => d.kind === m.kind) || manifest.devices[0]
        const selected = await vscode.window.showQuickPick(['open', ...(device.hardware_interface ? ['exchange'] : []), ...(device.actions || []).map((a: any) => a.name)])
        if (!selected) return
        const pins = await vscode.window.showInputBox({ prompt: 'BCM pins for mock test, separated by commas', value: '' })
        const capability = selected === 'exchange' ? await vscode.window.showInputBox({ prompt: 'Interface capability, e.g. digital_write' }) : ''
        const result = await (await this.request('/api/plugin-development/test', 'POST', { capability, files, kind: device.kind, options: JSON.parse(m.options), operation: selected === 'open' ? 'open' : selected === 'exchange' ? 'exchange' : 'action', action: selected, parameters: JSON.parse(m.parameters), pins: pins ? pins.split(',').map(Number) : [] })).json()
        this.send({ status: JSON.stringify(result, null, 2) }); return
      }
      if (m.command === 'validate') { await this.request('/api/plugin-development/validate', 'POST', { files }); this.send({ status: 'Validated' }); return }
      if (m.command === 'install' && JSON.parse(files['plugin.json'] as string).bundled_update === true) {
        throw new Error('Bundled updates are installed through the PinPilot Marketplace. Use Export ZIP to build the package.')
      }
      const archive = Buffer.from(await (await this.request('/api/plugin-development/export', 'POST', { files })).arrayBuffer())
      if (m.command === 'install') { await this.request('/api/plugin-packages', 'POST', archive); this.send({ status: 'Installed' }) }
      else { const destination = await vscode.window.showSaveDialog({ filters: { 'PinPilot ZIP': ['zip'] } }); if (destination) await fs.writeFile(destination.fsPath, archive) }; return
    }
    if (m.command === 'devices') {
      const devices = await (await this.request('/api/devices')).json()
      const selected: any = await vscode.window.showQuickPick(devices.map((d: any) => ({ label: d.name, device: d })))
      clearInterval(this.statePoll)
      this.device = selected?.device
      if (this.device) this.statePoll = setInterval(async () => {
        try {
          const devices = await (await this.request('/api/devices')).json()
          const state = devices.find((device: any) => device.id === this.device.id)
          if (state) this.send({ reply: { protocol: 2, type: 'state', state } })
        } catch (error) { this.send({ status: String(error) }) }
      }, 1000)
      this.send({ status: this.device ? `Selected ${this.device.name}` : 'No device selected' }); return
    }
    if (m.command === 'action' || m.command === 'panelAction') {
      if (!this.device && m.command === 'panelAction') {
        const result = await (await this.request('/api/plugin-development/test', 'POST', { files: await this.files(), kind: m.kind, options: JSON.parse(m.options), operation: 'action', action: m.action, parameters: m.parameters, pins: String(m.pins || '').split(',').filter(Boolean).map(Number) })).json()
        this.send({ reply: { protocol: 2, type: 'actionResult', id: m.id, result: result.result } }, source)
        return
      }
      if (!this.device) throw new Error('Select an active device first')
      const action = m.action || await vscode.window.showInputBox({ prompt: 'Action name' })
      if (!action) return
      const result = await (await this.request(`/api/devices/${this.device.id}/actions`, 'POST', { action, parameters: typeof m.parameters === 'string' ? JSON.parse(m.parameters) : m.parameters || {} })).json()
      this.send({ status: JSON.stringify(result), reply: { protocol: 2, type: 'actionResult', id: m.id, result: result.action_result } }, source); return
    }
    if (m.command === 'claim') {
      await this.release()
      const result = await (await this.request('/api/developer/gpio/claim', 'POST', { pin: m.pin, direction: m.direction })).json()
      this.claim = result.id; this.value = result.value
      this.heartbeat = setInterval(() => { if (this.claim) void this.request(`/api/developer/gpio/${this.claim}`).catch(() => this.release()) }, 10000)
      this.send({ status: `Claimed BCM ${m.pin} (${result.gpio_mode})` }); return
    }
    if (m.command === 'release') { await this.release(); this.send({ status: 'Released' }); return }
    if (['read','toggle','pulse'].includes(m.command)) {
      if (!this.claim) throw new Error('Claim a pin first')
      if (m.command === 'read') this.send({ status: await (await this.request(`/api/developer/gpio/${this.claim}`)).text() })
      else { const state = await (await this.request(`/api/developer/gpio/${this.claim}`)).json(); this.value = m.command === 'pulse' ? true : !state.value; this.send({ status: await (await this.request(`/api/developer/gpio/${this.claim}`, 'PUT', { value: this.value, pulse_ms: m.command === 'pulse' ? 250 : 0 })).text() }) }; return
    }
  }
  private async pluginTestTarget(selected: string) {
    const folders = vscode.workspace.workspaceFolders ?? []
    const contains = (root: string) => {
      const relative = path.relative(root, selected)
      return relative !== '..' && !relative.startsWith('..' + path.sep) && !path.isAbsolute(relative)
    }
    const workspace = folders.filter(folder => contains(folder.uri.fsPath))
      .sort((a, b) => b.uri.fsPath.length - a.uri.fsPath.length)[0]
    if (!workspace) throw new Error('Open the plugin source repository as a VS Code workspace.')

    const stat = (file: string) => fs.stat(file).catch(() => undefined)
    const hasRunner = async (directory: string) => (await stat(path.join(directory, 'tests', '__main__.py')))?.isFile()
    const name = path.basename(selected)
    const root = workspace.uri.fsPath
    const standalone = selected === root ? selected : path.dirname(selected)
    const hasOwnTests = (await stat(path.join(selected, 'tests')))?.isDirectory()
    for (let cwd = standalone; ; cwd = path.dirname(cwd)) {
      if (await hasRunner(cwd)) {
        if (hasOwnTests && cwd !== selected) return { workspace, cwd, args: ['-m', 'tests', name] }
        if (cwd === standalone) return { workspace, cwd, args: ['-m', 'tests'] }
      }
      if (!path.relative(root, cwd)) break
    }

    const category = path.dirname(selected)
    const plugins = path.dirname(category)
    const backend = path.dirname(plugins)
    if (path.basename(backend) === 'backend' && path.basename(plugins) === 'plugins') {
      for (const testWorkspace of folders) {
        const cwd = testWorkspace.uri.fsPath
        const suite = path.join(cwd, 'bundled', path.basename(category), name, 'tests')
        if (await hasRunner(cwd) && (await stat(suite))?.isDirectory()) {
          return { workspace: testWorkspace, cwd, args: ['-m', 'tests', name], host: path.dirname(backend) }
        }
      }
      throw new Error('Add the PinPilot-Plugins repository to this workspace to run the bundled plugin suite.')
    }
    throw new Error('No test suite for this plugin. Open the source repository and add a sibling tests/ directory with tests/__main__.py from the PinPilot plugin starter.')
  }
  async runPluginTests() {
    const report = (message: string, success = false) => {
      this.send({ status: message })
      if (success) void vscode.window.showInformationMessage(message)
      else void vscode.window.showErrorMessage(message)
    }
    if (!vscode.workspace.isTrusted) {
      report('Trust this workspace before running plugin tests.')
      return
    }
    if (this.runningTests) {
      this.testOutput?.show(true)
      return
    }
    this.runningTests = true
    try {
      await this.initialize()
      if (!this.directory) throw new Error('Open a plugin folder in the PinPilot development view first.')
      const { workspace, cwd, args, host } = await this.pluginTestTarget(this.directory)
      if (!await vscode.workspace.saveAll()) throw new Error('Save your changes before running plugin tests.')
      const venv = process.platform === 'win32' ? path.join(cwd, '.venv', 'Scripts', 'python.exe')
        : path.join(cwd, '.venv', 'bin', 'python')
      const python = vscode.workspace.getConfiguration('pinpilot', workspace.uri).get<string>('testPython')
        || ((await fs.stat(venv).catch(() => undefined))?.isFile() ? venv : process.platform === 'win32' ? 'python' : 'python3')
      const testArgs = args
      const output = this.testOutput ??= vscode.window.createOutputChannel('PinPilot Plugin Tests')
      output.clear()
      output.appendLine(`Running ${python} ${testArgs.join(' ')} in ${cwd}\n`)
      output.show(true)
      this.send({ status: 'Running plugin tests…' })
      let tail = ''
      let missingDependency = false
      const exit = await new Promise<{ code: number | null; signal: NodeJS.Signals | null }>((resolve, reject) => {
        const env = { ...process.env, ...(host ? { PINPILOT_HOST: host } : {}), PYTHONUNBUFFERED: '1' }
        const child = spawn(python, testArgs, { cwd, env })
        for (const stream of [child.stdout, child.stderr]) {
          stream.setEncoding('utf8').on('data', (chunk: string) => {
            output.append(chunk)
            const text = tail + chunk
            missingDependency ||= /(?:ModuleNotFoundError|ImportError|No module named|Executable doesn't exist|Cannot find (?:package|module))/.test(text)
            tail = text.slice(-60)
          })
        }
        child.once('error', reject)
        child.once('close', (code, signal) => resolve({ code, signal }))
      }).catch((error: NodeJS.ErrnoException) => {
        output.appendLine(String(error))
        if (error.code === 'ENOENT') throw new Error('Python could not start. Create the workspace .venv or set PinPilot: Test Python to your interpreter.')
        throw error
      })
      if (exit.code === 0) {
        output.appendLine('\nPlugin tests passed.')
        report('PinPilot plugin tests passed.', true)
      } else {
        const result = exit.signal ? `signal ${exit.signal}` : `exit code ${exit.code}`
        const setup = missingDependency ? ' Install the plugin and test dependencies for the selected Python environment.' : ''
        const message = `PinPilot plugin tests failed (${result}).${setup} See PinPilot Plugin Tests output.`
        output.appendLine(`\n${message}`)
        report(message)
      }
    } catch (error) {
      report(error instanceof Error ? error.message : String(error))
    } finally {
      this.runningTests = false
    }
  }
  private async release() { clearInterval(this.heartbeat); if (this.claim) { const id = this.claim; this.claim = ''; await this.request(`/api/developer/gpio/${id}`, 'DELETE') } }
  dispose() { this.workbench?.dispose(); this.testOutput?.dispose(); clearInterval(this.statePoll); clearTimeout(this.timer); void this.release().catch(() => {}) }
}
export function activate(context: vscode.ExtensionContext) {
  const provider = new PluginView(context)
  context.subscriptions.push(provider, vscode.window.registerWebviewViewProvider('pinpilot.plugins', provider), vscode.commands.registerCommand('pinpilot.newPlugin', () => vscode.commands.executeCommand('pinpilot.plugins.focus')), vscode.commands.registerCommand('pinpilot.preview', () => provider.openWorkbench()))
  context.subscriptions.push(vscode.commands.registerCommand('pinpilot.runPluginTests', () => provider.runPluginTests()))
}
