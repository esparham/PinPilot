import { existsSync, globSync, readFileSync, watch } from 'node:fs';
import { dirname, basename, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import vue from '@vitejs/plugin-vue';
import { build } from 'vite';

const frontend = fileURLToPath(new URL('../..', import.meta.url));
const bundled = fileURLToPath(
  new URL('../../../backend/plugins', import.meta.url),
);
const publicPanels = join(frontend, 'public/plugin-ui/v1/panels');

function panels(manifestPath, output) {
  const { plugin_id: id, devices } = JSON.parse(
    readFileSync(manifestPath, 'utf8'),
  );
  if (!/^[a-z][a-z0-9_.-]{0,79}$/.test(id))
    throw new Error(`Invalid plugin ID in ${manifestPath}`);
  const web = join(dirname(manifestPath), 'web');
  const pages = new Set(
    devices.flatMap((device) => Object.values(device.panels ?? {})),
  );
  return [...pages].flatMap((page) => {
    if (
      typeof page !== 'string' ||
      !page.endsWith('.html') ||
      page
        .split('/')
        .some(
          (part) => !/^[\w.-]+$/.test(part) || part === '.' || part === '..',
        )
    ) {
      throw new Error(`Invalid panel path in ${manifestPath}: ${page}`);
    }
    const stem = page.replace(/\.html$/, '.panel');
    const entry = join(web, stem + '.ts');
    return existsSync(entry)
      ? [
          {
            entry,
            name: basename(stem),
            outDir: join(output ? join(output, id) : web, dirname(stem)),
          },
        ]
      : [];
  });
}

function compile(panel, watch) {
  return build({
    root: frontend,
    configFile: false,
    publicDir: false,
    plugins: [
      vue(),
      {
        name: 'pinpilot-panel-stylesheet',
        generateBundle: {
          order: 'post',
          handler(_options, bundle) {
            // Keep the panel stylesheet URL valid when the component has no styles
            // or when its last style block is removed during a watched rebuild.
            const filename = panel.name + '.css';
            if (!Object.hasOwn(bundle, filename)) {
              this.emitFile({ type: 'asset', fileName: filename, source: '' });
            }
          },
        },
      },
    ],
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
  });
}

function bundledPanels(root, output) {
  return globSync('*/*/plugin.json', { cwd: root })
    .sort()
    .flatMap((file) => panels(join(root, file), output));
}

export async function buildBundledPanels(watch = false) {
  const builds = [];
  for (const panel of bundledPanels(bundled, publicPanels))
    builds.push(await compile(panel, watch));
  return builds;
}

// Vite watches dependencies of known entries. Also discover manifests and entry
// files created after Nuxt starts, including files written by the VS Code wizard.
export async function watchBundledPanels({
  root = bundled,
  output = publicPanels,
  onRebuild,
  onError = console.error,
}) {
  let builds = [];
  let signature = '';
  let closed = false;
  let timer;
  let pending = Promise.resolve();
  async function refresh() {
    if (closed) return;
    const entries = bundledPanels(root, output);
    const next = JSON.stringify(entries);
    if (next === signature) return;
    for (const build of builds) await build.close();
    builds = [];
    for (const panel of entries) {
      const build = await compile(panel, true);
      builds.push(build);
      build.on('event', (event) => {
        if (event.code === 'ERROR') onError(event.error);
        if (event.code === 'BUNDLE_END') {
          void event.result?.close();
          onRebuild?.();
        }
      });
    }
    signature = next;
  }
  const discovery = watch(root, { recursive: true }, (_event, file) => {
    if (!file || !(file.endsWith('plugin.json') || file.endsWith('.panel.ts')))
      return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      pending = pending.then(refresh).catch(onError);
    }, 100);
  });
  discovery.on('error', onError);
  try {
    await refresh();
  } catch (error) {
    discovery.close();
    for (const build of builds) await build.close();
    throw error;
  }
  return {
    async close() {
      closed = true;
      clearTimeout(timer);
      discovery.close();
      await pending;
      for (const build of builds) await build.close();
    },
  };
}

if (
  process.argv[1] &&
  resolve(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  const [pluginDir] = process.argv.slice(2);
  if (pluginDir) {
    const directory = resolve(pluginDir);
    const output = directory.startsWith(bundled + '/')
      ? publicPanels
      : undefined;
    const entries = panels(join(directory, 'plugin.json'), output);
    if (!entries.length)
      throw new Error(
        'Declare a panel in plugin.json and add its matching .panel.ts entry under web/.',
      );
    for (const panel of entries) await compile(panel, false);
  } else {
    await buildBundledPanels();
  }
}
