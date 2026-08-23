import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig(({ command }) => ({
  // The dev server always serves under the default /_admin/ path. Only the production
  // build (embedded in the backend, see app/main.py's serve_frontend) uses a relative
  // base, so a runtime <base> tag can point assets at whatever path the backend is
  // configured with via the ADMIN_PATH env var, without needing to rebuild the frontend.
  base: command === 'build' ? './' : '/_admin/',
  plugins: [react()],
  server: {
    proxy: {
      '/_admin/api': 'http://127.0.0.1:8000',
    },
  },
  build: {
    outDir: 'dist',
  },
}))
