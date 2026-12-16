<script setup>
import { computed, onBeforeUnmount, reactive, ref } from 'vue'
import messagesBundle from './messages.json'

const {
  AppAlert,
  AppBadge,
  AppButton,
  AppCheckbox,
  AppDialog,
  AppDivider,
  AppEmptyState,
  AppIconButton,
  AppInput,
  AppLoader,
  AppText,
  AppTextarea,
  onPanelMessage,
  sendPanelMessage,
} = window.PinPilotUI

const locale = ref('en')
const ready = ref(false)
const available = ref(true)
const busy = ref(false)
const loadingMessage = ref(false)
const account = reactive({ email: '', provider: 'gmail', defaultFolder: 'INBOX' })
const folders = ref([])
const activeFolder = ref('INBOX')
const searchQuery = ref('')
const unreadOnly = ref(false)
const page = ref(1)
const total = ref(0)
const unreadCount = ref(0)
const hasMore = ref(false)
const mailList = ref([])
const selectedUid = ref('')
const selectedMessage = ref(null)
const bodyMode = ref('plain')
const notice = ref('')
const errorText = ref('')

const composeOpen = ref(false)
const deleteOpen = ref(false)
const showCcBcc = ref(false)
const deletePermanent = ref(false)
const compose = reactive({
  mode: 'new',
  to: '',
  cc: '',
  bcc: '',
  subject: '',
  body: '',
  isHtml: false,
  inReplyTo: '',
  references: '',
})

let sequence = 0
const pending = new Map()

const disabled = computed(() => !ready.value || !available.value || busy.value)

function t(key, ...values) {
  const dict = messagesBundle[locale.value] || messagesBundle.en
  const text = dict[key] || messagesBundle.en[key] || key
  return text.replace(/\{(\d+)\}/g, (_, idx) => String(values[Number(idx)] ?? ''))
}

function request(type, payload) {
  const id = ++sequence
  return new Promise((resolve, reject) => {
    const timeout = type === 'action' ? setTimeout(() => {
      pending.delete(id)
      reject(new Error(t('operationFailed')))
    }, 60_000) : undefined
    pending.set(id, { resolve, reject, timeout })
    sendPanelMessage(type, { id, ...payload })
  })
}

function action(name, parameters = {}) {
  return request('action', { action: name, parameters }).then(reply => reply.result)
}

async function run(task) {
  if (disabled.value) return
  busy.value = true
  notice.value = ''
  errorText.value = ''
  try {
    await task()
  } catch (err) {
    errorText.value = err?.message || t('operationFailed')
  } finally {
    busy.value = false
  }
}

function sanitizeHtml(raw) {
  if (!raw) return ''
  const doc = new DOMParser().parseFromString(raw, 'text/html')
  const blocked = doc.querySelectorAll('script, style, iframe, object, embed, link, meta, base')
  blocked.forEach(node => node.remove())
  for (const el of doc.body.querySelectorAll('*')) {
    for (const attr of [...el.attributes]) {
      const name = attr.name.toLowerCase()
      const val = attr.value.trim().toLowerCase()
      if (name.startsWith('on') || ((name === 'href' || name === 'src') && val.startsWith('javascript:'))) {
        el.removeAttribute(attr.name)
      }
    }
    if (el.tagName === 'A') {
      el.setAttribute('target', '_blank')
      el.setAttribute('rel', 'noopener noreferrer')
    }
  }
  return doc.body.innerHTML
}

const safeHtml = computed(() => sanitizeHtml(selectedMessage.value?.html_body || ''))

function formatDate(iso) {
  if (!iso) return ''
  const parsed = new Date(iso)
  if (Number.isNaN(parsed.getTime())) return iso
  return parsed.toLocaleString(locale.value, { dateStyle: 'medium', timeStyle: 'short' })
}

