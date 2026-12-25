import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

// Keep Babel and Ruff out of the SDK loaded by every plugin panel.
export default defineConfig({
  publicDir: false,
  plugins: [
    {
      name: 'explicit-ruff-wasm',
      enforce: 'pre',
      transform(code, id) {
        // formatCode passes the bytes explicitly, so Ruff never needs its default URL.
        if (id.endsWith('/ruff_wasm.js'))
          return code.replace(
            "new URL('ruff_wasm_bg.wasm', import.meta.url)",
            'undefined',
          );
      },
    },
  ],
  define: { 'process.env.BABEL_TYPES_8_BREAKING': 'false' },
  build: {
    outDir: 'public/plugin-ui/v1',
    emptyOutDir: false,
    lib: {
      entry: fileURLToPath(new URL('../utils/formatCode.ts', import.meta.url)),
      name: 'PinPilotFormatter',
      formats: ['iife'],
      fileName: () => 'formatter.js',
    },
  },
});
