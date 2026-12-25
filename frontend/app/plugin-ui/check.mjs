import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const sdk = new URL('../../public/plugin-ui/v1/sdk.js', import.meta.url);
const browser = {};
runInNewContext(readFileSync(sdk, 'utf8'), browser, {
  filename: sdk.pathname,
  contextCodeGeneration: { strings: false, wasm: false },
});

assert.equal(typeof browser.PinPilotUI.Vue.createApp, 'function');
assert.equal(typeof browser.PinPilotUI.useSourcePanel, 'function');
const components = [
  'Accordion',
  'Alert',
  'AspectRatio',
  'Avatar',
  'Badge',
  'Box',
  'Breadcrumb',
  'Button',
  'Card',
  'Checkbox',
  'CheckboxGroup',
  'CodeEditor',
  'DataGrid',
  'Dialog',
  'Divider',
  'Drawer',
  'Dropzone',
  'EmptyState',
  'FileInput',
  'Flex',
  'Form',
  'Grid',
  'Icon',
  'IconButton',
  'Input',
  'Link',
  'List',
  'Loader',
  'Media',
  'Menu',
  'Navbar',
  'Pagination',
  'Popover',
  'Progress',
  'RadioGroup',
  'RangeSlider',
  'ScrollArea',
  'Select',
  'Shell',
  'Sidebar',
  'Skeleton',
  'Spacer',
  'Spinner',
  'Stack',
  'Stat',
  'Stepper',
  'Table',
  'Tabs',
  'Text',
  'Textarea',
  'Timeline',
  'Toast',
  'Toggle',
  'Tooltip',
];
for (const name of components) {
  const component = browser.PinPilotUI['App' + name];
  assert.equal(
    typeof (component?.render ?? component?.setup),
    'function',
    'App' + name,
  );
}

// Exercise the real bundled translator through the iframe message bridge.
const listeners = new Set();
browser.window = {
  parent: {},
  addEventListener: (_name, listener) => listeners.add(listener),
  removeEventListener: (_name, listener) => listeners.delete(listener),
};
browser.document = { documentElement: {} };
const { locale, t, stop } = browser.PinPilotUI.usePluginI18n();
const send = (data) => {
  for (const listener of listeners)
    listener({ source: browser.window.parent, data: { protocol: 2, ...data } });
};
send({
  type: 'init',
  locale: 'de-DE',
  translations: {
    en: {
      greeting: 'Hello {0}',
      fallback: 'English fallback',
      lines: '{count} line | {count} lines',
      'filters.text': 'Text',
    },
    de: { greeting: 'Hallo {0}' },
    fr: { greeting: 'Bonjour {0}' },
  },
});
assert.equal(locale.value, 'de-DE');
assert.equal(t('greeting', ['Pi']), 'Hallo Pi');
assert.equal(t('fallback'), 'English fallback');
assert.equal(t('filters.text'), 'Text');
assert.equal(t('lines', 3), '3 lines');
send({ type: 'locale', locale: 'fr' });
assert.equal(t('greeting', ['Pi']), 'Bonjour Pi');
send({ type: 'locale', locale: 'unknown' });
assert.equal(t('greeting', ['Pi']), 'Hello Pi');
stop();
assert.equal(listeners.size, 0);
