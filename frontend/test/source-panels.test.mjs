import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile, readdir } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
import { test } from 'node:test'

// Run after build:plugin-ui. Reuse an installed Playwright, as in ui-components.test.mjs.
const { chromium } = await import(process.env.PINPILOT_PLAYWRIGHT_MODULE || 'playwright')
const plugins = new URL('../../backend/plugins/data_sources/', import.meta.url)
// Set PINPILOT_MARKETPLACE_SOURCES to the built marketplace plugins/data_sources folder.
const marketplace = process.env.PINPILOT_MARKETPLACE_SOURCES
const roots = [plugins]
if (marketplace) roots.push(pathToFileURL(marketplace + '/'))
const sources = new Map()
for (const root of roots) {
  for (const item of await readdir(root, { withFileTypes: true })) {
    if (item.isDirectory()) sources.set(item.name, root)
  }
}
const publicRoot = new URL('../public/', import.meta.url)
const policy = (await readFile(new URL('../../backend/api/plugins.py', import.meta.url), 'utf8')).match(/"Content-Security-Policy": "([^"]+)"/)[1]
const server = createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname
    if (path === '/') {
      res.writeHead(200, { 'Content-Type': 'text/html' }).end('<!doctype html><html><body style="margin:0"><iframe title="Source" sandbox="allow-scripts" style="border:0;width:100%;height:100vh"></iframe></body></html>')
      return
    }
    const panel = /^\/panels\/([a-z_]+)\/(index(?:\.panel)?\.(?:html|css|js))$/.exec(path)
    const file = panel ? new URL(panel[1] + '/web/' + panel[2], sources.get(panel[1])) : new URL('.' + path, publicRoot)
    if (!file.href.startsWith(panel ? sources.get(panel[1]).href : publicRoot.href)) { res.writeHead(403).end(); return }
    const content = await readFile(file)
    const type = file.pathname.endsWith('.css') ? 'text/css' : file.pathname.endsWith('.js') ? 'text/javascript' : 'text/html'
    res.writeHead(200, { 'Content-Type': type, ...(panel ? { 'Content-Security-Policy': policy } : {}) }).end(content)
  } catch { res.writeHead(404).end() }
})
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] })
const base = `http://127.0.0.1:${server.address().port}`
const errors = []

async function open(name, { options = {}, ports = {}, replies = {}, autoReply = true } = {}) {
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 } })
  page.setDefaultTimeout(5000)
  page.on('pageerror', error => errors.push(`${name}: ${error.message}`))
  await page.goto(base)
  const translations = Object.fromEntries(await Promise.all(['en', 'de'].map(async locale => [locale,
    JSON.parse(await readFile(new URL(`${name}/locales/${locale}.json`, sources.get(name)))),
  ])))
  await page.evaluate(({ name, options, ports, replies, autoReply, translations }) => {
    window.requests = []
    window.autoReply = autoReply
    const frame = document.querySelector('iframe')
    window.send = body => frame.contentWindow.postMessage({ ...body, protocol: 2 }, '*')
    window.addEventListener('message', event => {
      const message = event.data
      if (event.source !== frame.contentWindow || message?.protocol !== 2) return
      requests.push(message)
      if (window.autoReply && message.type === 'action') {
        send({ type: 'actionResult', id: message.id, result: replies[message.action] ?? {} })
      }
    })
    frame.onload = () => {
      send({ type: 'init', locale: 'en', translations, options, theme: { colorScheme: 'dark' } })
      send({ type: 'state', state: { available: true, ports } })
    }
    frame.src = '/panels/' + name + '/index.html'
  }, { name, options, ports, replies, autoReply, translations })
  const frame = page.frameLocator('iframe')
  await frame.getByRole('heading', { level: 1 }).waitFor()
  return { page, frame }
}
const lastRequest = page => page.evaluate(() => requests.at(-1))
const send = (page, message) => page.evaluate(message => send(message), message)

