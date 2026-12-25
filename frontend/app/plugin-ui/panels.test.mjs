import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { setTimeout } from 'node:timers/promises';
import { watchBundledPanels } from './panels.mjs';

async function waitFor(check) {
  const deadline = Date.now() + 15_000;
  while (Date.now() < deadline) {
    if (await check()) return;
    await setTimeout(50);
  }
  assert.fail('Timed out waiting for plugin panel assets');
}

test('dev watcher discovers new plugins and panel entries, rebuilds Vue/CSS, and closes cleanly', async () => {
  const directory = await mkdtemp(join(tmpdir(), 'pinpilot-panel-watch-'));
  const root = join(directory, 'plugins');
  const output = join(directory, 'public/plugin-ui/v1/panels');
  await mkdir(join(root, 'data_sources'), { recursive: true });
  const errors = [];
  let reloads = 0;
  const watcher = await watchBundledPanels({
    root,
    output,
    onRebuild: () => {
      reloads++;
    },
    onError: (error) => errors.push(error),
  });
  try {
    // The plugin is created AFTER the dev watcher starts, like the VS Code wizard.
    const plugin = join(root, 'data_sources', 'test-source');
    const web = join(plugin, 'web');
    await mkdir(web, { recursive: true });
    const manifest = {
      plugin_id: 'test-source',
      devices: [{ category: 'source', panels: { source: 'source.html' } }],
    };
    await writeFile(join(plugin, 'plugin.json'), JSON.stringify(manifest));
    await writeFile(
      join(web, 'source.vue'),
      '<template><h1>Message workspace</h1></template><style>h1 { color: red }</style>',
    );
    await writeFile(
      join(web, 'source.panel.ts'),
      "import { createApp } from 'vue'; import Panel from './source.vue'; createApp(Panel).mount('#panel')",
    );
    const asset = (name) =>
      readFile(join(output, 'test-source', name), 'utf8').catch(() => '');
    await waitFor(async () =>
      (await asset('source.panel.js')).includes('Message workspace'),
    );
    const originalCSS = await asset('source.panel.css');
    assert(originalCSS.length > 0);

    const before = reloads;
    await writeFile(
      join(web, 'source.vue'),
      '<template><h1>Changed workspace</h1></template><style>h1 { color: blue }</style>',
    );
    await waitFor(
      async () =>
        (await asset('source.panel.js')).includes('Changed workspace') &&
        (await asset('source.panel.css')) !== originalCSS &&
        reloads > before,
    );

    // A manifest can declare a panel before its entry file has been written.
    manifest.devices.push({
      category: 'hardware',
      panels: { live: 'live.html' },
    });
    await writeFile(join(plugin, 'plugin.json'), JSON.stringify(manifest));
    await writeFile(
      join(web, 'live.vue'),
      '<template><p>Live status</p></template>',
    );
    await writeFile(
      join(web, 'live.panel.ts'),
      "import { createApp } from 'vue'; import Panel from './live.vue'; createApp(Panel).mount('#panel')",
    );
    await waitFor(async () =>
      (await asset('live.panel.js')).includes('Live status'),
    );
    await waitFor(async () => {
      try {
        await readFile(join(output, 'test-source/live.panel.css'));
        return true;
      } catch {
        return false;
      }
    });
    assert.deepEqual(errors, []);
  } finally {
    await watcher.close();
    await rm(directory, { recursive: true, force: true });
  }
});
