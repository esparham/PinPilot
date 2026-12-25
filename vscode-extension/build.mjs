import { build } from 'esbuild'
import { build as viteBuild } from '../frontend/node_modules/vite/dist/node/index.js'
import { cp, mkdir, readFile, writeFile } from 'node:fs/promises'

// Bundle the public component reference into the webview so it is available offline.
const indexURL = new URL('../frontend/app/plugin-ui/index.ts', import.meta.url)
const index = await readFile(indexURL, 'utf8')
const reference = await readFile('../docs/plugin-protocol-v2.md', 'utf8')
const components = []
for (const [, name, componentPath] of index.matchAll(/export \{ default as (App\w+) \} from '([^']+)'/g)) {
  const source = await readFile(new URL(componentPath, indexURL), 'utf8')
  const example = name === 'AppSelect'
    ? '<AppSelect v-model="selection" label="Device" :options="[{ value: \'led\', label: \'LED\' }]" />'
    : `<${name}>Example</${name}>`
  components.push({ name, example, source })
}
await mkdir('.generated', { recursive: true })
await writeFile('.generated/catalog.json', JSON.stringify({ reference, components }))

await build({
  entryPoints: ['src/extension.ts'],
  bundle: true,
  platform: 'node',
  format: 'cjs',
  external: ['vscode'],
  outfile: 'out/extension.js',
})
await viteBuild({
  root: 'web',
  base: './',
  build: {
    outDir: '../media',
    emptyOutDir: true,
    // Remote webviews can load the entry script while a derived CDN URL for
    // WebAssembly fails. Keep the compiler bytes inside that entry script.
    assetsInlineLimit: file => file.endsWith('esbuild.wasm'),
  },
  resolve: {
    alias: {
      'esbuild-wasm': new URL('../frontend/node_modules/esbuild-wasm', import.meta.url).pathname,
      'vue/compiler-sfc': new URL('../frontend/node_modules/@vue/compiler-sfc/dist/compiler-sfc.esm-browser.js', import.meta.url).pathname,
    },
  },
})
await mkdir('media/sdk', { recursive: true })
await cp('../frontend/public/plugin-ui/v1/sdk.js', 'media/sdk/sdk.js')
await cp('../frontend/public/plugin-ui/v1/sdk.css', 'media/sdk/sdk.css')
await cp('../frontend/public/plugin-ui/v1/formatter.js', 'media/sdk/formatter.js')