try {
  await test('every included source has a Vue workspace that works in both locales and narrow viewports', async () => {
    const names = sources.keys()
    let count = 0
    for (const name of names) {
      let manifest
      try { manifest = JSON.parse(await readFile(new URL(name + '/plugin.json', sources.get(name)))) } catch { continue }
      if (name === 'script_source') { assert.equal(manifest.devices[0].panels, undefined); continue }
      assert.equal(manifest.devices[0].panels.source, 'index.html', name)
      const labels = Object.fromEntries(await Promise.all(['en', 'de'].map(async locale => [locale,
        JSON.parse(await readFile(new URL(`${name}/locales/${locale}.json`, sources.get(name)))),
      ])))
      assert.deepEqual(Object.keys(labels.en).sort(), Object.keys(labels.de).sort(), name)
      const { page, frame } = await open(name, {
        options: { storage_key: 'test-records', email_address: 'test@example.com' },
        replies: { collections: { collections: [] }, list_backups: { backups: [] }, list_folders: { folders: [] }, list_messages: { messages: [] } },
      })
      await frame.locator('fieldset[disabled]').waitFor({ state: 'detached' })
      for (const locale of ['de', 'en']) {
        await send(page, { type: 'locale', locale })
        await frame.locator(`html[lang="${locale}"]`).waitFor()
        assert(await frame.getByRole('heading', { level: 1 }).innerText())
      }
      await send(page, { type: 'theme', theme: { colorScheme: 'light', colors: { text: '#172e41', dialog: '#ffffff', panel: '#f5f7fa', control: '#ffffff', input: '#ffffff', mutedText: '#64748b', canvas: '#f1f5f9', accent: '#059669', accentText: '#ffffff' } } })
      if (process.env.PINPILOT_SOURCE_SCREENSHOTS) await page.screenshot({ path: `${process.env.PINPILOT_SOURCE_SCREENSHOTS}/${name}-desktop.png`, fullPage: true })
      await page.setViewportSize({ width: 360, height: 800 })
      assert(await frame.locator('body').evaluate(el => el.scrollWidth <= innerWidth + 1), name + ' overflows on mobile')
      if (process.env.PINPILOT_SOURCE_SCREENSHOTS) await page.screenshot({ path: `${process.env.PINPILOT_SOURCE_SCREENSHOTS}/${name}.png`, fullPage: true })
      await page.close()
      count++
    }
    assert.equal(count, marketplace ? 16 : 9)
  })

  await test('monitor workspaces display live metrics and dispatch manual reads', async () => {
    const system = await open('system_monitor', {
      options: { disk_path: '/' },
      ports: { cpu_percent: 24, memory_percent: 62, disk_percent: 38, uptime_seconds: 90000 },
      replies: { read: { cpu_percent: 55, memory_percent: 64, disk_percent: 40 } },
    })
    await system.frame.getByRole('progressbar', { name: 'CPU usage' }).waitFor()
    assert.equal(await system.frame.getByRole('progressbar', { name: 'CPU usage' }).getAttribute('value'), '24')
    await system.frame.getByRole('button', { name: 'Refresh metrics' }).click()
    await system.frame.getByText('Action completed.', { exact: true }).waitFor()
    assert.equal((await lastRequest(system.page)).action, 'read')
    assert.equal(await system.frame.getByRole('progressbar', { name: 'CPU usage' }).getAttribute('value'), '55')
    await system.page.close()
  })

  await test('network monitor displays live status', { skip: !marketplace }, async () => {
    const network = await open('network_monitor', {
      options: { host: 'test.local', method: 'tcp', port: 443 },
      ports: { online: true, latency_ms: 12.5 },
      replies: { check: { online: false, latency_ms: null } },
    })
    await network.frame.getByText('test.local:443', { exact: true }).waitFor()
    await network.frame.getByText('12.5 ms', { exact: true }).waitFor()
    await network.frame.getByRole('button', { name: 'Check now' }).click()
    await network.frame.getByText('Offline', { exact: true }).waitFor()
    assert.equal((await lastRequest(network.page)).action, 'check')
    await network.page.close()
  })

  await test('serial console sends typed input and Bluetooth selects a GATT characteristic', { skip: !marketplace }, async () => {
    const serial = await open('serial_usb', {
      options: { port: '/dev/ttyUSB0', baud_rate: 115200 },
      replies: { exchange: { text: 'OK', hex: '4f4b', bytes_read: 2 } },
    })
    await serial.frame.getByLabel('Data to send').fill('status')
    await serial.frame.getByRole('button', { name: 'Write and read', exact: true }).click()
    await serial.frame.getByText('OK', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(serial.page)).parameters, {
      data: 'status', encoding: 'text', line_ending: 'none', max_bytes: 256,
    })
    await serial.page.close()

    const ble = await open('bluetooth_le', {
      options: { address: 'AA:BB:CC:DD:EE:FF' },
      replies: { services: { services: [{ uuid: 'service-1', characteristics: [{ uuid: 'char-1', properties: ['read'] }] }] },
        read: { hex: '42', text: 'B', bytes_read: 1 }, write: { written: 1 } },
    })
    await ble.frame.getByRole('button', { name: 'List services' }).click()
    await ble.frame.getByRole('button', { name: 'char-1', exact: true }).click()
    await ble.frame.getByRole('button', { name: 'Read characteristic' }).click()
    await ble.frame.getByText('42', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(ble.page)).parameters, { characteristic: 'char-1' })
    const response = ble.frame.getByRole('checkbox', { name: 'Write with response' })
    assert.equal(await response.isChecked(), true)
    await response.uncheck()
    await ble.frame.getByLabel('Hexadecimal data').fill('42')
    await ble.frame.getByRole('button', { name: 'Write characteristic' }).click()
    await ble.frame.getByText('Action completed.', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(ble.page)).parameters, { characteristic: 'char-1', hex: '42', response: false })
    await ble.page.close()
  })

  await test('SSH renders command results and Telegram composes messages and loads inbox', { skip: !marketplace }, async () => {
    const ssh = await open('ssh', {
      options: { host: 'test.local', username: 'pi' },
      replies: { execute: { ok: false, exit_code: 1, stdout: '', stderr: 'Command failed' } },
    })
    await ssh.frame.getByLabel('Command', { exact: true }).fill('echo test')
    await ssh.frame.getByRole('button', { name: 'Execute command' }).click()
    await ssh.frame.getByText('Command failed', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(ssh.page)).parameters, { command: 'echo test' })
    assert.equal(await ssh.frame.getByRole('tab', { name: 'Standard error' }).getAttribute('aria-selected'), 'true')
    await ssh.page.close()

    const telegram = await open('telegram_bot', {
      options: { default_chat_id: '100', poll_enabled: true },
      replies: { send_message: { sent: true, message_id: 42, chat_id: '100' },
        poll_updates: { count: 1, messages: [{ update_id: 1, message_id: 42, chat_id: '100', from_user: 'Alice', text: 'Hello Pi', date: 1 }] } },
    })
    const compose = telegram.frame.getByRole('tabpanel', { name: 'Compose' })
    await compose.getByLabel('Message text').fill('Hello')
    await compose.getByRole('button', { name: 'Message options' }).click()
    await compose.getByLabel('Inline keyboard (JSON)').fill('not json')
    await compose.getByRole('button', { name: 'Send message', exact: true }).click()
    await telegram.frame.getByRole('alert').getByText('Enter a valid JSON array.').waitFor()
    assert.equal(await telegram.page.evaluate(() => requests.length), 0)
    await compose.getByLabel('Inline keyboard (JSON)').fill('[[{"text":"Toggle","callback_data":"on"}]]')
    await compose.getByRole('button', { name: 'Send message', exact: true }).click()
    await telegram.frame.getByText('Action completed.', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(telegram.page)).parameters.inline_keyboard, [[{ text: 'Toggle', callback_data: 'on' }]])
    await telegram.frame.getByRole('tab', { name: 'Inbox' }).click()
    await telegram.frame.getByRole('button', { name: 'Poll updates' }).click()
    await telegram.frame.getByRole('button', { name: 'Manage messages', exact: true }).click()
    const manage = telegram.frame.getByRole('tabpanel', { name: 'Manage messages' })
    assert.equal(await manage.getByLabel('Message ID').inputValue(), '42')
    await manage.getByRole('button', { name: 'Delete message' }).click()
    await telegram.frame.getByRole('dialog').getByRole('button', { name: 'Cancel' }).click()
    assert.equal(await telegram.page.evaluate(() => requests.some(request => request.action === 'delete_message')), false)
    await telegram.page.close()
  })

  await test('read actions, correlated replies, error recovery, and live readings', async () => {
    for (const [name, initial, reply, after, expected] of [
      ['system_clock', { time: '10:00:00' }, { time: '10:00:01' }, { time: '10:00:02' }, '10:00:02'],
      ['cpu_temperature', { temperature_c: null }, { temperature_c: 45.5 }, { temperature_c: 46.5 }, '46.5 °C'],
      ['file_reader', {}, { contents: false, enabled: false }, { contents: null, enabled: false }, 'null'],
    ]) {
      const { page, frame } = await open(name, { ports: initial, autoReply: false })
      const button = frame.getByRole('button', { name: 'Read now' })
      const position = await button.boundingBox()
      await button.click()
      assert.equal(await button.isDisabled(), true)
      const request = await lastRequest(page)
      assert.equal(request.action, 'read')
      await send(page, { type: 'actionResult', id: request.id + 10, result: reply })
      assert.equal(await button.isDisabled(), true)
      await send(page, { type: 'error', id: request.id, message: 'Temporary read failure' })
      await frame.getByRole('alert').getByText('Temporary read failure').waitFor()
      await button.click()
      const retry = await lastRequest(page)
      await send(page, { type: 'actionResult', id: retry.id, result: reply })
      await frame.getByText('Action completed.', { exact: true }).waitFor()
      assert.equal(Math.round((await button.boundingBox()).y), Math.round(position.y), 'Feedback must not move controls')
      await send(page, { type: 'state', state: { available: true, ports: after } })
      await frame.getByText(expected, { exact: true }).waitFor()
      await page.close()
    }
  })

  await test('AI and scripts validate JSON before dispatch and preserve structured inputs', async () => {
    for (const [name, label, action, field] of [['ai', 'Context (JSON, optional)', 'Generate', 'context']]) {
      const { page, frame } = await open(name, { options: { provider: 'local', model: 'test-model' }, replies: { generate: { text: 'Generated answer' }, run: { answer: 42 } } })
      await frame.getByLabel(label, { exact: true }).fill('{bad')
      await frame.getByRole('button', { name: action, exact: true }).click()
      await frame.getByRole('alert').getByText('Enter valid JSON with finite numbers.').waitFor()
      assert.equal(await page.evaluate(() => requests.length), 0)
      await frame.getByLabel(label, { exact: true }).fill('{"enabled":false,"values":[0,null]}')
      await frame.getByRole('button', { name: action, exact: true }).click()
      await frame.getByText('Action completed.', { exact: true }).waitFor()
      assert.deepEqual((await lastRequest(page)).parameters[field], { enabled: false, values: [0, null] })
      if (name === 'ai') await frame.getByText('Generated answer', { exact: true }).waitFor()
      else assert.match(await frame.locator('pre').innerText(), /"answer": 42/)
      await page.close()
    }
  })

  await test('result viewer preserves null, false, plain text, and incoming workflow values', async () => {
    const { page, frame } = await open('result_viewer', { ports: { value: null } })
    await frame.locator('pre').getByText('null', { exact: true }).waitFor()
    await frame.getByLabel('Value', { exact: true }).fill('false')
    await frame.getByRole('button', { name: 'Publish value' }).click()
    await frame.getByText('Action completed.', { exact: true }).waitFor()
    assert.equal((await lastRequest(page)).parameters.value, false)
    await send(page, { type: 'state', state: { ports: { value: { workflow: 123 } } } })
    await frame.locator('pre').getByText(/workflow/).waitFor()
    await frame.getByRole('combobox').click()
    await frame.getByRole('option', { name: 'Text', exact: true }).click()
    await frame.getByLabel('Value', { exact: true }).fill('<script>plain text</script>')
    await frame.getByRole('button', { name: 'Publish value' }).click()
    await page.waitForFunction(() => requests.length === 2)
    assert.equal((await lastRequest(page)).parameters.value, '<script>plain text</script>')
    await page.close()
  })

  await test('HTTP uses the saved request and shows the response body', async () => {
    const { page, frame } = await open('http_json', { options: { method: 'POST', url: 'http://127.0.0.1/example' }, replies: { request: { status_code: 201, response_body: { created: true } } } })
    await frame.getByRole('button', { name: 'Send request' }).click()
    await frame.getByText('201', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(page)).parameters, {})
    assert.match(await frame.locator('pre').innerText(), /"created": true/)
    await frame.getByRole('button', { name: 'Request overrides (optional)', exact: true }).click()
    await frame.getByLabel('Headers (JSON)', { exact: true }).fill('[]')
    await frame.getByRole('button', { name: 'Send request' }).click()
    await frame.getByRole('alert').getByText('Query parameters and headers must be JSON objects.').waitFor()
    assert.equal(await page.evaluate(() => requests.length), 1)
    await frame.getByLabel('Headers (JSON)', { exact: true }).fill('{"X-Test":"yes"}')
    await frame.getByLabel('Request body (optional)', { exact: true }).fill('false')
    await frame.getByRole('button', { name: 'Send request' }).click()
    await page.waitForFunction(() => requests.length === 2)
    assert.deepEqual((await lastRequest(page)).parameters, { headers: { 'X-Test': 'yes' }, body: false })
    await page.close()
  })

  await test('file logger sends both formats and confirms clearing the current file', async () => {
    const { page, frame } = await open('file_logger', { ports: { line_count: 12, bytes_written: 600, last_line: 'Previous reading' } })
    await frame.getByText('Input format', { exact: true }).waitFor()
    await frame.getByLabel('Message', { exact: true }).fill('A test reading')
    await frame.getByRole('button', { name: 'Write to log' }).click()
    await frame.getByText('Action completed.', { exact: true }).waitFor()
    assert.deepEqual((await lastRequest(page)).parameters, { message: 'A test reading', level: 'info' })
    await frame.getByRole('combobox').click()
    await frame.getByRole('option', { name: 'JSON', exact: true }).click()
    await frame.getByLabel('Record (JSON or text)', { exact: true }).fill('{"value":42}')
    await frame.getByRole('button', { name: 'Write to log' }).click()
    await page.waitForFunction(() => requests.length === 2)
    assert.equal((await lastRequest(page)).action, 'log_record')
    await frame.getByRole('button', { name: 'Clear log file', exact: true }).click()
    await frame.getByRole('dialog').getByRole('button', { name: 'Cancel' }).click()
    assert.equal(await page.evaluate(() => requests.length), 2)
    await frame.getByRole('button', { name: 'Clear log file', exact: true }).click()
    await frame.getByRole('dialog').getByRole('button', { name: 'Delete current file' }).click()
    await page.waitForFunction(() => requests.length === 3)
    assert.equal((await lastRequest(page)).action, 'clear')
    await page.close()
  })

  await test('SQLite shared inputs validate filters, dialogs support cancel, and unavailable state is visible', async () => {
    const { page, frame } = await open('sqlite_database', {
      options: { storage_key: 'test-records' },
      replies: { collections: { collections: ['readings'] }, query: { rows: [], next_cursor: null }, list_backups: { backups: ['snapshot.sqlite'] } },
    })
    await frame.getByText('No records match this query.', { exact: true }).waitFor()
    await frame.getByLabel('Top-level field', { exact: true }).fill('value')
    await frame.getByRole('combobox', { name: 'Comparison', exact: true }).click()
    await frame.getByRole('option', { name: 'Equals (JSON)' }).click()
    await frame.getByLabel('Filter value (JSON)', { exact: true }).fill('{bad')
    const before = await page.evaluate(() => requests.length)
    await frame.getByRole('button', { name: 'Run query' }).click()
    await frame.getByRole('alert').getByText('Enter a valid JSON value.').waitFor()
    assert.equal(await page.evaluate(() => requests.length), before)
    await frame.getByLabel('Filter value (JSON)', { exact: true }).fill('false')
    await frame.getByRole('button', { name: 'Run query' }).click()
    await page.waitForFunction(before => requests.length === before + 1, before)
    assert.equal((await lastRequest(page)).parameters.filter_value, false)
    await frame.getByRole('button', { name: 'New collection', exact: true }).click()
    const dialog = frame.getByRole('dialog', { name: 'New collection', exact: true })
    await dialog.getByLabel('Collection', { exact: true }).fill('Invalid Key')
    await dialog.getByRole('button', { name: 'Continue' }).click()
    assert.equal(await dialog.isVisible(), true)
    await dialog.getByLabel('Collection', { exact: true }).fill('new-data')
    await dialog.getByLabel('Collection', { exact: true }).press('Enter')
    await page.waitForFunction(() => requests.at(-1)?.type === 'editJson')
    const edit = await lastRequest(page)
    await send(page, { type: 'editJsonResult', id: edit.id, accepted: true, value: { count: 0 } })
    await frame.getByText('Record saved.', { exact: true }).waitFor()
    assert.equal(await page.evaluate(() => requests.some(request => request.action === 'insert' && request.parameters.collection === 'new-data')), true)
    await frame.getByRole('button', { name: 'Remove', exact: true }).click()
    await frame.getByRole('alertdialog').getByRole('button', { name: 'Cancel' }).click()
    assert.equal(await page.evaluate(() => requests.some(request => request.action === 'remove_backup')), false)
    await send(page, { type: 'state', state: { available: false } })
    await frame.getByRole('alert').getByText('Database is unavailable. Check the source settings.').waitFor()
    await page.close()
  })

  await test('Email prevents overlapping reads, validates compose, and confirms deleting contacts', { skip: !marketplace }, async () => {
    const { page, frame } = await open('email_client', {
      options: { email_address: 'test@example.com' },
      replies: {
        list_folders: { folders: [{ name: 'INBOX' }] },
        list_messages: { messages: [{ uid: '1', subject: 'Test message', from: 'sender@example.com', seen: false }] },
        read_message: { message: { uid: '1', subject: 'Test message', text_body: 'Message content', seen: true } },
        list_contacts: { contacts: [{ name: 'Test contact', email: 'contact@example.com', href: '/test/contact' }] },
      },
    })
    await frame.getByRole('button', { name: /sender@example.com/ }).waitFor()
    await page.evaluate(() => { window.autoReply = false })
    await frame.getByRole('button', { name: /sender@example.com/ }).click()
    assert.equal(await frame.getByRole('button', { name: 'Compose', exact: true }).isDisabled(), true)
    const read = await lastRequest(page)
    assert.equal(read.action, 'read_message')
    await send(page, { type: 'event', event: 'email_received', payload: { uid: '2', folder: 'INBOX' } })
    await send(page, { type: 'actionResult', id: read.id, result: { message: { uid: '1', subject: 'Test message', text_body: 'Message content', seen: true } } })
    await frame.getByText('Message content', { exact: true }).waitFor()
    await page.waitForFunction(() => requests.at(-1)?.action === 'list_messages')
    const refresh = await lastRequest(page)
    await send(page, { type: 'actionResult', id: refresh.id, result: { messages: [
      { uid: '2', subject: 'New arrival', from: 'sender@example.com', seen: false },
      { uid: '1', subject: 'Test message', from: 'sender@example.com', seen: true },
    ] } })
    await frame.getByText('New arrival', { exact: true }).waitFor()
    await frame.getByText('Message content', { exact: true }).waitFor()
    await page.evaluate(() => { window.autoReply = true })
    await frame.getByRole('button', { name: 'Compose', exact: true }).click()
    const compose = frame.getByRole('dialog', { name: 'New email', exact: true })
    const before = await page.evaluate(() => requests.length)
    await compose.getByRole('button', { name: 'Send', exact: true }).click()
    assert.equal(await page.evaluate(() => requests.length), before)
    await compose.getByLabel('To', { exact: true }).fill('recipient@example.com')
    await compose.getByLabel('Subject', { exact: true }).fill('A test subject')
    await compose.getByRole('button', { name: 'Send', exact: true }).click()
    await frame.getByText('Email sent to recipient@example.com.', { exact: true }).waitFor()
    assert.equal((await lastRequest(page)).action, 'send_email')
    await frame.getByRole('tab', { name: 'Contacts', exact: true }).click()
    await frame.getByText('Test contact', { exact: true }).waitFor()
    await frame.getByRole('button', { name: 'Delete', exact: true }).click()
    await frame.getByRole('alertdialog').getByText('Permanently delete "Test contact"?', { exact: true }).waitFor()
    await frame.getByRole('alertdialog').getByRole('button', { name: 'Cancel' }).click()
    assert.equal(await page.evaluate(() => requests.some(request => request.action === 'delete_contact')), false)
    await page.close()
  })
  assert.deepEqual(errors, [])
} finally {
  await browser.close()
  await new Promise(resolve => server.close(resolve))
}
