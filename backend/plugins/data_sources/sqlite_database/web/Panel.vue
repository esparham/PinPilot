<script setup>
import { computed, nextTick, onBeforeUnmount, reactive, ref } from 'vue'
import messages from './messages.json'

const { AppAlert, AppToast, AppButton, AppDialog, AppEmptyState, AppForm, AppInput, AppSelect, onPanelMessage, sendPanelMessage } = window.PinPilotUI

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

const controls = reactive({ locale: 'en', collection: '', collections: [], search: '', comparison: 'text' })
const storageKey = ref('')
const ready = ref(false)
const available = ref(true)
const busy = ref(false)
const backups = ref([])
const fields = ref(new Map())
const rows = ref([])
const applied = ref(null)
const cursors = ref([0])
const nextCursor = ref(null)
const notice = ref(null)
const errorText = ref('')
const filter = reactive({ field: '', value: '', id: '', limit: 25 })
const inputType = computed(() => filterModes[controls.comparison][1])
const disabled = computed(() => !ready.value || !available.value || busy.value)
const collections = computed(() => controls.collections.map(name => ({ value: name, label: name })))
const matches = computed(() => collections.value.length > 8
  ? collections.value.filter(option => option.value.toLowerCase().includes(controls.search.trim().toLowerCase()))
  : undefined)
const fieldNames = computed(() => [...fields.value.keys()].sort().slice(0, 100))
const queryForm = ref(null)
const collectionOpen = ref(false)
const newCollectionName = ref('')
const collectionName = ref(null)
const confirmOpen = ref(false)
const confirmation = ref(null)
let sequence = 0
const pending = new Map()

function label(key, ...values) {
  const bundle = messages[controls.locale] || messages.en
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
    sendPanelMessage(type, { id, ...payload })
  })
}

function action(name, parameters = {}) {
  return request('action', { action: name, parameters }).then(reply => reply.result)
}

async function run(operation) {
  if (disabled.value) return
  busy.value = true
  notice.value = null
  errorText.value = ''
  try {
    await operation()
  } catch (error) {
    errorText.value = error.message || label('operationFailed')
  } finally {
    busy.value = false
  }
}

function comparisonOptions() {
  return Object.keys(filterModes).map(value => ({ value, label: label('filters.' + value) }))
}

function queryParameters(value = null) {
  return {
    collection: controls.collection,
    id: filter.id.trim(),
    field: filter.field,
    comparison: filterModes[controls.comparison][0],
    filter_value: value,
    limit: Number(filter.limit),
  }
}

