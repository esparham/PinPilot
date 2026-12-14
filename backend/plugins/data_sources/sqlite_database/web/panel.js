'use strict'

const element = id => document.getElementById(id)
const workspace = element('workspace')
const queryPanel = element('query')
const collectionPicker = element('collection-picker')
const fieldInput = element('field')
const comparison = element('comparison')
const valueInput = element('value')
const filterModes = {
  text: ['equals', 'text'],
  contains: ['contains', 'text'],
  number: ['equals', 'number'],
  gt: ['gt', 'number'],
  gte: ['gte', 'number'],
  lt: ['lt', 'number'],
  lte: ['lte', 'number'],
  exists: ['exists', null],
  json: ['equals', 'json'],
}

let locale = 'en'
let storageKey = ''
let ready = false
let available = true
let busy = false
let collection = ''
let collections = []
let backups = []
let fields = new Map()
let rows = []
let applied = null
let cursors = [0]
let nextCursor = null
let sequence = 0
let notice = null
const pending = new Map()

function label(key, ...values) {
  const bundle = messages[locale] || messages.en
  return (key.startsWith('filters.') ? bundle.filters[key.slice(8)] : bundle[key])
    .replace(/\{(\d+)\}/g, (_, index) => String(values[index] ?? ''))
}

function request(type, payload) {
  const id = ++sequence
  return new Promise((resolve, reject) => {
    const timeout = type === 'action' ? setTimeout(() => {
      pending.delete(id)
      reject(new Error(label('operationFailed')))
    }, 75_000) : undefined
    pending.set(id, { resolve, reject, timeout })
    parent.postMessage({ protocol: 2, type, id, ...payload }, '*')
  })
}

function action(name, parameters = {}) {
  return request('action', { action: name, parameters }).then(reply => reply.result)
}

function theme(snapshot) {
  if (!snapshot) return
  const root = document.documentElement
  root.style.colorScheme = snapshot.colorScheme
  for (const [name, color] of Object.entries(snapshot.colors || {})) {
    if (color) root.style.setProperty('--' + name, color)
  }
  if (snapshot.font?.family) root.style.setProperty('--font', snapshot.font.family)
}

function translate() {
  document.documentElement.lang = locale
  document.title = label('records')
  for (const node of document.querySelectorAll('[data-text]')) node.textContent = label(node.dataset.text)
  for (const node of document.querySelectorAll('[data-label]')) node.setAttribute('aria-label', label(node.dataset.label))
  for (const node of document.querySelectorAll('[data-label], [data-placeholder]')) {
    node.placeholder = label(node.dataset.placeholder || node.dataset.label)
  }
  const selected = comparison.value || 'text'
  comparison.replaceChildren(...Object.keys(filterModes).map(mode => new Option(label('filters.' + mode), mode)))
  comparison.value = selected
  element('storage-key').textContent = label('storageKey', storageKey)
  renderFilter()
  renderCollections()
  renderRecords()
  renderBackups()
  renderNotice()
}

function showText(id, text) {
  const node = element(id)
  node.textContent = text
  node.hidden = !text
}

function renderNotice() {
  showText('notice', notice ? label(...notice) : '')
}

function updateAvailability() {
  workspace.disabled = !ready || !available || busy
  collectionPicker.inert = workspace.disabled
  workspace.setAttribute('aria-busy', String(busy))
}

async function run(operation) {
  if (!ready || !available || busy) return
  busy = true
  notice = null
  updateAvailability()
  showText('error', '')
  renderNotice()
  try {
    await operation()
  } catch (error) {
    showText('error', error.message || label('operationFailed'))
  } finally {
    busy = false
    updateAvailability()
    renderNotice()
  }
}

function button(text, click) {
  const node = document.createElement('button')
  node.type = 'button'
  node.textContent = text
  node.addEventListener('click', click)
  return node
}

function renderCollections() {
  collectionPicker.hidden = !collections.length
  element('no-collections').hidden = collections.length > 0
  element('selected-collection').textContent = collection || label('collection')
  const input = element('collection-search')
  input.hidden = collections.length <= 8
  const search = input.hidden ? '' : input.value.trim().toLowerCase()
  const matches = collections.filter(name => name.includes(search))
  element('collections').replaceChildren(...matches.map(name => {
    const node = button(name, () => {
      collectionPicker.open = false
      run(() => chooseCollection(name)).finally(() => element('selected-collection').focus())
    })
    node.className = 'mono'
    node.setAttribute('aria-pressed', String(name === collection))
    return node
  }))
  showText('collection-empty', matches.length ? '' : label(collections.length ? 'noMatchingCollections' : 'noCollections'))
  queryPanel.hidden = !collection
}

