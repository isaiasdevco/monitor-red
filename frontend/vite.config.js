import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// En desarrollo Vite reenvía /api a Django, así el navegador ve un solo
// origen y no hace falta configurar CORS.
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: './src/test/setup.js',
  },
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
