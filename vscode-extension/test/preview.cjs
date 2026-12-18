const assert = require('node:assert/strict')
const fs = require('node:fs/promises')
const os = require('node:os')
const path = require('node:path')
const Module = require('node:module')
const { test } = require('node:test')

let provider
let documentChanged
const panels = []
const commands = new Map()
const uri = fsPath => ({ fsPath, scheme: 'file' })
const disposable = () => ({ dispose() {} })
function webview() {
  return {
    messages: [],
    html: '',
    asWebviewUri: resource => `https://resources.invalid/${resource.fsPath}`,
    onDidReceiveMessage: () => disposable(),
    postMessage(message) { this.messages.push(message); return Promise.resolve(true) },
  }
}
const vscode = {
  Uri: { file: uri, joinPath: (base, ...parts) => uri(path.join(base.fsPath, ...parts)) },
  ViewColumn: { Beside: -2 },
  workspace: {
    textDocuments: [],
    onDidChangeTextDocument(handler) { documentChanged = handler; return disposable() },
    updateWorkspaceFolders() { throw new Error('Creating a plugin must preserve the workspace roots') },
  },
  window: {
    registerWebviewViewProvider(_, value) { provider = value; return disposable() },
    showInputBox: async options => {
      if (options.prompt === 'Plugin name') return 'Test plugin'
      if (options.prompt === 'Author (optional)') return 'Test author'
      if (options.prompt.startsWith('Author or project')) return 'https://example.com'
      if (options.prompt.startsWith('GitHub')) return 'https://github.com/example/plugin'
      return options.value
    },
    createWebviewPanel(type, title, placement) {
      const panel = { webview: webview(), placement, type, title, disposed: false, reveal() {}, onDidDispose(handler) { this.onDispose = handler }, dispose() { this.disposed = true; this.onDispose?.() } }
      panels.push(panel)
      return panel
    },
  },
  commands: {
    registerCommand(name, handler) { commands.set(name, handler); return disposable() },
    executeCommand: async () => {},
  },
}
const originalLoad = Module._load
Module._load = function(name, ...args) {
  return name === 'vscode' ? vscode : originalLoad.call(this, name, ...args)
}
const extension = require('../out/extension.js')
Module._load = originalLoad

function context(storage) {
  const root = path.resolve(__dirname, '..')
  return {
    subscriptions: [], extensionPath: root, extensionUri: uri(root),
    secrets: { get: async key => storage.get('secret:' + key), store: async (key, value) => storage.set('secret:' + key, value) },
    globalState: { get: key => storage.get(key), update: async (key, value) => storage.set(key, value) },
  }
}
async function sidebar() {
  const view = { webview: webview(), onDidDispose: () => {} }
  await provider.resolveWebviewView(view)
  return view
}

test('new plugins open beside the editor and survive preview and extension restarts', async () => {
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'pinpilot-preview-'))
  const storage = new Map()
  extension.activate(context(storage))
  const view = await sidebar()
  provider.chooseFolder = async () => directory
  try {
    await provider.handle({ command: 'new', type: 'source', mode: 'vue' })
    const panel = panels.at(-1)
    assert.equal(panel.placement.viewColumn, vscode.ViewColumn.Beside)
    assert.match(panel.webview.html, /data-pinpilot-view="workbench"/)
    assert.match(view.webview.html, /data-pinpilot-view="sidebar"/)
    const selected = storage.get('pinpilot.pluginDirectory')
    assert(selected.startsWith(directory + path.sep))
    await provider.handle({ command: 'ready' }, panel.webview)
    const initial = panel.webview.messages.at(-1)
    assert.equal(initial.directory, selected)
    assert(initial.sdk && initial.css && initial.files['web/setup.vue'])
    assert(initial.files['web/setup.html'].includes('src="setup.panel.js"'))
    assert.equal(initial.credentials, undefined)
    const changed = await fs.readFile(path.join(selected, 'web/setup.vue'), 'utf8') + '\n<!-- unsaved change -->'
    vscode.workspace.textDocuments = [{ uri: uri(path.join(selected, 'web/setup.vue')), getText: () => changed }]
    documentChanged({ document: vscode.workspace.textDocuments[0] })
    await new Promise(resolve => setTimeout(resolve, 400))
    assert.equal(panel.webview.messages.at(-1).files['web/setup.vue'], changed)
    assert.equal(view.webview.messages.at(-1).files['web/setup.vue'], changed)
    const before = panel.webview.messages.length
    await provider.handle({ command: 'settings', settings: { theme: 'ocean' } }, panel.webview)
    assert.equal(panel.webview.messages.length, before, 'Settings must not echo into the originating preview')
    assert.equal(view.webview.messages.at(-1).settings.theme, 'ocean')
    panel.dispose()
    await commands.get('pinpilot.preview')()
    assert.notEqual(panels.at(-1), panel)
    await provider.handle({ command: 'ready' }, panels.at(-1).webview)
    assert.equal(panels.at(-1).webview.messages.at(-1).files['web/setup.vue'], changed)
    provider.dispose()
    extension.activate(context(storage))
    await sidebar()
    await commands.get('pinpilot.preview')()
    await provider.handle({ command: 'ready' }, panels.at(-1).webview)
    assert.equal(panels.at(-1).webview.messages.at(-1).directory, selected)
  } finally {
    provider.dispose()
    vscode.workspace.textDocuments = []
    await fs.rm(directory, { recursive: true, force: true })
  }
})


