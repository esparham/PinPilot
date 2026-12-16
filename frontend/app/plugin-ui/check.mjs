import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'

const sdk = new URL('../../public/plugin-ui/v1/sdk.js', import.meta.url)
const browser = {}
runInNewContext(readFileSync(sdk, 'utf8'), browser, { filename: sdk.pathname })

assert.equal(typeof browser.PinPilotUI.Vue.createApp, 'function')
const components = [
  'Accordion', 'Alert', 'AspectRatio', 'Avatar', 'Badge', 'Box', 'Breadcrumb', 'Button', 'Card',
  'Checkbox', 'CheckboxGroup', 'CodeEditor', 'DataGrid', 'Dialog', 'Divider', 'Drawer', 'Dropzone', 'EmptyState',
  'FileInput', 'Flex', 'Form', 'Grid', 'Icon', 'IconButton', 'Input', 'Link', 'List', 'Loader', 'Media', 'Menu',
  'Navbar', 'Pagination', 'Popover', 'Progress', 'RadioGroup', 'RangeSlider', 'ScrollArea', 'Select',
  'Shell', 'Sidebar', 'Skeleton', 'Spacer', 'Spinner', 'Stack', 'Stat', 'Stepper',
  'Table', 'Tabs', 'Text', 'Textarea', 'Timeline', 'Toast', 'Toggle', 'Tooltip',
]
for (const name of components) {
  const component = browser.PinPilotUI['App' + name]
  assert.equal(typeof (component?.render ?? component?.setup), 'function', 'App' + name)
}
