import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'

// Run after build:plugin-ui. Use an installed Playwright without adding a product dependency:
// PINPILOT_PLAYWRIGHT_MODULE=/path/to/playwright/index.mjs node test/ui-components.test.mjs
const pluginPolicy = (await readFile(new URL('../../backend/api/plugins.py', import.meta.url), 'utf8')).match(/"Content-Security-Policy": "([^"]+)"/)[1]
const { chromium } = await import(process.env.PINPILOT_PLAYWRIGHT_MODULE || 'playwright')
const hostRoot = new URL('../.output/public/', import.meta.url)
const publicRoot = new URL('../public/', import.meta.url)
const server = createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname
    const host = ['/hardware', '/plugins', '/settings'].includes(path) || path.startsWith('/_nuxt/') || path.startsWith('/help-images/')
    const file = path === '/' ? new URL('./fixtures/ui-components.html', import.meta.url) : host ? new URL('.' + path + (path.includes('.') ? '' : '/index.html'), hostRoot) : new URL('.' + path, publicRoot)
    if (path !== '/' && !file.href.startsWith(publicRoot.href) && !file.href.startsWith(hostRoot.href)) { res.writeHead(403).end(); return }
    const content = await readFile(file)
    const type = file.pathname.endsWith('.css') ? 'text/css' : file.pathname.endsWith('.js') ? 'text/javascript' : 'text/html'
    res.writeHead(200, { 'Content-Type': type, ...(path === '/' ? { 'Content-Security-Policy': pluginPolicy } : {}) }).end(content)
  } catch { res.writeHead(404).end() }
})
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] })
try {
  await test('plugin components work standalone, with controlled state, and across themes', async () => {
    const page = await browser.newPage({ viewport: { width: 1000, height: 900 } })
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    await page.goto(`http://127.0.0.1:${server.address().port}/`)
    const section = id => page.getByTestId(id)
    const button = (id, name) => section(id).getByRole('button', { name, exact: true })
    assert.equal(await button('accordion', 'Details').getAttribute('aria-expanded'), 'false')
    await button('accordion', 'Details').click()
    await section('accordion').getByRole('button', { name: 'Inside accordion' }).waitFor({ state: 'visible' })
    await button('accordion', 'Details').click()
    assert.equal(await section('accordion').locator('[inert]').count(), 1)
    await button('alert', 'Dismiss').click()
    assert.equal(await section('alert').innerText(), '')
    await button('standalone-pagination', 'Next').click()
    assert.match(await section('standalone-pagination').innerText(), /2 \/ 10/)
    await page.evaluate(() => { fixture.page = NaN; fixture.pages = 3 })
    assert.match(await section('pagination').innerText(), /1 \/ 3/)
    await page.evaluate(() => { fixture.page = 8; fixture.pages = 2 })
    await page.waitForFunction(() => fixture.page === 2)
    await section('select').getByRole('combobox').click()
    await section('select').getByRole('option', { name: 'Second' }).click()
    assert.match(await section('select').getByRole('combobox').innerText(), /Second/)
    await section('tabs').getByRole('tab', { name: 'Two', exact: true }).click()
    assert.equal(await section('tabs').getByRole('tabpanel').innerText(), 'Content Two')
    await section('tabs').getByRole('tab', { name: 'Two', exact: true }).press('ArrowLeft')
    assert.equal(await section('tabs').getByRole('tabpanel').innerText(), 'Content One')
    assert.match(await section('table').innerText(), /Legacy/)
    await section('grid').getByRole('button', { name: 'Age', exact: true }).click()
    assert.match(await section('grid').locator('tbody tr').first().innerText(), /Amy/)
    await section('grid').getByRole('button', { name: /Age/ }).click()
    assert.match(await section('grid').locator('tbody tr').first().innerText(), /Zoe/)
    await page.getByLabel('Input label', { exact: true }).fill('Value')
    await page.getByLabel('Notes', { exact: true }).fill('Text')
    assert.equal(await page.evaluate(() => fixture.input), 'Value')
    assert.equal(await page.evaluate(() => fixture.textarea), 'Text')
    await button('editor', 'Format').click()
    await page.waitForFunction(() => fixture.code.includes('a: 1') || document.querySelector('.app-code-error'))
    assert.match(await page.evaluate(() => fixture.code), /a: 1/, await section('editor').innerText())
    await button('python', 'Format').click()
    await page.waitForFunction(() => fixture.python.includes('x = {') || document.querySelector('.app-code-error'))
    assert.match(await page.evaluate(() => fixture.python), /x = \{/, await section('python').innerText())
    await page.evaluate(() => { fixture.code = 'const =' })
    await button('editor', 'Format').click()
    await section('editor').locator('.app-code-error').waitFor({ state: 'visible' })
    assert.equal(await page.evaluate(() => fixture.code), 'const =')
    await page.evaluate(() => { fixture.code = 'const x = 1' })
    await section('editor').locator('.app-code-error').waitFor({ state: 'detached' })
    await button('popover', 'Open popover').click()
    const popup = await section('popover').locator('[popover]').boundingBox()
    const anchor = await button('popover', 'Open popover').boundingBox()
    assert(popup.x >= 0 && popup.x + popup.width <= 1000)
    assert(popup.y >= 0 && popup.y + popup.height <= 900)
    assert(Math.abs(popup.x - anchor.x) < 3)
    await page.keyboard.press('Escape')
    await button('tooltip', 'Help').focus()
    await section('tooltip').getByRole('tooltip').waitFor({state:'visible'})
    await button('tooltip', 'Help').press('Escape')
    await section('tooltip').getByRole('tooltip').waitFor({state:'hidden'})
    assert.equal(await section('icon').getByRole('button', {name:'Settings'}).locator('svg').count(), 1)
    await page.getByRole('button', {name:'Show toast',exact:true}).click()
    await page.getByText('Changes saved',{exact:true}).waitFor({state:'visible'})
    await page.getByText('Changes saved',{exact:true}).waitFor({state:'hidden'})
    await page.getByRole('button', {name:'Open dialog',exact:true}).click()
    await page.getByRole('button', {name:'Open drawer',exact:true}).click()
    const drawer = page.getByRole('dialog',{name:'Drawer',exact:true})
    assert.equal(await drawer.evaluate(el => el.matches(':modal')), true)
    assert(parseFloat(await drawer.evaluate(el=>getComputedStyle(el).padding)) > 0)
    await drawer.getByRole('button', {name:'Close drawer'}).click()
    await drawer.waitFor({state:'hidden'})
    await page.getByRole('button', {name:'Close dialog',exact:true}).click()
    for (const [scheme, ink, control] of [['light','#172e41','#ffffff'],['dark','#e8eef5','#244055']]) {
      await page.evaluate(({scheme,ink,control})=>{
        PinPilotUI.sendPanelMessage('theme',{theme:{colorScheme:scheme,colors:{text:ink,control,input:control}}})
      },{scheme,ink,control})
      await page.waitForFunction(scheme=>document.documentElement.dataset.colorScheme===scheme,scheme)
      await section('editor').locator('.cm-content').click()
      const contentInk = await section('editor').locator('.cm-content').evaluate(el=>getComputedStyle(el).color)
      const cursor = await section('editor').locator('.cm-cursor').first().evaluate(el=>getComputedStyle(el).borderLeftColor)
      assert.equal(cursor,contentInk)
      assert.notEqual(cursor,await section('editor').evaluate(el=>getComputedStyle(el).backgroundColor))
    }
    if (process.env.PINPILOT_UI_SCREENSHOT) await page.screenshot({ path: process.env.PINPILOT_UI_SCREENSHOT, fullPage: true })
    await page.setViewportSize({width:360,height:800})
    assert(await section('grid').evaluate(el=>el.getBoundingClientRect().right <= innerWidth))
    assert.equal(await section('skeleton').locator('.app-skeleton').first().evaluate(el => getComputedStyle(el).animationName), 'app-pulse')
    await page.emulateMedia({ reducedMotion: 'reduce' })
    assert.equal(await section('skeleton').locator('.app-skeleton').first().evaluate(el => getComputedStyle(el).animationName), 'none')
    assert.deepEqual(errors,[])
    await page.close()
  })
  await test('offline preview formats code without requesting the backend formatter URL', async () => {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    const formatter = await readFile(new URL('plugin-ui/v1/formatter.js', publicRoot))
    const fixture = await readFile(new URL('./fixtures/ui-components.html', import.meta.url), 'utf8')
    const sdk = (await readFile(new URL('plugin-ui/v1/sdk.js', publicRoot))).toString('base64')
    const css = (await readFile(new URL('plugin-ui/v1/sdk.css', publicRoot))).toString('base64')
    const html = fixture.replace('/plugin-ui/v1/sdk.js', 'data:text/javascript;base64,' + sdk)
      .replace('/plugin-ui/v1/sdk.css', 'data:text/css;base64,' + css).replace('<script src=', `<script data-pinpilot-formatter="data:text/javascript;base64,${formatter.toString('base64')}" src=`)
    let backendRequests = 0
    await page.route('**/plugin-ui/v1/formatter.js', route => { backendRequests++; return route.abort() })
    await page.route(`http://127.0.0.1:${server.address().port}/`, route => route.fulfill({
      body: html, contentType: 'text/html',
      headers: { 'Content-Security-Policy': pluginPolicy.replace("script-src 'self'", "script-src 'self' data:").replace("style-src 'self'", "style-src 'self' data:") },
    }))
    await page.goto(`http://127.0.0.1:${server.address().port}/`)
    await page.getByTestId('editor').getByRole('button', { name: 'Format', exact: true }).click()
    await page.waitForFunction(() => fixture.code.includes('a: 1'))
    await page.getByTestId('python').getByRole('button', { name: 'Format', exact: true }).click()
    await page.waitForFunction(() => fixture.python.includes('x = {'))
    assert.equal(backendRequests, 0)
    assert.deepEqual(errors, [])
    await page.close()
  })

  await test('host Nuxt navigation adapter and modal focus/transition survive the directory move', async () => {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    await page.route('**/api/**', route => {
      const path = new URL(route.request().url()).pathname
      const body = path === '/api/auth/session' ? { authenticated: true, setup_required: false, user: { id: 'admin', username: 'admin' } }
        : path === '/api/board' ? { model: 'mock', name: 'Mock board', gpio_mode: 'mock', devices: [], pins: [], models: [] }
        : path === '/api/plugins' ? { plugins: [], errors: [], retired_timers: [] }
        : path === '/api/settings' ? {} : []
      return route.fulfill({ json: body })
    })
    await page.route('**/socket.io/**', route => route.abort())
    await page.goto(`http://127.0.0.1:${server.address().port}/hardware`)
    await page.waitForFunction(() => document.getElementById('__nuxt')?.__vue_app__?._context.components.PinPilotLink)
    assert.equal(await page.evaluate(() => document.getElementById('__nuxt').__vue_app__._context.components.PinPilotLink.name), 'NuxtLink')
    await page.getByRole('button', { name: 'Search', exact: true }).click()
    await page.locator('[data-app-modal]').waitFor({ state: 'visible' })
    assert.equal(await page.locator('[data-app-modal]').evaluate(el => el.parentElement.id), 'teleports')
    assert.equal(await page.evaluate(() => document.activeElement.getAttribute('role')), 'combobox')
    const animated = await page.evaluate(async () => {
      document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))
      await Promise.resolve()
      await Promise.resolve()
      return !!document.querySelector('.modal-leave-active')
    })
    assert.equal(animated, true, 'Modal should animate when its parent removes it')
    await page.locator('[data-app-modal]').waitFor({ state: 'detached' })
    assert.equal(await page.locator('#__nuxt').evaluate(el => el.inert), false)
    assert.deepEqual(errors, [])
    await page.close()
  })

  await test('plugin uninstall confirmation opens above its details drawer', async () => {
    const page = await browser.newPage({ viewport: { width: 1000, height: 800 } })
    const plugin = { plugin_id: 'test-plugin', name: 'Test plugin', version: '1.0.0', group: 'hardware', builtin: false, devices: [] }
    let uninstallRequests = 0
    await page.route('**/api/**', route => {
      const request = route.request()
      const path = new URL(request.url()).pathname
      if (path === '/api/plugins/test-plugin' && request.method() === 'DELETE') {
        uninstallRequests++
        return route.fulfill({ json: { status: 'ok' } })
      }
      const body = path === '/api/auth/session' ? { authenticated: true, setup_required: false, user: { id: 'admin', username: 'admin' } }
        : path === '/api/board' ? { model: 'mock', name: 'Mock board', gpio_mode: 'mock', devices: [], pins: [], models: [] }
        : path === '/api/plugins' ? { plugins: uninstallRequests ? [] : [plugin], errors: [], retired_timers: [] }
        : path === '/api/settings' ? {} : []
      return route.fulfill({ json: body })
    })
    await page.route('**/socket.io/**', route => route.abort())
    await page.goto(`http://127.0.0.1:${server.address().port}/plugins`)
    const card = page.getByRole('button', { name: /Test plugin v1\.0\.0/ })
    await card.click()
    const drawer = page.getByRole('dialog', { name: 'Test plugin', exact: true })
    const uninstall = drawer.getByRole('button', { name: 'Uninstall plugin', exact: true })
    const confirmation = page.getByRole('dialog', { name: 'Uninstall Test plugin?', exact: true })
    const cancel = confirmation.getByRole('button', { name: 'Cancel', exact: true })

    await uninstall.click()
    await cancel.waitFor()
    assert.equal(await cancel.evaluate(button => button === document.activeElement), true)
    await page.keyboard.press('Escape')
    await confirmation.waitFor({ state: 'hidden' })
    assert.equal(await uninstall.evaluate(button => button === document.activeElement), true)
    assert.equal(uninstallRequests, 0)

    await uninstall.click()
    await cancel.click()
    await confirmation.waitFor({ state: 'hidden' })
    assert.equal(uninstallRequests, 0)

    await uninstall.click()
    await confirmation.getByRole('button', { name: 'Uninstall plugin', exact: true }).click()
    await card.waitFor({ state: 'hidden' })
    await drawer.waitFor({ state: 'hidden' })
    assert.equal(uninstallRequests, 1)
    await page.close()
  })

} finally {
  await browser.close()
  await new Promise(resolve=>server.close(resolve))
}
