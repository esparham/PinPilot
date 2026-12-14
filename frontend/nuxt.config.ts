import { readFileSync, readdirSync } from 'node:fs'
import tailwindcss from '@tailwindcss/vite'

const helpRoutes = readdirSync(new URL('./app/help/en/', import.meta.url))
  .filter(file => /^[a-z-]+\.md$/.test(file))
  .map(file => `/help/${file.slice(0, -3)}`)

async function watchPluginPanels(_options: unknown, nuxt: import('nuxt/schema').Nuxt) {
  if (!nuxt.options.dev) return
  const { buildBundledPanels } = await import('./app/plugin-ui/panels.mjs')
  const builds = await buildBundledPanels(true)
  for (const watcher of builds) {
    if (!('on' in watcher)) continue
    nuxt.hook('close', () => watcher.close())
    nuxt.hook('vite:serverCreated', (server, { isClient }) => {
      if (!isClient) return
      watcher.on('event', (event) => {
        if (event.code === 'BUNDLE_END') {
          void event.result?.close()
          server.ws.send({ type: 'full-reload' })
        }
      })
    })
  }
}

export default defineNuxtConfig({
  // Nuxt's dev server needs a server entry for its Vite Node runtime. The
  // packaged frontend is a client-only static bundle served by FastAPI.
  ssr: process.env.NODE_ENV !== 'production',
  compatibilityDate: '2025-07-15',
  appConfig: {
    repositoryUrl: process.env.PINPILOT_REPOSITORY_URL || '',
    licenseText: readFileSync(new URL('../LICENSE', import.meta.url), 'utf8'),
  },
  devtools: { enabled: process.env.NODE_ENV === 'development' },
  modules: ['@nuxtjs/i18n', watchPluginPanels],
  i18n: {
    strategy: 'no_prefix',
    defaultLocale: 'en',
    locales: [
      { code: 'en', language: 'en', name: 'English' },
      { code: 'de', language: 'de', name: 'Deutsch' },
    ],
    detectBrowserLanguage: { cookieKey: 'pinpilot-language', fallbackLocale: 'en' },
  },
  vite: {
    plugins: [tailwindcss()],
    server: { proxy: {
      '/api': { target: process.env.NUXT_DEV_BACKEND_URL || 'http://localhost:8000', changeOrigin: false },
      '/socket.io': { target: process.env.NUXT_DEV_BACKEND_URL || 'http://localhost:8000', changeOrigin: false, ws: true },
    } },
  },
  nitro: { prerender: { routes: ['/hardware', '/sources', '/sources/detail', '/automations', '/plugins', '/plugin-development', '/settings', '/help', ...helpRoutes] } },
  app: {
    head: {
      title: 'PinPilot · Hardware Automation',
      meta: [{ name: 'viewport', content: 'width=device-width, initial-scale=1' }],
      link: [{ key: 'app-icon', rel: 'icon', type: 'image/svg+xml', href: '/pinpilot.svg' }],
    },
  },
})
