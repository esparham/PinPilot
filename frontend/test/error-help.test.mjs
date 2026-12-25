import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync } from 'node:fs'
import { apiErrorMessage, errorHelpKind } from '../app/utils/errorHelp.ts'

test('hardware failures suggest relevant recovery steps', () => {
  for (const [message, kind] of [
    ["The platform library 'gpiod' was not found. To install, try typing: /opt/pinpilot/.venv/bin/python -m pip install 'gpiod>=2.2.2,<3'", 'gpiod'],
    ['GPIO2 has a physical pull-up resistor', 'pull'],
    ['GPIO busy', 'busy'],
    ["[Errno 2] No such file or directory: '/dev/i2c-1'", 'i2c'],
    ["[Errno 2] No such file or directory: '/dev/spidev0.0'", 'spi'],
    ["Permission denied: '/dev/i2c-1'", 'permissions'],
    ['[Errno 121] Remote I/O error', 'wiring'],
    ['Plugin worker interrupted open', 'worker'],
    ['Unexpected failure', 'unknown'],
  ]) assert.equal(errorHelpKind(message), kind, message)
  for (const locale of ['en', 'de']) {
    const labels = JSON.parse(readFileSync(new URL(`../i18n/locales/${locale}.json`, import.meta.url))).errorHelp
    for (const key of ['gpiod', 'pull', 'busy', 'i2c', 'spi', 'permissions', 'wiring', 'worker', 'unknown', 'title', 'documentation', 'diagnostics', 'dismiss']) {
      assert.ok(labels[key], `${locale}: ${key}`)
    }
  }
})

test('server and validation details remain readable', () => {
  assert.equal(apiErrorMessage({ data: { detail: 'GPIO busy' } }, 'Failed'), 'GPIO busy')
  assert.equal(apiErrorMessage({ data: { detail: [{ loc: ['body', 'pins', 0], msg: 'Must be an integer' }] } }, 'Failed'), 'pins.0: Must be an integer')
  assert.equal(apiErrorMessage({ message: 'Network unavailable' }, 'Failed'), 'Network unavailable')
  assert.equal(apiErrorMessage({}, 'Failed'), 'Failed')
})
