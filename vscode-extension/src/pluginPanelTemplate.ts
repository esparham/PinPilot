export function pluginPanelTemplate(mode: 'setup' | 'live' | 'source', vue: boolean, script: string) {
  const receive = `message => {
  if (message.type === 'init') {
    state.kind = message.kind
${mode === 'setup' ? "    send('draft', { options: message.options })\n" : ''}  }
}`
  return {
    html: `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="/plugin-ui/v1/sdk.css">
${vue ? '  <script defer src="/plugin-ui/v1/sdk.js"></script>\n' : ''}  <script defer src="${script}"></script>
</head>
<body>
  <main id="panel" style="padding: 1rem"></main>
</body>
</html>
`,
    js: vue ? `const { Vue: { createApp, h, reactive }, AppText, onPanelMessage, sendPanelMessage: send } = PinPilotUI
const state = reactive({ kind: '' })

onPanelMessage(${receive})

createApp(() => h(AppText, { as: 'h1', variant: 'heading' }, () => state.kind)).mount('#panel')
` : `const panel = document.getElementById('panel')
const root = document.documentElement

window.addEventListener('message', ({ source, data }) => {
  if (source !== window.parent || data?.protocol !== 2) return
  if (data.type === 'init' || data.type === 'theme') {
    const theme = data.theme
    if (theme) {
      root.style.colorScheme = theme.colorScheme
      root.dataset.colorScheme = theme.colorScheme
      for (const [name, color] of Object.entries(theme.colors || {})) {
        if (color) root.style.setProperty('--pp-' + name, color)
      }
      if (theme.font?.family) root.style.setProperty('--pp-font', theme.font.family)
    }
  }
  if (data.locale) root.lang = data.locale
  if (data.type !== 'init') return
  panel.textContent = data.kind
${mode === 'setup' ? "  window.parent.postMessage({ protocol: 2, type: 'draft', options: data.options }, '*')\n" : ''}})
`,
  }
}