function renderFilter() {
  const [, input] = filterModes[comparison.value]
  comparison.disabled = !fieldInput.value
  element('value-field').hidden = input === null
  element('value-label').textContent = label(input === 'json' ? 'filterJson' : 'filterValue')
  valueInput.type = input === 'number' ? 'number' : 'text'
  valueInput.disabled = !fieldInput.value
  valueInput.required = input === 'number' || input === 'json'
}

function queryParameters(value = null) {
  return {
    collection,
    id: element('record-id').value.trim(),
    field: fieldInput.value,
    comparison: filterModes[comparison.value][0],
    filter_value: value,
    limit: Number(element('page-size').value),
  }
}

function parseFilter() {
  const [, input] = filterModes[comparison.value]
  if (!fieldInput.value || input === null) return null
  if (input === 'text') return valueInput.value
  try {
    const value = JSON.parse(valueInput.value, (_, item) => {
      if (typeof item === 'number' && !Number.isFinite(item)) throw new TypeError()
      return item
    })
    if (input === 'number' && typeof value !== 'number') throw new TypeError()
    return value
  } catch {
    throw new Error(label(input === 'number' ? 'invalidNumber' : 'invalidFilter'))
  }
}

function collectFields(records, reset) {
  if (reset) fields = new Map()
  for (const { value } of records) {
    if (!value || typeof value !== 'object' || Array.isArray(value)) continue
    for (const [key, sample] of Object.entries(value)) {
      if (!key || key.length > 160) continue
      const type = typeof sample === 'string' ? 'text' : typeof sample === 'number' ? 'number' : 'json'
      fields.set(key, fields.has(key) && fields.get(key) !== type ? 'json' : type)
    }
  }
  element('fields').replaceChildren(...[...fields.keys()].sort().slice(0, 100).map(name => new Option(name)))
}

function renderRecords() {
  const table = element('rows')
  table.replaceChildren()
  for (const record of rows) {
    const row = table.insertRow()
    row.insertCell().className = 'mono'
    row.cells[0].textContent = record.id
    const code = document.createElement('code')
    const value = JSON.stringify(record.value)
    code.textContent = value.length > 240 ? value.slice(0, 240) + '…' : value
    row.insertCell().append(code)
    row.insertCell().textContent = new Date(record.updated_at).toLocaleString(locale)
    const buttons = document.createElement('div')
    buttons.className = 'actions'
    buttons.append(button(label('edit'), () => editRecord(record.collection, record)),
      button(label('delete'), () => deleteRecord(record)))
    row.insertCell().append(buttons)
  }
  element('results').hidden = !rows.length
  showText('empty', applied && !rows.length ? label('empty') : '')
  element('pagination').hidden = !applied
  element('page').textContent = applied ? label('page', applied.collection, cursors.length) : ''
  element('previous').disabled = cursors.length < 2
  element('next').disabled = nextCursor === null
}

async function loadPage(query, page = [0]) {
  const result = await action('query', { ...query, before: page.at(-1) })
  rows = result.rows
  nextCursor = result.next_cursor
  cursors = page
  applied = query
  if (!query.id && !query.field) collectFields(rows, page.length === 1)
  renderRecords()
}

function resetFilters() {
  fieldInput.value = ''
  valueInput.value = ''
  comparison.value = 'text'
  element('record-id').value = ''
  renderFilter()
}

async function chooseCollection(name = collections[0] || '') {
  collection = name
  rows = []
  applied = null
  cursors = [0]
  nextCursor = null
  collectFields([], true)
  resetFilters()
  renderCollections()
  renderRecords()
  if (name) await loadPage(queryParameters())
}

async function loadCollections() {
  collections = (await action('collections')).collections
  renderCollections()
}

async function refresh() {
  await loadCollections()
  if (applied && collections.includes(collection)) await loadPage(applied)
  else await chooseCollection()
}

function confirm(title, description, acceptLabel) {
  const dialog = element('confirm')
  element('confirm-title').textContent = title
  element('confirm-description').textContent = description
  element('confirm-action').textContent = acceptLabel
  dialog.returnValue = 'cancel'
  return new Promise(resolve => {
    dialog.addEventListener('close', () => resolve(dialog.returnValue === 'accept'), { once: true })
    dialog.showModal()
  })
}

function editRecord(name, record) {
  return run(async () => {
    const reply = await request('editJson', {
      title: label(record ? 'editRecord' : 'addRecord'),
      value: record ? JSON.stringify(record.value, null, 2) : '{\n  \n}',
    })
    if (!reply.accepted) return
    const parameters = { collection: name, value: reply.value }
    if (record) {
      parameters.id = record.id
      parameters.version = record.version
    }
    await action(record ? 'update' : 'insert', parameters)
    notice = ['saved']
    await loadCollections()
    if (record && applied) await loadPage(applied, cursors)
    else {
      element('collection-search').value = ''
      await chooseCollection(name)
    }
  })
}

