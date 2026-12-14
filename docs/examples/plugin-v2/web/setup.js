const {
  Vue: { createApp, h, reactive },
  AppAccordion, AppButton, AppDrawer, AppRadioGroup, AppSelect, AppText,
  onPanelMessage, sendPanelMessage,
} = PinPilotUI

const text = {
  en: {
    message: 'Message', ending: 'Punctuation', casing: 'Letter case',
    plain: 'None', exclamation: 'Exclamation mark', original: 'As entered', uppercase: 'Uppercase',
    formatting: 'Formatting', preview: 'Preview message', close: 'Close',
  },
  de: {
    message: 'Nachricht', ending: 'Satzzeichen', casing: 'Großschreibung',
    plain: 'Ohne', exclamation: 'Ausrufezeichen', original: 'Wie eingegeben', uppercase: 'Großbuchstaben',
    formatting: 'Formatierung', preview: 'Nachrichtenvorschau', close: 'Schließen',
  },
}
const settings = reactive({ ready: false, locale: 'en', message: '', ending: '', casing: '' })
const display = reactive({ formatting: true, preview: false })

function saveDraft() {
  const { message, ending, casing } = settings
  sendPanelMessage(message.trim() ? 'draft' : 'invalidDraft', { options: { message, ending, casing } })
}

onPanelMessage(({ type, options, locale }) => {
  if (type === 'init' || type === 'locale') settings.locale = locale?.split('-')[0] || 'en'
  if (type !== 'init') return
  settings.message = options.message ?? 'Hello'
  settings.ending = options.ending ?? 'plain'
  settings.casing = options.casing ?? 'original'
  settings.ready = true
  saveDraft()
})

createApp(() => {
  if (!settings.ready) return null
  const labels = text[settings.locale] || text.en
  const choices = values => values.map(value => ({ value, label: labels[value] }))
  const update = name => value => {
    settings[name] = value
    saveDraft()
  }
  return [
    h('label', { class: 'field-label' }, [
      labels.message,
      h('input', { class: 'field-control', value: settings.message, required: true,
        onInput: event => update('message')(event.target.value) }),
    ]),
    h(AppAccordion, {
      label: labels.formatting,
      open: display.formatting,
      'onUpdate:open': value => { display.formatting = value },
    }, () => [
      h(AppText, { variant: 'label' }, () => labels.ending),
      h(AppSelect, { modelValue: settings.ending, label: labels.ending, options: choices(['plain', 'exclamation']),
        'onUpdate:modelValue': update('ending') }),
      h(AppRadioGroup, { modelValue: settings.casing, label: labels.casing, options: choices(['original', 'uppercase']),
        'onUpdate:modelValue': update('casing'), style: 'margin-top: 1rem' }),
    ]),
    h(AppButton, { onClick: () => { display.preview = true }, 'aria-haspopup': 'dialog' }, () => labels.preview),
    h(AppDrawer, {
      label: labels.preview,
      open: display.preview,
      dismissOnBackdrop: true,
      style: '--app-drawer-width: 24rem',
      'onUpdate:open': value => { display.preview = value },
    }, ({ close }) => h('div', { style: 'display: grid; gap: 1rem; padding: 1rem' }, [
      h(AppText, { as: 'h2', variant: 'heading' }, () => labels.preview),
      h(AppText, null, () => {
        const message = settings.casing === 'uppercase' ? settings.message.toUpperCase() : settings.message
        return message + (settings.ending === 'exclamation' ? '!' : '')
      }),
      h(AppButton, { onClick: close, 'data-modal-focus': true }, () => labels.close),
    ])),
  ]
}).mount('#setup')
