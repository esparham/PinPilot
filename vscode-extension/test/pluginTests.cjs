const assert = require('node:assert/strict')
const { cp, mkdir, mkdtemp, readFile, rm, writeFile } = require('node:fs/promises')
const Module = require('node:module')
const { tmpdir } = require('node:os')
const path = require('node:path')
const { test } = require('node:test')

const starter = path.resolve(__dirname, '../../docs/examples/plugin-starter')
const disposable = () => ({ dispose() {} })

function activate(root, selected, scheme = 'file', companion) {
  const commands = new Map()
  const messages = []
  let output = ''
  let channel
  const vscode = {
    commands: {
      registerCommand(name, run) {
        commands.set(name, run)
        return disposable()
      },
    },
    window: {
      registerWebviewViewProvider: disposable,
      showInformationMessage: message => messages.push(['info', message]),
      showErrorMessage: message => messages.push(['error', message]),
      createOutputChannel(name) {
        channel = name
        return {
          ...disposable(),
          clear: () => { output = '' },
          show() {},
          append: text => { output += text },
          appendLine: line => { output += line + '\n' },
        }
      },
    },
    workspace: {
      isTrusted: true,
      workspaceFolders: [root, companion].filter(Boolean).map(fsPath => ({ uri: { fsPath, scheme } })),
      onDidChangeTextDocument: disposable,
      getConfiguration: () => ({ get: () => undefined }),
      saveAll: async () => true,
    },
  }
  const context = {
    subscriptions: [],
    secrets: { get: async () => undefined },
    globalState: { get: () => selected },
  }
  const extension = require.resolve('../out/extension.js')
  const requireModule = Module.prototype.require
  try {
    Module.prototype.require = function (id) {
      return id === 'vscode' && this.filename === extension ? vscode : requireModule.call(this, id)
    }
    delete require.cache[extension]
    require(extension).activate(context)
  } finally {
    Module.prototype.require = requireModule
  }
  return {
    vscode, messages,
    output: () => output,
    channel: () => channel,
    run: commands.get('pinpilot.runPluginTests'),
  }
}

test('Run Plugin Tests streams the starter failure and succeeds after its assertion is restored', async t => {
  const root = await mkdtemp(path.join(tmpdir(), 'PinPilot Starter '))
  t.after(() => rm(root, { recursive: true, force: true }))
  for (const name of ['message_source', 'tests']) {
    await cp(path.join(starter, name), path.join(root, name), { recursive: true })
  }
  const selected = path.join(root, 'message_source')
  const local = activate(root, selected)
  const fixture = path.join(root, 'tests', 'test_message.py')
  const original = await readFile(fixture, 'utf8')
  await writeFile(fixture, original.replace('HELLO FROM PINPILOT!', 'Wrong result'))
  await local.run()
  assert.equal(local.channel(), 'PinPilot Plugin Tests')
  assert.match(local.output(), /AssertionError.*Wrong result/s)
  assert.deepEqual(local.messages.at(-1), ['error', 'PinPilot plugin tests failed (exit code 1). See PinPilot Plugin Tests output.'])

  await writeFile(fixture, original)
  // Run from a workspace extension host whose folder has a Remote SSH URI.
  const remote = activate(root, selected, 'vscode-remote')
  await remote.run()
  assert.match(remote.output(), /test_read_formats_and_publishes_the_message.*ok/)
  assert.deepEqual(remote.messages.at(-1), ['info', 'PinPilot plugin tests passed.'])
})

test('Run Plugin Tests requires trust and gives a setup message for a missing suite', async t => {
  const root = await mkdtemp(path.join(tmpdir(), 'PinPilot tests '))
  t.after(() => rm(root, { recursive: true, force: true }))
  const plugin = path.join(root, 'package')
  await mkdir(plugin)
  await writeFile(path.join(plugin, 'plugin.json'), '{}')
  const command = activate(root, plugin)
  command.vscode.workspace.isTrusted = false
  await command.run()
  assert.match(command.messages.at(-1)[1], /Trust this workspace/)
  assert.equal(command.channel(), undefined)

  command.vscode.workspace.isTrusted = true
  await command.run()
  assert.match(command.messages.at(-1)[1], /No test suite for this plugin/)
  assert.equal(command.channel(), undefined)
})

test('Run Plugin Tests selects the package suite in a multi-plugin workspace', async t => {
  const root = await mkdtemp(path.join(tmpdir(), 'PinPilot monorepo '))
  t.after(() => rm(root, { recursive: true, force: true }))
  const plugin = path.join(root, 'plugins', 'data_sources', 'example')
  await mkdir(plugin, { recursive: true })
  await mkdir(path.join(plugin, 'tests'), { recursive: true })
  await mkdir(path.join(root, 'tests'))
  await writeFile(path.join(plugin, 'plugin.json'), '{}')
  await writeFile(path.join(root, 'tests', '__init__.py'), '')
  const runner = path.join(root, 'tests', '__main__.py')
  await writeFile(runner, 'import sys\nassert sys.argv[1:] == ["example"]\nprint("Selected example")\n')

  const command = activate(root, plugin, 'vscode-remote')
  await command.run()
  assert.match(command.output(), /-m tests example/)
  assert.match(command.output(), /Selected example/)
  assert.equal(command.messages.at(-1)[0], 'info')

  await writeFile(runner, 'import pinpilot_missing_test_dependency\n')
  await command.run()
  assert.match(command.output(), /ModuleNotFoundError/)
  assert.match(command.messages.at(-1)[1], /Install the plugin and test dependencies/)
})

test('a bundled plugin runs its companion suite against the selected host checkout', async t => {
  const root = await mkdtemp(path.join(tmpdir(), 'PinPilot bundled '))
  t.after(() => rm(root, { recursive: true, force: true }))
  const host = path.join(root, 'host')
  const companion = path.join(root, 'suites')
  const plugin = path.join(host, 'backend', 'plugins', 'hardware', 'example')
  await mkdir(plugin, { recursive: true })
  await mkdir(path.join(companion, 'bundled', 'hardware', 'example', 'tests'), { recursive: true })
  await mkdir(path.join(companion, 'tests'))
  await writeFile(path.join(plugin, 'plugin.json'), '{}')
  await writeFile(path.join(companion, 'tests', '__init__.py'), '')
  await writeFile(path.join(companion, 'tests', '__main__.py'),
    'import os, sys\nassert sys.argv[1:] == ["example"]\nprint(os.environ["PINPILOT_HOST"])\n')

  const command = activate(host, plugin, 'vscode-remote', companion)
  await command.run()
  assert(command.output().includes(host))
  assert.equal(command.messages.at(-1)[0], 'info')
})
