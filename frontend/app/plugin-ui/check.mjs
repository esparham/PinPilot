import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'

const sdk = new URL('../../public/plugin-ui/v1/sdk.js', import.meta.url)
const browser = {}
runInNewContext(readFileSync(sdk, 'utf8'), browser, { filename: sdk.pathname })
const { Vue, AppAccordion, AppButton, AppDrawer, AppRadioGroup, AppSelect, AppText } = browser.PinPilotUI
assert.equal(typeof Vue.createApp, 'function')
for (const component of [AppAccordion, AppButton, AppDrawer, AppRadioGroup, AppSelect, AppText]) {
  assert.equal(typeof (component?.render ?? component?.setup), 'function')
}
