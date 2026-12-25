import { fileURLToPath } from 'node:url';
import vue from '@vitejs/plugin-vue';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [
    vue(),
    {
      name: 'lazy-plugin-formatter',
      enforce: 'pre',
      resolveId(source) {
        if (/\/utils\/formatCode(?:\.ts)?$/.test(source))
          return fileURLToPath(new URL('./formatCode.ts', import.meta.url));
      },
    },
  ],
  publicDir: false,
  define: {
    'process.env.NODE_ENV': JSON.stringify('production'),
    __VUE_OPTIONS_API__: true,
    __VUE_PROD_DEVTOOLS__: false,
    __VUE_PROD_HYDRATION_MISMATCH_DETAILS__: false,
  },
  build: {
    outDir: 'public/plugin-ui/v1',
    lib: {
      entry: fileURLToPath(new URL('./index.ts', import.meta.url)),
      name: 'PinPilotUI',
      formats: ['iife'],
      fileName: () => 'sdk.js',
      cssFileName: 'sdk',
    },
  },
});