function formatSize(bytes) {
  if (!bytes || bytes < 1024) return `${bytes || 0} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

async function loadFolders() {
  const result = await action('list_folders')
  folders.value = result.folders || []
}

async function loadMessages(targetPage = 1) {
  const result = await action('list_messages', {
    folder: activeFolder.value,
    search: searchQuery.value.trim(),
    unread_only: unreadOnly.value,
    limit: 25,
    page: targetPage,
  })
  mailList.value = result.messages || []
  total.value = result.total || 0
  unreadCount.value = result.unread_count || 0
  page.value = result.page || targetPage
  hasMore.value = Boolean(result.has_more)
}

async function refreshAll() {
  await run(async () => {
    await loadFolders()
    await loadMessages(1)
  })
}

async function selectFolder(name) {
  if (disabled.value || name === activeFolder.value) return
  activeFolder.value = name
  selectedUid.value = ''
  selectedMessage.value = null
  await run(() => loadMessages(1))
}

async function openMessage(item) {
  if (disabled.value) return
  selectedUid.value = item.uid
  loadingMessage.value = true
  errorText.value = ''
  try {
    const result = await action('read_message', {
      folder: activeFolder.value,
      uid: item.uid,
      mark_read: true,
    })
    selectedMessage.value = result.message
    bodyMode.value = result.message?.text_body ? 'plain' : 'html'
    if (!item.seen) {
      item.seen = true
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    }
  } catch (err) {
    errorText.value = err?.message || t('operationFailed')
  } finally {
    loadingMessage.value = false
  }
}

async function toggleFlag(item, field) {
  const nextVal = !item[field]
  await run(async () => {
    const res = await action('update_flags', {
      folder: activeFolder.value,
      uid: item.uid,
      [field]: nextVal,
    })
    item.seen = res.seen
    item.flagged = res.flagged
    if (selectedMessage.value?.uid === item.uid) {
      selectedMessage.value.seen = res.seen
      selectedMessage.value.flagged = res.flagged
    }
    if (field === 'seen') {
      unreadCount.value = Math.max(0, unreadCount.value + (res.seen ? -1 : 1))
    }
  })
}

async function testConn() {
  await run(async () => {
    const res = await action('test_connection')
    notice.value = t('connectionOk', res.email_address || account.email)
  })
}

function openCompose(mode = 'new') {
  compose.mode = mode
  compose.bcc = ''
  compose.isHtml = false
  showCcBcc.value = false
  if (mode === 'new' || !selectedMessage.value) {
    compose.to = ''
    compose.cc = ''
    compose.subject = ''
    compose.body = ''
    compose.inReplyTo = ''
    compose.references = ''
  } else {
    const msg = selectedMessage.value
    const quoteHeader = `\n\n--- ${formatDate(msg.date)} · ${msg.from} ---\n`
    const quoted = quoteHeader + (msg.text_body || '')
    if (mode === 'reply') {
      compose.to = msg.from || ''
      compose.cc = ''
      compose.subject = msg.subject.toLowerCase().startsWith('re:') ? msg.subject : `Re: ${msg.subject}`
      compose.body = quoted
      compose.inReplyTo = msg.message_id || ''
      compose.references = [msg.references, msg.message_id].filter(Boolean).join(' ')
    } else if (mode === 'replyAll') {
      compose.to = msg.from || ''
      compose.cc = msg.cc || ''
      showCcBcc.value = Boolean(compose.cc)
      compose.subject = msg.subject.toLowerCase().startsWith('re:') ? msg.subject : `Re: ${msg.subject}`
      compose.body = quoted
      compose.inReplyTo = msg.message_id || ''
      compose.references = [msg.references, msg.message_id].filter(Boolean).join(' ')
    } else if (mode === 'forward') {
      compose.to = ''
      compose.cc = ''
      compose.subject = msg.subject.toLowerCase().startsWith('fwd:') ? msg.subject : `Fwd: ${msg.subject}`
      compose.body = quoted
      compose.inReplyTo = ''
      compose.references = ''
    }
  }
  composeOpen.value = true
}

async function sendCompose() {
  await run(async () => {
    await action('send_email', {
      to: compose.to.trim(),
      cc: compose.cc.trim(),
      bcc: compose.bcc.trim(),
      subject: compose.subject.trim(),
      body: compose.body,
      is_html: compose.isHtml,
      in_reply_to: compose.inReplyTo,
      references: compose.references,
    })
    composeOpen.value = false
    notice.value = t('sentNotice', compose.to.trim())
  })
}

function promptDelete() {
  if (!selectedMessage.value) return
  deletePermanent.value = false
  deleteOpen.value = true
}

async function confirmDelete() {
  if (!selectedMessage.value) return
  const uid = selectedMessage.value.uid
  deleteOpen.value = false
  await run(async () => {
    await action('delete_message', {
      folder: activeFolder.value,
      uid,
      permanent: deletePermanent.value,
    })
    selectedUid.value = ''
    selectedMessage.value = null
    notice.value = t('deleted')
    await loadMessages(page.value)
  })
}

function toggleUnreadFilter() {
  unreadOnly.value = !unreadOnly.value
  run(() => loadMessages(1))
}

function clearSearch() {
  searchQuery.value = ''
  unreadOnly.value = false
  run(() => loadMessages(1))
}

function handleMessage(data) {
  if (data.type === 'init') {
    locale.value = data.locale?.split('-')[0] || 'en'
    document.title = t('title')
    account.email = data.options?.email_address || ''
    account.provider = data.options?.provider || 'gmail'
    account.defaultFolder = data.options?.default_folder || 'INBOX'
    activeFolder.value = account.defaultFolder
    ready.value = true
    refreshAll()
  } else if (data.type === 'locale') {
    locale.value = data.locale?.split('-')[0] || 'en'
    document.title = t('title')
  } else if (data.type === 'state') {
    const wasDown = !available.value
    available.value = data.state?.available !== false
    if (wasDown && available.value && ready.value && !mailList.value.length) {
      refreshAll()
    }
  } else if ((data.type === 'actionResult' || data.type === 'error') && pending.has(data.id)) {
    const entry = pending.get(data.id)
    clearTimeout(entry.timeout)
    pending.delete(data.id)
    if (data.type === 'error') entry.reject(new Error(data.message || t('operationFailed')))
    else entry.resolve(data)
  }
}

const stopListening = onPanelMessage(handleMessage)
onBeforeUnmount(() => {
  stopListening()
  for (const entry of pending.values()) clearTimeout(entry.timeout)
  pending.clear()
})
</script>

<template>
  <fieldset class="mail-shell" :disabled="disabled" :aria-busy="busy">
    <header class="mail-header">
      <div class="account-meta">
        <AppText as="h1" variant="heading" class="account-title">{{ account.email || t('title') }}</AppText>
        <div class="badges">
          <AppBadge :label="account.provider" tone="neutral" />
          <AppBadge :label="t('unreadBadge', unreadCount)" tone="accent" />
        </div>
      </div>
      <div class="actions">
        <AppButton @click="testConn">{{ t('testConnection') }}</AppButton>
        <AppButton @click="refreshAll">{{ t('refresh') }}</AppButton>
        <AppButton variant="primary" @click="openCompose('new')">{{ t('compose') }}</AppButton>
      </div>
    </header>

    <AppAlert v-if="!available" class="banner" urgent :message="t('unavailable')" />
    <AppAlert
      v-if="errorText"
      class="banner error-banner"
      urgent
      :message="errorText"
      :dismiss-label="t('cancel')"
      @dismiss="errorText = ''"
    />
    <AppAlert
      v-if="notice"
      class="banner notice-banner"
      :message="notice"
      :dismiss-label="t('cancel')"
      @dismiss="notice = ''"
    />

    <div class="mail-grid">
      <aside class="pane folders-pane" :aria-label="t('folders')">
        <AppText as="h2" variant="heading" class="pane-title">{{ t('folders') }}</AppText>
        <ul v-if="folders.length" class="folder-list pane-scroll">
          <li v-for="folder in folders" :key="folder.name">
            <AppButton
              variant="ghost"
              class="folder-item"
              :class="{ active: folder.name === activeFolder }"
              @click="selectFolder(folder.name)"
            >
              {{ folder.name }}
            </AppButton>
          </li>
        </ul>
        <div v-else class="pane-scroll pane-center">
          <AppLoader v-if="busy" :label="t('loading')" />
          <AppEmptyState v-else :description="t('noFolders')" />
        </div>
      </aside>

      <section class="pane list-pane" :aria-label="t('messages')">
        <div class="search-bar">
          <AppInput
            v-model="searchQuery"
            class="search-input"
            type="search"
            :placeholder="t('searchPlaceholder')"
            @keydown.enter.prevent="run(() => loadMessages(1))"
          />
          <AppButton @click="run(() => loadMessages(1))">{{ t('search') }}</AppButton>
          <AppButton
            :variant="unreadOnly ? 'primary' : 'neutral'"
            @click="toggleUnreadFilter"
          >
            {{ t('unreadOnly') }}
          </AppButton>
          <AppButton v-if="searchQuery || unreadOnly" variant="ghost" @click="clearSearch">
            {{ t('clear') }}
          </AppButton>
        </div>

        <ul v-if="mailList.length" class="message-list pane-scroll">
          <li
            v-for="item in mailList"
            :key="item.uid"
            class="message-row"
            :class="{ selected: item.uid === selectedUid, unread: !item.seen }"
          >
            <button type="button" class="message-hit" @click="openMessage(item)">
              <div class="row-top">
                <AppText as="span" variant="body" class="sender">
                  <span v-if="!item.seen" class="unread-dot" aria-hidden="true"></span>
                  {{ item.from || '(Unknown)' }}
                </AppText>
                <AppText as="span" variant="muted" class="date">{{ formatDate(item.date) }}</AppText>
              </div>
              <div class="row-subject">
                <AppText as="span" variant="body" class="subject-text">{{ item.subject }}</AppText>
                <AppText v-if="item.has_attachments" as="span" variant="muted" aria-label="Attachment">📎</AppText>
              </div>
            </button>
            <AppIconButton
              class="star-btn"
              :class="{ starred: item.flagged }"
              :aria-label="item.flagged ? t('unstar') : t('star')"
              @click.stop="toggleFlag(item, 'flagged')"
            >
              {{ item.flagged ? '★' : '☆' }}
            </AppIconButton>
          </li>
        </ul>
        <div v-else class="pane-scroll pane-center">
          <AppLoader v-if="busy" :label="t('loading')" />
          <AppEmptyState v-else :description="t('noMessages')" />
        </div>

        <footer class="list-footer">
          <AppText as="span" variant="muted">{{ t('page', page, total) }}</AppText>
          <div class="actions">
            <AppButton :disabled="page <= 1" @click="run(() => loadMessages(page - 1))">
              {{ t('previous') }}
            </AppButton>
            <AppButton :disabled="!hasMore" @click="run(() => loadMessages(page + 1))">
              {{ t('next') }}
            </AppButton>
          </div>
        </footer>
      </section>

      <section class="pane reader-pane">
        <div v-if="loadingMessage" class="pane-scroll pane-center">
          <AppLoader :label="t('loading')" />
        </div>
        <div v-else-if="selectedMessage" class="reader-scroll pane-scroll">
          <header class="reader-header">
            <AppText as="h2" variant="heading">{{ selectedMessage.subject }}</AppText>
            <div class="actions">
              <AppButton @click="openCompose('reply')">{{ t('reply') }}</AppButton>
              <AppButton @click="openCompose('replyAll')">{{ t('replyAll') }}</AppButton>
              <AppButton @click="openCompose('forward')">{{ t('forward') }}</AppButton>
              <AppButton @click="toggleFlag(selectedMessage, 'seen')">
                {{ selectedMessage.seen ? t('markUnread') : t('markRead') }}
              </AppButton>
              <AppButton variant="danger" @click="promptDelete">{{ t('delete') }}</AppButton>
            </div>
          </header>

          <dl class="meta-card">
            <div><dt>{{ t('from') }}</dt><dd>{{ selectedMessage.from }}</dd></div>
            <div><dt>{{ t('to') }}</dt><dd>{{ selectedMessage.to }}</dd></div>
            <div v-if="selectedMessage.cc"><dt>{{ t('cc') }}</dt><dd>{{ selectedMessage.cc }}</dd></div>
            <div><dt>{{ t('date') }}</dt><dd>{{ formatDate(selectedMessage.date) }}</dd></div>
          </dl>

          <div v-if="selectedMessage.attachments?.length" class="attachments">
            <AppText as="span" variant="label">{{ t('attachments') }}</AppText>
            <div class="attachment-chips">
              <AppBadge
                v-for="(att, idx) in selectedMessage.attachments"
                :key="idx"
                :label="`${att.filename} (${formatSize(att.size)})`"
                tone="neutral"
              />
            </div>
          </div>

          <div v-if="selectedMessage.text_body && selectedMessage.html_body" class="actions">
            <AppButton
              :variant="bodyMode === 'plain' ? 'primary' : 'neutral'"
              @click="bodyMode = 'plain'"
            >
              {{ t('viewPlain') }}
            </AppButton>
            <AppButton
              :variant="bodyMode === 'html' ? 'primary' : 'neutral'"
              @click="bodyMode = 'html'"
            >
              {{ t('viewHtml') }}
            </AppButton>
          </div>

          <AppDivider />

          <div class="email-body">
            <div v-if="bodyMode === 'html' && safeHtml" class="html-body" v-html="safeHtml"></div>
            <pre v-else-if="selectedMessage.text_body" class="plain-body">{{ selectedMessage.text_body }}</pre>
            <div v-else-if="safeHtml" class="html-body" v-html="safeHtml"></div>
            <AppEmptyState v-else :description="t('noBody')" />
          </div>
        </div>
        <div v-else class="pane-scroll pane-center">
          <AppEmptyState :description="t('selectMessage')" />
        </div>
      </section>
    </div>
  </fieldset>

  <AppDialog
    v-model:open="composeOpen"
    class="compose-dialog"
    :label="compose.mode === 'forward' ? t('forwardTitle') : compose.mode.startsWith('reply') ? t('replyTitle') : t('composeTitle')"
  >
    <template #default="{ close }">
      <div class="dialog-body">
        <header class="dialog-header">
          <AppText as="h2" variant="heading">
            {{ compose.mode === 'forward' ? t('forwardTitle') : compose.mode.startsWith('reply') ? t('replyTitle') : t('composeTitle') }}
          </AppText>
          <AppButton variant="ghost" @click="close">{{ t('cancel') }}</AppButton>
        </header>
        <label>
          <AppText as="span" variant="label">{{ t('to') }}</AppText>
          <AppInput v-model="compose.to" class="dialog-input" type="text" placeholder="name@example.com" />
        </label>
        <div v-if="!showCcBcc">
          <AppButton variant="ghost" @click="showCcBcc = true">{{ t('showCcBcc') }}</AppButton>
        </div>
        <template v-else>
          <label>
            <AppText as="span" variant="label">{{ t('cc') }}</AppText>
            <AppInput v-model="compose.cc" class="dialog-input" type="text" />
          </label>
          <label>
            <AppText as="span" variant="label">{{ t('bcc') }}</AppText>
            <AppInput v-model="compose.bcc" class="dialog-input" type="text" />
          </label>
        </template>
        <label>
          <AppText as="span" variant="label">{{ t('subject') }}</AppText>
          <AppInput v-model="compose.subject" class="dialog-input" type="text" />
        </label>
        <label class="inline-check">
          <AppCheckbox v-model="compose.isHtml" />
          <AppText as="span" variant="body">{{ t('htmlMode') }}</AppText>
        </label>
        <label>
          <AppTextarea
            v-model="compose.body"
            class="dialog-input compose-textarea"
            rows="10"
            :placeholder="t('bodyPlaceholder')"
          />
        </label>
        <div class="actions end">
          <AppButton @click="close">{{ t('cancel') }}</AppButton>
          <AppButton variant="primary" :disabled="busy" @click="sendCompose">
            {{ busy ? t('sending') : t('send') }}
          </AppButton>
        </div>
      </div>
    </template>
  </AppDialog>

  <AppDialog v-model:open="deleteOpen" alert :label="t('deleteTitle')">
    <template #default="{ close }">
      <div class="dialog-body">
        <AppText as="h2" variant="heading">{{ t('deleteTitle') }}</AppText>
        <AppText as="p" variant="body">{{ t('deletePrompt', selectedMessage?.subject || '') }}</AppText>
        <label class="inline-check">
          <AppCheckbox v-model="deletePermanent" />
          <AppText as="span" variant="body">{{ t('deletePermanent') }}</AppText>
        </label>
        <div class="actions end">
          <AppButton @click="close">{{ t('cancel') }}</AppButton>
          <AppButton variant="danger" @click="confirmDelete">{{ t('delete') }}</AppButton>
        </div>
      </div>
    </template>
  </AppDialog>
</template>

<style>
html,
body,
#app {
  height: 100%;
}

body {
  margin: 0;
  padding: 1rem;
  color: var(--pp-text);
  background: var(--pp-dialog);
  overflow: hidden;
}

.mail-shell {
  height: 100%;
  min-width: 0;
  min-height: 0;
  border: 0;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: .85rem;
}

.mail-header,
.reader-header,
.list-footer,
.dialog-header,
.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .55rem;
}

.mail-header,
.reader-header,
.list-footer,
.dialog-header {
  justify-content: space-between;
}

.mail-header,
.banner {
  flex: none;
}

.end {
  justify-content: flex-end;
}

.account-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .6rem;
  min-width: 0;
}

.account-title {
  overflow-wrap: anywhere;
}

.badges {
  display: flex;
  flex-wrap: wrap;
  gap: .4rem;
}

.banner {
  background: var(--pp-panel);
}

.notice-banner {
  border-color: color-mix(in srgb, var(--pp-accent) 45%, transparent);
}

.error-banner {
  color: light-dark(#9e241e, #fda4af);
  border-color: color-mix(in srgb, currentColor 35%, transparent);
}

.mail-grid {
  flex: 1 1 0;
  min-height: 0;
  display: grid;
  gap: .85rem;
  grid-template-columns: minmax(10.5rem, 13rem) minmax(16rem, 1.15fr) minmax(18rem, 1.5fr);
  align-items: stretch;
}

.pane {
  height: 100%;
  min-width: 0;
  min-height: 0;
  padding: .9rem;
  border: 1px solid var(--pp-line);
  border-radius: .8rem;
  background: var(--pp-panel);
  display: flex;
  flex-direction: column;
  gap: .75rem;
  overflow: hidden;
}

.pane-title,
.search-bar,
.list-footer {
  flex: none;
}

.pane-scroll {
  flex: 1 1 0;
  min-height: 0;
  overflow-y: auto;
}

.pane-center {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 1rem .5rem;
}

.reader-scroll {
  display: flex;
  flex-direction: column;
  gap: .75rem;
  padding-right: .2rem;
}

@media (max-width: 62rem) {
  body {
    overflow: auto;
  }
  .mail-shell {
    height: auto;
    min-height: 100%;
  }
  .mail-grid {
    flex: none;
    grid-template-columns: minmax(10rem, 1fr) minmax(0, 2fr);
    grid-auto-rows: minmax(18rem, 24rem);
  }
  .reader-pane {
    grid-column: 1 / -1;
    min-height: 22rem;
  }
}

@media (max-width: 40rem) {
  .mail-grid {
    grid-template-columns: minmax(0, 1fr);
    grid-auto-rows: auto;
  }
  .pane {
    height: auto;
    max-height: 24rem;
  }
  .reader-pane {
    max-height: 32rem;
  }
}

.folder-list,
.message-list {
  margin: 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: .3rem;
}

.folder-item.device-action {
  width: 100%;
  justify-content: flex-start;
  text-align: left;
  padding: .48rem .65rem;
  border: 1px solid transparent;
  overflow-wrap: anywhere;
}

.folder-item.device-action.active {
  background: color-mix(in srgb, var(--pp-accent) 16%, transparent);
  border-color: color-mix(in srgb, var(--pp-accent) 50%, transparent);
  color: var(--pp-accent);
  font-weight: 600;
}

.search-bar {
  display: flex;
  flex-wrap: wrap;
  gap: .45rem;
}

.search-input {
  flex: 1 1 11rem;
  margin-top: 0;
  background: var(--pp-input);
}

.message-row {
  flex: none;
  display: flex;
  align-items: center;
  gap: .25rem;
  padding-right: .35rem;
  border: 1px solid var(--pp-line);
  border-radius: .6rem;
  background: var(--pp-canvas);
  transition: border-color .15s ease, background-color .15s ease;
}

.message-row:hover {
  border-color: color-mix(in srgb, var(--pp-accent) 45%, transparent);
}

.message-row.selected {
  border-color: var(--pp-accent);
  background: color-mix(in srgb, var(--pp-accent) 12%, var(--pp-canvas));
}

.message-hit {
  flex: 1;
  min-width: 0;
  text-align: left;
  border: 0;
  background: transparent;
  color: var(--pp-text);
  padding: .6rem .7rem;
  display: grid;
  gap: .25rem;
}

.row-top,
.row-subject {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: .5rem;
  min-width: 0;
}

.sender,
.subject-text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.message-row.unread .sender,
.message-row.unread .subject-text {
  font-weight: 600;
}

.unread-dot {
  display: inline-block;
  width: .5rem;
  height: .5rem;
  border-radius: 50%;
  background: var(--pp-accent);
  margin-right: .35rem;
  vertical-align: middle;
}

.date {
  font-size: .8rem;
  white-space: nowrap;
}

.star-btn.device-action {
  border: 0;
  background: transparent;
  color: var(--pp-mutedText);
  font-size: 1.05rem;
}

.star-btn.device-action.starred {
  color: var(--pp-accent);
}

.meta-card {
  margin: 0;
  padding: .7rem .85rem;
  border-radius: .6rem;
  background: var(--pp-canvas);
  border: 1px solid var(--pp-line);
  display: grid;
  gap: .3rem;
}

.meta-card > div {
  display: grid;
  grid-template-columns: 4.5rem minmax(0, 1fr);
  gap: .5rem;
}

.meta-card dt {
  color: var(--pp-mutedText);
  font-size: .85rem;
}

.meta-card dd {
  margin: 0;
  overflow-wrap: anywhere;
  font-size: .9rem;
}

.attachments,
.attachment-chips {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .45rem;
}

.email-body {
  flex: 1 1 auto;
  padding: .85rem;
  border-radius: .6rem;
  background: var(--pp-canvas);
  border: 1px solid var(--pp-line);
  min-height: 8rem;
}

.plain-body {
  margin: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  font-family: inherit;
  line-height: 1.5;
}

.html-body {
  overflow-wrap: anywhere;
  line-height: 1.5;
}

.html-body a {
  color: var(--pp-accent);
}

dialog.app-dialog {
  width: min(32rem, calc(100% - 2rem));
  border: 1px solid var(--pp-line);
  border-radius: .8rem;
  background: var(--pp-dialog);
  color: var(--pp-text);
  padding: 1rem;
}

dialog.app-dialog.compose-dialog {
  width: min(44rem, calc(100% - 2rem));
}

dialog.app-dialog::backdrop {
  background: color-mix(in srgb, var(--pp-canvas) 65%, transparent);
}

.dialog-body {
  display: grid;
  gap: .75rem;
}

label {
  display: grid;
  gap: .3rem;
}

.dialog-input {
  background: var(--pp-input);
  margin-top: 0;
}

.compose-textarea {
  resize: vertical;
  min-height: 10rem;
  font-family: inherit;
}

.inline-check {
  display: flex;
  align-items: center;
  gap: .5rem;
  cursor: pointer;
}

[data-density="compact"] .pane {
  padding: .65rem;
}
</style>
