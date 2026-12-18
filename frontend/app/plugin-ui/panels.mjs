import { existsSync, globSync, readFileSync } from 'node:fs'
import { dirname, basename, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import vue from '@vitejs/plugin-vue'
import { build } from 'vite'

const frontend = fileURLToPath(new URL('../..', import.meta.url))
const bundled = fileURLToPath(new URL('../../../backend/plugins', import.meta.url))

function panels(manifestPath, output) {
  const { plugin_id: id, devices } = JSON.parse(readFileSync(manifestPath, 'utf8'))
  if (!/^[a-z][a-z0-9_.-]{0,79}$/.test(id)) throw new Error(`Invalid plugin ID in ${manifestPath}`)
  const web = join(dirname(manifestPath), 'web')
  const pages = new Set(devices.flatMap(device => Object.values(device.panels ?? {})))
  return [...pages].flatMap(page => {
    if (typeof page !== 'string' || !page.endsWith('.html') ||
        page.split('/').some(part => !/^[\w.-]+$/.test(part) || part === '.' || part === '..')) {
      throw new Error(`Invalid panel path in ${manifestPath}: ${page}`)
    }
    const stem = page.replace(/\.html$/, '.panel')
    const entry = join(web, stem + '.ts')
    return existsSync(entry) ? [{
      entry,
      name: basename(stem),
      outDir: join(output ? join(output, id) : web, dirname(stem)),
    }] : []
  })
}

function compile(panel, watch) {
  return build({
    root: frontend,
    configFile: false,
    publicDir: false,
    plugins: [vue(), {
      name: 'pinpilot-panel-stylesheet',
      generateBundle: {
        order: 'post',
        handler(_options, bundle) {
          // Keep the panel stylesheet URL valid when the component has no styles
          // or when its last style block is removed during a watched rebuild.
          const filename = panel.name + '.css'
          if (!Object.hasOwn(bundle, filename)) {
            this.emitFile({ type: 'asset', fileName: filename, source: '' })
          }
        },
      },
    }],
    define: { 'process.env.NODE_ENV': JSON.stringify('production') },
    build: {
      outDir: panel.outDir,
      emptyOutDir: false,
      watch: watch ? {} : null,
      lib: {
        entry: panel.entry,
        name: 'PinPilotPluginPanel',
        formats: ['iife'],
        fileName: () => panel.name + '.js',
        cssFileName: panel.name,
      },
      rolldownOptions: {
        external: ['vue'],
        output: { globals: { vue: 'PinPilotUI.Vue' } },
      },
    },
  })
}

export async function buildBundledPanels(watch = false) {
  const output = join(frontend, 'public/plugin-ui/v1/panels')
  const entries = globSync('*/*/plugin.json', { cwd: bundled }).sort()
    .flatMap(file => panels(join(bundled, file), output))
  const builds = []
  for (const panel of entries) builds.push(await compile(panel, watch))
  return builds
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [pluginDir] = process.argv.slice(2)
  if (pluginDir) {
    const entries = panels(resolve(pluginDir, 'plugin.json'))
    if (!entries.length) throw new Error('Declare a panel in plugin.json and add its matching .panel.ts entry under web/.')
    for (const panel of entries) await compile(panel, false)
  } else {
    await buildBundledPanels()
  }
}
