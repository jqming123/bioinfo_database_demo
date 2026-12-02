import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { quasar, transformAssetUrls } from '@quasar/vite-plugin'

const apiProxy = {
  '/api': {
    target: 'http://127.0.0.1:8080',
    changeOrigin: true
  }
}

export default defineConfig({
  base: '/',
  plugins: [
    vue({
      template: { transformAssetUrls }
    }),
    quasar()
  ],
  server: {
    host: 'localhost',
    port: 5173,
    strictPort: true,
    proxy: apiProxy
  },
  preview: {
    host: 'localhost',
    port: 4173,
    strictPort: true,
    proxy: apiProxy
  }
})
