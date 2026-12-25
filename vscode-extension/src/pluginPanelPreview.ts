import type { PluginDraftFile } from './pluginDevelopment'

const mediaTypes: Record<string, string> = {
  png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif',
  svg: 'image/svg+xml', webp: 'image/webp', avif: 'image/avif',
  mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', mp4: 'video/mp4', webm: 'video/webm',
}

export function pluginPanelPreview(html: string, path: string, files: Record<string, PluginDraftFile>, origin: string) {
  const document = new DOMParser().parseFromString(html, 'text/html')
  const sdk = origin + '/plugin-ui/v1/'
  const policy = document.createElement('meta')
  policy.httpEquiv = 'Content-Security-Policy'
  policy.content = [
    "default-src 'none'",
    `script-src 'unsafe-inline' 'wasm-unsafe-eval' data: ${sdk}sdk.js ${sdk}formatter.js ${sdk}panels/`,
    `style-src 'unsafe-inline' data: ${sdk}sdk.css ${sdk}panels/`,
    'img-src data:', 'media-src data:', 'font-src data:', "base-uri 'none'", "form-action 'none'",
  ].join('; ')
  document.head.prepend(policy)

  const draftOrigin = 'https://draft.invalid'
  const base = new URL(path.split('/').map(encodeURIComponent).join('/'), draftOrigin)
  for (const element of document.querySelectorAll('script[src], link[rel="stylesheet"][href], img[src], audio[src], video[src], source[src], video[poster]')) {
    for (const attribute of ['src', 'href', 'poster']) {
      const value = element.getAttribute(attribute)
      if (!value || /^(?:[a-z][a-z\d+.-]*:|\/)/i.test(value)) continue
      try {
        const url = new URL(value, base)
        const name = decodeURIComponent(url.pathname.slice(1))
        if (url.origin !== draftOrigin || !name.startsWith('web/') || !Object.hasOwn(files, name)) continue
        const file = files[name]!
        const type = element.tagName === 'SCRIPT' ? 'text/javascript' : element.tagName === 'LINK' ? 'text/css'
          : mediaTypes[name.split('.').at(-1)?.toLowerCase() || ''] || 'application/octet-stream'
        element.setAttribute(attribute, typeof file === 'string'
          ? `data:${type};charset=utf-8,${encodeURIComponent(file)}`
          : `data:${type};base64,${file.base64}`)
      } catch {
        // Leave malformed asset URLs for the browser to handle.
      }
    }
  }
  return '<!doctype html>' + document.documentElement.outerHTML
}