async function deleteRecord(record) {
  if (!await confirm(label('deleteRecord'), label('deletePrompt', record.id), label('delete'))) return
  return run(async () => {
    await action('delete', { collection: record.collection, id: record.id, version: record.version })
    notice = ['deleted']
    await loadCollections()
    if (!collections.includes(collection)) await chooseCollection()
    else if (applied) {
      await loadPage(applied, cursors)
      if (!rows.length && cursors.length > 1) await loadPage(applied, cursors.slice(0, -1))
    }
  })
}

function renderBackups() {
  element('backups').replaceChildren(...backups.map(name => {
    const item = document.createElement('li')
    const filename = document.createElement('code')
    filename.textContent = name
    item.append(filename, button(label('restore'), () => restoreBackup(name)))
    return item
  }))
  element('backup-empty').hidden = backups.length > 0
}

async function loadBackups() {
  backups = (await action('list_backups')).backups
  renderBackups()
}

async function restoreBackup(name) {
  if (!await confirm(label('restoreBackup'), label('restorePrompt', name), label('restore'))) return
  return run(async () => {
    const result = await action('restore', { name })
    notice = ['restored', result.backup]
    await loadCollections()
    await chooseCollection(collections.includes(collection) ? collection : undefined)
    await loadBackups()
  })
}

function newCollection() {
  const name = element('collection-name')
  name.value = ''
  element('collection-dialog').showModal()
  name.focus()
}

function continueCollection() {
  const name = element('collection-name')
  if (!name.reportValidity()) return
  element('collection-dialog').close()
  editRecord(name.value)
}

function search() {
  if (!element('page-size').reportValidity() || !valueInput.reportValidity()) return
  run(() => loadPage(queryParameters(parseFilter())))
}

function onEnter(event, handler) {
  if (event.key !== 'Enter' || event.isComposing || !(event.target instanceof HTMLInputElement)) return
  event.preventDefault()
  handler()
}

element('refresh').addEventListener('click', () => run(refresh))
element('collection-search').addEventListener('input', renderCollections)
document.addEventListener('pointerdown', event => {
  if (!collectionPicker.contains(event.target)) collectionPicker.open = false
})
collectionPicker.addEventListener('keydown', event => {
  if (event.key !== 'Escape' || !collectionPicker.open) return
  event.preventDefault()
  collectionPicker.open = false
  element('selected-collection').focus()
})
element('new-collection').addEventListener('click', newCollection)
element('cancel-collection').addEventListener('click', () => element('collection-dialog').close())
element('add-record').addEventListener('click', () => collection ? editRecord(collection) : newCollection())
element('continue-collection').addEventListener('click', continueCollection)
element('collection-name').addEventListener('keydown', event => onEnter(event, continueCollection))
element('cancel-confirm').addEventListener('click', () => element('confirm').close('cancel'))
element('confirm-action').addEventListener('click', () => element('confirm').close('accept'))
fieldInput.addEventListener('input', () => {
  comparison.value = fields.get(fieldInput.value) || 'text'
  renderFilter()
})
comparison.addEventListener('change', renderFilter)
element('run-query').addEventListener('click', search)
queryPanel.addEventListener('keydown', event => onEnter(event, search))
element('clear').addEventListener('click', () => run(() => {
  resetFilters()
  return loadPage(queryParameters())
}))
element('previous').addEventListener('click', () => run(() => loadPage(applied, cursors.slice(0, -1))))
element('next').addEventListener('click', () => run(() => loadPage(applied, [...cursors, nextCursor])))
element('backup').addEventListener('click', () => run(async () => {
  const result = await action('backup')
  notice = ['backupCreated', result.backup]
  await loadBackups()
}))

window.addEventListener('message', event => {
  if (event.source !== parent || event.data?.protocol !== 2) return
  const reply = event.data
  if (reply.type === 'init') {
    locale = reply.locale?.split('-')[0] || 'en'
    storageKey = reply.options.storage_key
    theme(reply.theme)
    translate()
    ready = true
    updateAvailability()
    run(async () => { await refresh(); await loadBackups() })
  } else if (reply.type === 'theme') {
    theme(reply.theme)
  } else if (reply.type === 'locale') {
    locale = reply.locale?.split('-')[0] || 'en'
    translate()
  } else if (reply.type === 'state') {
    const wasUnavailable = !available
    available = reply.state.available !== false
    updateAvailability()
    if (wasUnavailable && available && !applied) run(async () => { await refresh(); await loadBackups() })
  } else if (['actionResult', 'editJsonResult', 'error'].includes(reply.type) && pending.has(reply.id)) {
    const { resolve, reject, timeout } = pending.get(reply.id)
    clearTimeout(timeout)
    pending.delete(reply.id)
    if (reply.type === 'error') reject(new Error(reply.message))
    else resolve(reply)
  }
})
translate()