function parseFilter() {
  const [, input] = filterModes[controls.comparison]
  if (!filter.field || input === null) return null
  if (input === 'text') return String(filter.value)
  try {
    const value = JSON.parse(String(filter.value), (_, item) => {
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
  if (reset) fields.value = new Map()
  for (const { value } of records) {
    if (!value || typeof value !== 'object' || Array.isArray(value)) continue
    for (const [key, sample] of Object.entries(value)) {
      if (!key || key.length > 160) continue
      const type = typeof sample === 'string' ? 'text' : typeof sample === 'number' ? 'number' : 'json'
      fields.value.set(key, fields.value.has(key) && fields.value.get(key) !== type ? 'json' : type)
    }
  }
}

function recordPreview(record) {
  const value = JSON.stringify(record.value)
  return value.length > 240 ? value.slice(0, 240) + '…' : value
}

async function loadPage(query, page = [0]) {
  const result = await action('query', { ...query, before: page.at(-1) })
  rows.value = result.rows
  nextCursor.value = result.next_cursor
  cursors.value = page
  applied.value = query
  if (!query.id && !query.field) collectFields(rows.value, page.length === 1)
}

function resetFilters() {
  filter.field = ''
  filter.value = ''
  controls.comparison = 'text'
  filter.id = ''
}

async function chooseCollection(name = controls.collections[0] || '') {
  controls.collection = name
  controls.search = ''
  rows.value = []
  applied.value = null
  cursors.value = [0]
  nextCursor.value = null
  collectFields([], true)
  resetFilters()
  if (name) await loadPage(queryParameters())
}

async function loadCollections() {
  controls.collections = (await action('collections')).collections
}

async function refresh() {
  await loadCollections()
  if (applied.value && controls.collections.includes(controls.collection)) await loadPage(applied.value)
  else await chooseCollection()
}

async function confirm(title, description, acceptLabel) {
  return new Promise(resolve => {
    confirmation.value = { title, description, acceptLabel, resolve }
    confirmOpen.value = true
  })
}

function finishConfirmation(accepted = false) {
  confirmation.value?.resolve(accepted)
  confirmOpen.value = false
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
    notice.value = ['saved']
    await loadCollections()
    if (record && applied.value) await loadPage(applied.value, cursors.value)
    else await chooseCollection(name)
  })
}

async function deleteRecord(record) {
  if (!await confirm(label('deleteRecord'), label('deletePrompt', record.id), label('delete'))) return
  return run(async () => {
    await action('delete', { collection: record.collection, id: record.id, version: record.version })
    notice.value = ['deleted']
    await loadCollections()
    if (!controls.collections.includes(controls.collection)) await chooseCollection()
    else if (applied.value) {
      await loadPage(applied.value, cursors.value)
      if (!rows.value.length && cursors.value.length > 1) await loadPage(applied.value, cursors.value.slice(0, -1))
    }
  })
}

async function loadBackups() {
  backups.value = (await action('list_backups')).backups
}

async function restoreBackup(name) {
  if (!await confirm(label('restoreBackup'), label('restorePrompt', name), label('restore'))) return
  return run(async () => {
    const result = await action('restore', { name })
    notice.value = ['restored', result.backup]
    await loadCollections()
    await chooseCollection(controls.collections.includes(controls.collection) ? controls.collection : undefined)
    await loadBackups()
  })
}

async function removeBackup(name) {
  if (!await confirm(label('removeBackup'), label('removeBackupPrompt', name), label('remove'))) return
  return run(async () => {
    await action('remove_backup', { name })
    notice.value = ['backupRemoved', name]
    await loadBackups()
  })
}

async function newCollection() {
  newCollectionName.value = ''
  collectionOpen.value = true
  await nextTick()
  collectionName.value?.focus()
}

function continueCollection() {
  collectionOpen.value = false
  editRecord(newCollectionName.value)
}

function search() {
  if (!queryForm.value?.reportValidity()) return
  run(() => loadPage(queryParameters(parseFilter())))
}

function clear() {
  return run(() => {
    resetFilters()
    return loadPage(queryParameters())
  })
}

function backup() {
  return run(async () => {
    const result = await action('backup')
    notice.value = ['backupCreated', result.backup]
    await loadBackups()
  })
}

function onEnter(event, handler) {
  if (event.defaultPrevented || event.key !== 'Enter' || event.isComposing || !(event.target instanceof HTMLInputElement)) return
  event.preventDefault()
  handler()
}

function receive(reply) {
  if (reply.type === 'init') {
    controls.locale = reply.locale?.split('-')[0] || 'en'
    document.title = label('records')
    storageKey.value = reply.options.storage_key
    ready.value = true
    run(async () => { await refresh(); await loadBackups() })
  } else if (reply.type === 'locale') {
    controls.locale = reply.locale?.split('-')[0] || 'en'
    document.title = label('records')
  } else if (reply.type === 'state') {
    const wasUnavailable = !available.value
    available.value = reply.state.available !== false
    if (wasUnavailable && available.value && !applied.value) run(async () => { await refresh(); await loadBackups() })
  } else if (['actionResult', 'editJsonResult', 'error'].includes(reply.type) && pending.has(reply.id)) {
    const { resolve, reject, timeout } = pending.get(reply.id)
    clearTimeout(timeout)
    pending.delete(reply.id)
    if (reply.type === 'error') reject(new Error(reply.message))
    else resolve(reply)
  }
}

const stop = onPanelMessage(receive)
onBeforeUnmount(() => {
  stop()
  for (const { timeout } of pending.values()) clearTimeout(timeout)
  pending.clear()
})
// Native form submission is blocked by the plugin sandbox.
function submitPanelForm(event, task) {
  if (event instanceof KeyboardEvent && (!(event.target instanceof HTMLInputElement) || event.isComposing)) return
  event.preventDefault()
  if (event.currentTarget.closest('form')?.reportValidity()) task()
}
</script>

<template>
  <AppAlert v-if="!available" urgent :message="label('unavailable')" class="workspace-alert" />
  <fieldset id="workspace" :disabled="disabled" :aria-busy="busy">
    <section>
      <header>
        <div><h1>{{ label('records') }}</h1><p class="muted">{{ label('storageKey', storageKey) }}</p></div>
        <div class="actions">
          <AppButton @click="newCollection">{{ label('newCollection') }}</AppButton>
          <AppButton variant="primary" @click="controls.collection ? editRecord(controls.collection) : newCollection()">{{ label('addRecord') }}</AppButton>
        </div>
      </header>
      <div class="record-tools">
        <div class="box">
          <header><h2>{{ label('collections') }}</h2><AppButton @click="run(refresh)">{{ label('refreshCollections') }}</AppButton></header>
          <AppSelect v-if="collections.length" v-model:search="controls.search" :model-value="controls.collection"
            class="mono" :label="label('collection')" :options="collections" :search-options="matches"
            :disabled="disabled" :placeholder="label(matches ? 'searchCollections' : 'collection')"
            :empty-search-label="label('noMatchingCollections')" @change="name => run(() => chooseCollection(name))" />
          <AppEmptyState v-else :description="label('noCollections')" />
        </div>
        <AppForm v-if="controls.collection" ref="queryForm" class="box" @submit.prevent @keydown="onEnter($event, search)">
          <h2>{{ label('filter') }}</h2>
          <div class="fields">
            <label><span class="field-label">{{ label('field') }}</span>
              <AppInput v-model="filter.field" class="mono" list="fields" maxlength="160" autocomplete="off"
                :placeholder="label('fieldPlaceholder')" @input="controls.comparison = fields.get($event.target.value) || 'text'" />
              <datalist id="fields"><option v-for="name in fieldNames" :key="name" :value="name" /></datalist>
            </label>
            <div><span class="field-label">{{ label('comparison') }}</span>
              <AppSelect v-model="controls.comparison" :options="comparisonOptions()" :label="label('comparison')" :disabled="disabled || !filter.field" />
            </div>
            <label v-if="inputType !== null"><span class="field-label">{{ label(inputType === 'json' ? 'filterJson' : 'filterValue') }}</span>
              <AppInput v-model="filter.value" class="mono" :type="inputType === 'number' ? 'number' : 'text'"
                step="any" :required="inputType === 'number' || inputType === 'json'" :disabled="!filter.field" />
            </label>
          </div>
          <details>
            <summary>{{ label('queryOptions') }}</summary>
            <div class="fields options">
              <label><span class="field-label">{{ label('recordId') }}</span><AppInput v-model="filter.id" class="mono" maxlength="32" /></label>
              <label><span class="field-label">{{ label('pageSize') }}</span>
                <AppInput v-model="filter.limit" type="number" min="1" max="100" required />
              </label>
            </div>
          </details>
          <div class="actions end">
            <AppButton @click="clear">{{ label('clearFilters') }}</AppButton>
            <AppButton variant="primary" @click="search">{{ label('query') }}</AppButton>
          </div>
        </AppForm>
      </div>
      <AppAlert v-if="errorText" urgent :message="errorText" />
      <AppToast v-if="notice" :key="notice" :message="label(...notice)" :duration="3500" @dismiss="notice = null" />
      <AppEmptyState v-if="applied && !rows.length" :description="label('empty')" />
      <div v-if="rows.length" class="table-wrap">
        <table>
          <thead><tr>
            <th scope="col">{{ label('recordId') }}</th><th scope="col">{{ label('jsonValue') }}</th><th scope="col">{{ label('updated') }}</th>
            <th scope="col"><span class="sr-only">{{ label('action') }}</span></th>
          </tr></thead>
          <tbody><tr v-for="record in rows" :key="record.id">
            <td class="mono">{{ record.id }}</td><td><code>{{ recordPreview(record) }}</code></td>
            <td>{{ new Date(record.updated_at).toLocaleString(controls.locale) }}</td>
            <td><div class="actions">
              <AppButton @click="editRecord(record.collection, record)">{{ label('edit') }}</AppButton>
              <AppButton @click="deleteRecord(record)">{{ label('delete') }}</AppButton>
            </div></td>
          </tr></tbody>
        </table>
      </div>
      <footer v-if="applied">
        <span class="muted">{{ label('page', applied.collection, cursors.length) }}</span>
        <div class="actions">
          <AppButton :disabled="cursors.length < 2" @click="run(() => loadPage(applied, cursors.slice(0, -1)))">{{ label('previous') }}</AppButton>
          <AppButton :disabled="nextCursor === null" @click="run(() => loadPage(applied, [...cursors, nextCursor]))">{{ label('next') }}</AppButton>
        </div>
      </footer>
    </section>
    <section>
      <header>
        <div><h2>{{ label('backups') }}</h2><p class="muted">{{ label('backupPolicy') }}</p></div>
        <AppButton @click="backup">{{ label('createBackup') }}</AppButton>
      </header>
      <ul v-if="backups.length" class="backups">
        <li v-for="name in backups" :key="name">
          <code>{{ name }}</code>
          <div class="actions">
            <AppButton @click="restoreBackup(name)">{{ label('restore') }}</AppButton>
            <AppButton @click="removeBackup(name)">{{ label('remove') }}</AppButton>
          </div>
        </li>
      </ul>
      <p v-else class="muted">{{ label('noBackups') }}</p>
    </section>
  </fieldset>
  <AppDialog v-model:open="collectionOpen" :label="label('newCollection')">
    <form class="dialog-body" @submit.prevent @keydown.enter="submitPanelForm($event, continueCollection)">
      <h2 id="collection-title">{{ label('newCollection') }}</h2>
      <label><span class="field-label">{{ label('collection') }}</span>
        <AppInput ref="collectionName" v-model="newCollectionName" class="mono" pattern="[a-z0-9][a-z0-9_\-]{0,62}" maxlength="63" autocomplete="off" required />
      </label>
      <div class="actions end">
        <AppButton @click="collectionOpen = false">{{ label('cancel') }}</AppButton>
        <AppButton variant="primary" @click="submitPanelForm($event, continueCollection)">{{ label('continue') }}</AppButton>
      </div>
    </form>
  </AppDialog>
  <AppDialog v-model:open="confirmOpen" alert :label="confirmation?.title || label('delete')" @dismiss="finishConfirmation(false)">
    <div v-if="confirmation" class="dialog-body">
      <h2 id="confirm-title">{{ confirmation.title }}</h2><p id="confirm-description">{{ confirmation.description }}</p>
      <div class="actions end">
        <AppButton @click="finishConfirmation(false)">{{ label('cancel') }}</AppButton>
        <AppButton variant="danger" @click="finishConfirmation(true)">{{ confirmation.acceptLabel }}</AppButton>
      </div>
    </div>
  </AppDialog>
</template>

<style>
[hidden] { display: none !important; }
body { margin: 0; padding: 1rem; color: var(--pp-text); background: var(--pp-dialog);}
.workspace-alert { margin-bottom: .85rem; }
#workspace { min-width: 0; border: 0; margin: 0; padding: 0; }
#workspace, section, .dialog-body, .box { display: grid; gap: .85rem; }
section, .box { min-width: 0; padding: 1rem; border: 1px solid var(--pp-line); border-radius: .8rem; }
section { background: var(--pp-panel); }
header, footer, .actions { display: flex; flex-wrap: wrap; align-items: center; gap: .55rem; }
header, footer { justify-content: space-between; }
header > div:first-child { min-width: 0; }
.end { justify-content: flex-end; }
h1, h2, p { margin: 0; }
h1 { font-size: 1.2rem; }
h2 { font-size: 1rem; }
p { overflow-wrap: anywhere; }
header p { margin-top: .25rem; }
.muted, summary { color: var(--pp-mutedText); }
.muted, table { font-size: .9rem; }
.notice { color: var(--pp-accent); }
.error, .danger { color: light-dark(#9e241e, #fda4af); }
.field-control { background: var(--pp-input); margin-top: 0; }
.fields { display: grid; gap: .65rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr)); }
.fields.options { margin-top: .65rem; max-width: 34rem; }
label { display: grid; align-content: start; gap: .3rem; }
summary { cursor: pointer; }
.mono, code { font-family: ui-monospace, monospace; }
.record-tools { display: grid; align-items: stretch; gap: .85rem; grid-template-columns: minmax(12rem, 1fr) minmax(0, 3fr); }
.record-tools > .box { align-content: start; }
@media (max-width: 44rem) { .record-tools { grid-template-columns: minmax(0, 1fr); } }
.record-tools .app-select-menu span { overflow-wrap: anywhere; }
.table-wrap { overflow: auto; border: 1px solid var(--pp-line); border-radius: .6rem; }
table { width: 100%; min-width: 34rem; border-collapse: collapse; text-align: left; }
th, td { padding: .55rem; border-bottom: 1px solid var(--line); vertical-align: middle; }
td code { overflow-wrap: anywhere; white-space: pre-wrap; }
td .actions { justify-content: flex-end; }
.backups { display: grid; gap: .4rem; margin: 0; padding: 0; list-style: none; }
.backups li { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .5rem; }
.backups code { overflow-wrap: anywhere; }
dialog { width: min(28rem, calc(100% - 2rem)); border: 1px solid var(--pp-line); border-radius: .8rem; background: var(--pp-dialog); color: var(--pp-text); padding: 1rem; }
dialog::backdrop { background: #0008; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }

[data-density="compact"] :is(section, .box) { padding: .7rem; }
</style>
