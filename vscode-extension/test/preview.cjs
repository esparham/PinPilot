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
    assert(initial.sdk && initial.css && initial.formatter && initial.files['web/source.vue'])
    assert(initial.files['web/source.html'].includes('src="source.panel.js"'))
    assert.equal(initial.credentials, undefined)
    const changed = await fs.readFile(path.join(selected, 'web/source.vue'), 'utf8') + '\n<!-- unsaved change -->'
    vscode.workspace.textDocuments = [{ uri: uri(path.join(selected, 'web/source.vue')), getText: () => changed }]
    documentChanged({ document: vscode.workspace.textDocuments[0] })
    await new Promise(resolve => setTimeout(resolve, 400))
    assert.equal(panel.webview.messages.at(-1).files['web/source.vue'], changed)
    assert.equal(view.webview.messages.at(-1).files['web/source.vue'], changed)
    const german = JSON.stringify({ deviceName: 'Test-Plugin', readMessage: 'Nachricht lesen' })
    await fs.writeFile(path.join(selected, 'locales/de.json'), german)
    await provider.handle({ command: 'ready' }, panel.webview)
    assert.equal(panel.webview.messages.at(-1).files['locales/de.json'], german)
    const before = panel.webview.messages.length
    await provider.handle({ command: 'settings', settings: { theme: 'ocean', locale: 'de' } }, panel.webview)
    assert.equal(panel.webview.messages.length, before, 'Settings must not echo into the originating preview')
    assert.equal(view.webview.messages.at(-1).settings.theme, 'ocean')
    assert.equal(view.webview.messages.at(-1).settings.locale, 'de')
    panel.dispose()
    await commands.get('pinpilot.preview')()
    assert.notEqual(panels.at(-1), panel)
    await provider.handle({ command: 'ready' }, panels.at(-1).webview)
    assert.equal(panels.at(-1).webview.messages.at(-1).files['web/source.vue'], changed)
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
  const showInputBox = vscode.window.showInputBox
  vscode.window.showInputBox = options => options.prompt.startsWith('Required PinPilot')
    ? Promise.resolve(' >=0.2.0,<1.0 ')
    : showInputBox(options)
  try {
    for (const [type, group] of Object.entries(groups)) {
      await provider.handle({ command: 'new', type, mode: 'vue' })
      const target = path.join(directory, 'backend/plugins', group, 'test-plugin')
      assert.equal(storage.get('pinpilot.pluginDirectory'), target)
      const manifest = JSON.parse(await fs.readFile(path.join(target, 'plugin.json'), 'utf8'))
      assert.equal(manifest.devices[0].panels.setup, undefined, 'Use PinPilot native setup fields from plugin.json')
      assert.equal(await fs.access(path.join(target, 'web/setup.vue')).then(() => true, () => false), false)
      assert.equal(manifest.name, 'Test plugin')
      assert.equal(manifest.plugin_id, 'test-plugin')
      assert.equal(manifest.version, '1.0.0')
      assert.equal(manifest.requires_pinpilot, '>=0.2.0,<1.0')
      assert.equal(manifest.author, 'Test author')
      assert.equal(manifest.author_url, 'https://example.com')
      assert.equal(manifest.repository_url, 'https://github.com/example/plugin')
      assert.equal(manifest.devices[0].kind, 'test_plugin')
      const english = JSON.parse(await fs.readFile(path.join(target, 'locales/en.json'), 'utf8'))
      assert.equal(english[manifest.devices[0].name], 'Test plugin')
      assert.equal(english.heading, `Test plugin · ${type === 'source' ? 'Message board' : 'Live'}`)
      assert.equal(english[manifest.devices[0].actions?.[0]?.label], type === 'source' ? 'Read message' : type === 'hardware' ? 'Set output' : undefined)
      const page = type === 'source' ? 'source' : 'live'
      assert.deepEqual(Object.keys(manifest.devices[0].panels), [page])
      assert.equal(await fs.access(path.join(target, `web/${type === 'source' ? 'live' : 'source'}.vue`)).then(() => true, () => false), false)
      assert.match(await fs.readFile(path.join(target, `web/${page}.vue`), 'utf8'), /t\('heading'\)/)
      for (const mode of Object.keys(manifest.devices[0].panels)) {
        const html = await fs.readFile(path.join(target, `web/${mode}.html`), 'utf8')
        assert(html.includes(`src="/plugin-ui/v1/panels/test-plugin/${mode}.panel.js"`))
        assert(html.includes(`href="/plugin-ui/v1/panels/test-plugin/${mode}.panel.css"`))
      }
    }
  } finally {
    provider.dispose()
    vscode.window.showInputBox = showInputBox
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

// Compile the actual files produced by the New Plugin command, then exercise
// their public bridge handlers without requiring a running Pi or browser.
test('Vue starters use native setup and separate source history from live status', async () => {
  const { parse, compileScript, compileTemplate } = require('../../frontend/node_modules/@vue/compiler-sfc')
  const { transformSync } = require('esbuild')
  const { runInNewContext } = require('node:vm')
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'pinpilot-starters-'))
  extension.activate(context(new Map()))
  await sidebar()
  provider.chooseFolder = async () => directory
  try {
    for (const type of ['source', 'hardware', 'interface']) {
      await provider.handle({ command: 'new', type, mode: 'vue' })
      const target = path.join(directory, 'test-plugin')
      const modes = type === 'source' ? ['source'] : ['live']
      for (const mode of modes) {
        const source = await fs.readFile(path.join(target, `web/${mode}.vue`), 'utf8')
        const { descriptor, errors } = parse(source)
        assert.deepEqual(errors, [])
        const template = compileTemplate({ source: descriptor.template.content, filename: 'panel.vue', id: 'test' })
        assert.deepEqual(template.errors, [])
        assert.equal(descriptor.template.content.includes("t('recentReads')"), mode === 'source')
        assert.equal(descriptor.template.content.includes('host form saves'), mode === 'setup')
        const compiled = compileScript(descriptor, { id: 'test' }).content
        const code = transformSync(compiled, { loader: 'ts', format: 'cjs' }).code
        let receive
        const sent = []
        const module = { exports: {} }
        runInNewContext(code, {
          exports: module.exports, module,
          require: () => ({ defineComponent: value => value, reactive: value => value, ref: value => ({ value }), onBeforeUnmount() {} }),
          PinPilotUI: { usePluginI18n: () => ({ t: key => key }), onPanelMessage: handler => { receive = handler; return () => {} }, sendPanelMessage: (type, payload) => sent.push({ type, ...payload }) },
        })
        const panel = module.exports.default.setup({}, { expose() {} })
        receive({ type: 'init', options: { message: 'Configured message', initial: true, extra: 'preserved' } })
        if (type !== 'interface') {
          receive({ type: 'state', state: { ports: type === 'source' ? { message: 'Published' } : { enabled: false } } })
          assert.equal(panel.value.value, type === 'source' ? 'Published' : false)
          assert.equal(sent.length, 0, 'Live panels must not emit setup drafts')
          panel.run(type === 'source' ? 'read' : 'set', type === 'source' ? {} : { enabled: true })
          assert.equal(sent.at(-1).action, type === 'source' ? 'read' : 'set')
          receive({ type: 'error', id: sent.at(-1).id, message: 'Test failure' })
          assert.equal(panel.busy.value, false)
          assert.equal(panel.error.value, 'Test failure')
          for (let index = 0; index < 12; index++) {
            panel.run(type === 'source' ? 'read' : 'set')
            receive({ type: 'actionResult', id: sent.at(-1).id, result: type === 'source' ? { message: 'Read ' + index } : { enabled: true } })
          }
          assert.equal(panel.value.value, type === 'source' ? 'Read 11' : true)
          assert.equal(panel.history?.value.length ?? 0, mode === 'source' ? 10 : 0)
        }
      }
      await fs.rm(target, { recursive: true })
    }
  } finally { provider.dispose(); await fs.rm(directory, { recursive: true, force: true }) }
})

