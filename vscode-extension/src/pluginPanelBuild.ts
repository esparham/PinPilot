import { build, initialize, type Loader } from 'esbuild-wasm'
import wasmURL from 'esbuild-wasm/esbuild.wasm?url'
import { compileScript, compileStyle, compileTemplate, parse } from 'vue/compiler-sfc'
import type { PluginDraftFile } from './pluginDevelopment'

type Files = Record<string, PluginDraftFile>

let compiler: Promise<void> | undefined

function resolveFile(path: string, importer: string) {
  const parts = importer.split('/').slice(0, -1)
  for (const part of path.split('/')) {
    if (part === '..') parts.pop()
    else if (part !== '.') parts.push(part)
  }
  return parts.join('/')
}

async function buildPanel(entry: string, files: Files) {
  compiler ??= initialize({ wasmURL: new URL(wasmURL, window.location.href).href }).catch(error => {
    compiler = undefined
    throw error
  })
  await compiler

  const result = await build({
    bundle: true,
    entryPoints: [entry],
    format: 'iife',
    outdir: '/out',
    write: false,
    minify: true,
    logLevel: 'silent',
    supported: { 'inline-script': false },
    plugins: [{
      name: 'pinpilot-draft',
      setup(builder) {
        const loaders: Record<string, Loader> = { js: 'js', ts: 'ts', json: 'json', css: 'css' }

        builder.onResolve({ filter: /^pinpilot:style$/, namespace: 'panel-file' }, ({ importer, pluginData }) => ({
          path: importer,
          namespace: 'panel-style',
          pluginData,
        }))

        builder.onResolve({ filter: /.*/ }, ({ path, importer, kind }) => {
          if (path === 'vue' && kind !== 'entry-point') return { path, namespace: 'panel-vue' }
          const target = kind === 'entry-point' ? path : resolveFile(path, importer)
          const local = kind === 'entry-point' || path.startsWith('./') || path.startsWith('../') || kind === 'import-rule'
          if (local && target.startsWith('web/') && Object.hasOwn(files, target)) {
            return { path: target, namespace: 'panel-file' }
          }
          if (kind === 'url-token') return { path, external: true }
          return { errors: [{ text: `Cannot resolve ${path}${importer ? ' from ' + importer : ''}` }] }
        })

        builder.onLoad({ filter: /.*/, namespace: 'panel-vue' }, () => ({
          contents: 'module.exports = globalThis.PinPilotUI.Vue',
        }))

        builder.onLoad({ filter: /\.vue$/, namespace: 'panel-style' }, ({ pluginData }) => ({
          contents: pluginData.css,
          loader: 'css',
        }))

        builder.onLoad({ filter: /.*/, namespace: 'panel-file' }, ({ path }) => {
          const content = files[path]
          if (typeof content !== 'string') throw new Error(`${path} must be a text file`)
          const extension = path.split('.').at(-1) || ''
          if (extension !== 'vue') {
            if (!Object.hasOwn(loaders, extension)) throw new Error(`Unsupported panel source file: ${path}`)
            return { contents: content, loader: loaders[extension] }
          }

          const { descriptor, errors } = parse(content, { filename: path })
          if (errors.length) throw new Error(`${path}: ${errors[0]}`)
          const id = 'panel-' + Object.keys(files).indexOf(path)
          const scoped = descriptor.styles.some(style => style.scoped)
          const script = descriptor.scriptSetup ?? descriptor.script
          const template = descriptor.template
          if ((script?.lang && !['js', 'ts'].includes(script.lang)) || template?.lang ||
              script?.src || template?.src || descriptor.styles.some(style => style.src || style.module || (style.lang && style.lang !== 'css'))) {
            throw new Error(`Unsupported script, template, or style in ${path}`)
          }

          let contents = script
            ? compileScript(descriptor, { id, isProd: true, genDefaultAs: 'component', inlineTemplate: true }).content
            : 'const component = {}\n'
          if (template && !descriptor.scriptSetup) {
            const compiled = compileTemplate({ source: template.content, filename: path, id, scoped, isProd: true })
            if (compiled.errors.length) throw new Error(`${path}: ${compiled.errors[0]}`)
            contents += '\n' + compiled.code + '\ncomponent.render = render'
          }
          if (scoped) contents += `\ncomponent.__scopeId = 'data-v-${id}'`

          const css = descriptor.styles.map(style => {
            const compiled = compileStyle({ source: style.content, filename: path, id: 'data-v-' + id, scoped: style.scoped })
            if (compiled.errors.length) throw new Error(`${path}: ${compiled.errors[0]}`)
            return compiled.code
          }).join('\n')
          if (css) contents += '\nimport "pinpilot:style"'
          return {
            contents: contents + '\nexport default component',
            loader: script?.lang === 'ts' ? 'ts' : 'js',
            pluginData: { css },
          }
        })
      },
    }],
  })
  return result.outputFiles
}

export async function buildPluginPanel(path: string, files: Files) {
  const html = files[path]
  const stem = path.replace(/\.html$/, '.panel')
  const entry = stem + '.ts'
  if (typeof html !== 'string' || path === stem || !Object.hasOwn(files, entry)) return

  const output = await buildPanel(entry, files)
  const document = new DOMParser().parseFromString(html, 'text/html')
  const js = stem + '.js'
  const css = stem + '.css'
  const assets: Files = {}
  for (const asset of [js, css]) {
    const name = asset.split('/').at(-1)!
    const compiled = output.find(file => file.path === '/out/' + name)
    const isScript = asset === js
    const attribute = isScript ? 'src' : 'href'
    const tag = isScript ? 'script' : 'link'
    const elements = [...document.querySelectorAll(`${tag}[${attribute}]`)].filter(element => {
      const url = element.getAttribute(attribute) ?? ''
      if (url.startsWith('/plugin-ui/v1/panels/')) {
        return url.split('/').slice(5).join('/') === asset.slice(4)
      }
      return !/^(?:[a-z][a-z\d+.-]*:|\/)/i.test(url) && resolveFile(url, path) === asset
    })
    if (!compiled) {
      for (const element of elements) element.remove()
      continue
    }
    assets[asset] = compiled.text
    const element = elements.shift() ?? document.createElement(tag)
    element.setAttribute(attribute, name)
    element.setAttribute(isScript ? 'defer' : 'rel', isScript ? '' : 'stylesheet')
    if (!element.parentNode) document.head.append(element)
    for (const duplicate of elements) duplicate.remove()
  }
  return { ...assets, [path]: '<!doctype html>' + document.documentElement.outerHTML }
}