test('creation prompts for metadata and selects each repository plugin group', async () => {
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'pinpilot-repository-'))
  const storage = new Map()
  const groups = { source: 'data_sources', hardware: 'hardware', interface: 'hardware_interfaces' }
  for (const group of Object.values(groups)) await fs.mkdir(path.join(directory, 'backend/plugins', group), { recursive: true })
  vscode.workspace.workspaceFolders = [{ uri: uri(directory) }]
  extension.activate(context(storage))
  await sidebar()
  provider.chooseFolder = async () => { throw new Error('Repository destinations must be selected automatically') }
  try {
    for (const [type, group] of Object.entries(groups)) {
      await provider.handle({ command: 'new', type, mode: 'vue' })
      const target = path.join(directory, 'backend/plugins', group, 'test-plugin')
      assert.equal(storage.get('pinpilot.pluginDirectory'), target)
      const manifest = JSON.parse(await fs.readFile(path.join(target, 'plugin.json'), 'utf8'))
      assert.equal(manifest.name, 'Test plugin')
      assert.equal(manifest.plugin_id, 'test-plugin')
      assert.equal(manifest.version, '1.0.0')
      assert.equal(manifest.author, 'Test author')
      assert.equal(manifest.author_url, 'https://example.com')
      assert.equal(manifest.repository_url, 'https://github.com/example/plugin')
      assert.equal(manifest.devices[0].kind, 'test_plugin')
      assert.equal(manifest.devices[0].name, 'Test plugin')
      assert.match(await fs.readFile(path.join(target, 'web/setup.vue'), 'utf8'), /const label = "Test plugin"/)
      for (const mode of Object.keys(manifest.devices[0].panels)) {
        const html = await fs.readFile(path.join(target, `web/${mode}.html`), 'utf8')
        assert(html.includes(`src="/plugin-ui/v1/panels/test-plugin/${mode}.panel.js"`))
        assert(html.includes(`href="/plugin-ui/v1/panels/test-plugin/${mode}.panel.css"`))
      }
    }
  } finally {
    provider.dispose()
    vscode.workspace.workspaceFolders = []
    await fs.rm(directory, { recursive: true, force: true })
  }
})

test('connection fields survive webview and host reloads without reaching the preview frame', async () => {
  const storage = new Map()
  extension.activate(context(storage))
  let view = await sidebar()
  const credentials = { url: 'http://raspberrypi:3000', username: 'developer', password: 'test-only-password' }
  try {
    await provider.handle({ command: 'saveConnection', ...credentials }, view.webview)
    provider.dispose()
    extension.activate(context(storage))
    view = await sidebar()
    await provider.handle({ command: 'ready' }, view.webview)
    assert.deepEqual(view.webview.messages.at(-1).credentials, credentials)
    await commands.get('pinpilot.preview')()
    const panel = panels.at(-1)
    await provider.handle({ command: 'ready' }, panel.webview)
    assert.equal(panel.webview.messages.at(-1).credentials, undefined)
  } finally { provider.dispose() }
})