test('HTML starters use native setup, live state, actions, and bounded read history', async () => {
  const { runInNewContext } = require('node:vm')
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'pinpilot-html-'))
  extension.activate(context(new Map()))
  await sidebar()
  provider.chooseFolder = async () => directory
  try {
    await provider.handle({ command: 'new', type: 'source', mode: 'html' })
    const target = path.join(directory, 'test-plugin')
    for (const mode of ['source']) {
      const elements = {}
      const element = () => ({ textContent: '', children: [], addEventListener(type, handler) { this[type] = handler }, prepend(child) { this.children.unshift(child) }, get lastChild() { return { remove: () => this.children.pop() } } })
      const document = {
        getElementById: id => elements[id] ??= element(),
        querySelectorAll: () => [],
        createElement: element,
        documentElement: { style: { setProperty() {} } },
      }
      let receive
      const sent = []
      const parent = { postMessage: message => sent.push(message) }
      const code = await fs.readFile(path.join(target, `web/${mode}.js`), 'utf8')
      const english = JSON.parse(await fs.readFile(path.join(target, 'locales/en.json'), 'utf8'))
      runInNewContext(code, { document, PinPilotUI: { usePluginI18n: () => ({ t: key => english[key] }) }, window: { parent, addEventListener: (_, handler) => { receive = handler } } })
      const reply = data => receive({ source: parent, data: { protocol: 2, ...data } })
      reply({ type: 'init', options: { message: 'Configured', extra: 'preserved' } })
      assert.equal(elements.value.textContent, 'No message read yet')
      {
        reply({ type: 'state', state: { ports: { message: 'Published' } } })
        assert.equal(elements.value.textContent, 'Published')
        assert.equal(sent.length, 0)
        for (let index = 0; index < 12; index++) {
          elements.read.onclick()
          assert.equal(sent.at(-1).action, 'read')
          reply({ type: 'actionResult', id: sent.at(-1).id, result: { message: 'Read ' + index } })
        }
        assert.equal(elements.value.textContent, 'Read 11')
        if (mode === 'source') assert.equal(elements.history.children.length, 10)
        elements.read.onclick()
        reply({ type: 'error', id: sent.at(-1).id, message: 'Unavailable' })
        assert.equal(elements.error.textContent, 'Unavailable')
      }
    }
  } finally { provider.dispose(); await fs.rm(directory, { recursive: true, force: true }) }
})

