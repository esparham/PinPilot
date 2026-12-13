import assert from 'node:assert/strict'
import { test } from 'node:test'
import { isPythonBindings, pluginTemplate, pythonBindings, pythonBindingsFile, updatePythonBindings } from '../app/utils/pluginDevelopment.ts'

test('starter bindings follow manifest action names and survive a copied device kind', () => {
  const { files } = pluginTemplate(false)
  const binding = files[pythonBindingsFile]
  assert.ok(isPythonBindings(binding))
  const manifest = JSON.parse(String(files['plugin.json']))
  const device = manifest.devices[0]
  assert.equal(pythonBindings(manifest), binding)

  device.runtime_kind = device.kind
  device.kind = 'copied_message_source'
  assert.equal(pythonBindings(manifest), binding)

  device.actions.push({ name: 'reset' })
  assert.ok(pythonBindings(manifest)?.includes('["read","reset"]'))

  device.actions.push({ name: 'invalid-action' })
  assert.equal(pythonBindings(manifest), null)
})

test('regeneration updates the action table and preserves Python edits', () => {
  const { files } = pluginTemplate(false)
  const original = String(files[pythonBindingsFile])
  const edited = original
    .replace('return handler(parameters)', 'return handler(parameters)  # Keep this edit')
    .replace('["read"]', '[ "read", ]')
  assert.equal(updatePythonBindings(edited, original), edited)

  const manifest = JSON.parse(String(files['plugin.json']))
  manifest.devices[0].actions.push({ name: 'reset' })
  const regenerated = updatePythonBindings(edited, pythonBindings(manifest)!)
  assert.equal(regenerated, original
    .replace('["read"]', '["read","reset"]')
    .replace('return handler(parameters)', 'return handler(parameters)  # Keep this edit'))

  assert.equal(updatePythonBindings(edited.replace('ACTIONS =', 'CUSTOM_ACTIONS ='), original), null)
  const missingBrace = edited.replace('\n}\n', '\nCUSTOM_ACTIONS = {"custom": []}\n')
  assert.equal(updatePythonBindings(missingBrace, original), null)
})