test('app-generated preview separates configuration, live controls, and source results', async () => {
  const { transformSync } = require('esbuild')
  const { runInNewContext } = require('node:vm')
  const code = transformSync(await fs.readFile(path.join(__dirname, '../web/generated.ts'), 'utf8'), { loader: 'ts', format: 'cjs' }).code
  for (const mode of ['setup', 'live', 'source']) {
    let receive, render
    const sent = []
    const module = { exports: {} }
    const ui = {
      Vue: {
        reactive: value => value,
        h: (tag, props, children) => ({ tag, props, children }),
        createApp(component) { render = component.render; return { mount() {} } },
      },
      AppButton: 'button', AppText: 'text',
      onPanelMessage: handler => { receive = handler },
      sendPanelMessage: (type, payload) => sent.push({ type, ...payload }),
    }
    runInNewContext(code, { module, exports: module.exports, window: { PinPilotUI: ui } })
    module.exports.generatedPanel({ name: 'Message', options: [{ name: 'message', type: 'text', default: 'Hello' }], actions: [{ name: 'read', label: 'Read message' }] }, mode)
    receive({ type: 'init', options: {} })
    const page = JSON.stringify(render())
    assert.equal(page.includes('Configure this device'), mode === 'setup')
    assert.equal(page.includes('Recent results'), mode === 'source')
    assert.equal(page.includes('Read message'), mode !== 'setup')
    assert.equal(sent.length, mode === 'setup' ? 1 : 0)
    if (mode === 'setup') assert.equal(sent[0].options.message, 'Hello')
    if (mode === 'source') {
      receive({ type: 'actionResult', result: { message: 'Actual read' } })
      assert(JSON.stringify(render()).includes('Actual read'))
    }
  }
})

test('plugin recovery preserves identity and copies of bundled updates become standalone', async () => {
  extension.activate(context(new Map()))
  const choicesById = {
    rejected: { plugin_id: 'rejected', error: 'Requires a newer PinPilot version' },
    bundled: { plugin_id: 'bundled', name: 'Bundled plugin', version: '2.0.0', builtin: true, requires_pinpilot: '>=0.2.0' },
  }
  let selected = 'rejected'
  vscode.window.showQuickPick = async choices => {
    assert.equal(choices.length, 2)
    assert.equal(choices.find(choice => choice.id === 'rejected').detail, choicesById.rejected.error)
    return choices.find(choice => choice.id === selected)
  }
  provider.request = async (endpoint, method) => {
    if (endpoint === '/api/plugins') return { json: async () => ({ plugins: [choicesById.bundled], errors: [choicesById.rejected] }) }
    assert.equal(endpoint, `/api/plugins/${selected}/copy`)
    assert.equal(method, 'POST')
    const manifest = { plugin_id: selected === 'bundled' ? 'bundled-copy' : 'rejected', bundled_update: true, requires_pinpilot: '>=0.2.0' }
    return { json: async () => ({
      files: { 'plugin.json': JSON.stringify(manifest) },
      ...(selected === 'bundled' ? { originalPluginId: 'bundled' } : {}),
    }) }
  }
  let saved
  provider.saveDraft = async files => { saved = JSON.parse(files['plugin.json']) }
  try {
    await provider.handle({ command: 'copy' })
    assert.deepEqual(saved, { plugin_id: 'rejected', bundled_update: true, requires_pinpilot: '>=0.2.0' })
    selected = 'bundled'
    await provider.handle({ command: 'copy' })
    assert.deepEqual(saved, { plugin_id: 'bundled-copy', requires_pinpilot: '>=0.2.0' })
  } finally {
    delete vscode.window.showQuickPick
    provider.dispose()
  }
})
