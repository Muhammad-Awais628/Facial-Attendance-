import react from '@vitejs/plugin-react'
import basicSsl from '@vitejs/plugin-basic-ssl'
import { defineConfig } from 'vite'

export default defineConfig({
  devtools: {
    apply: 'serve',
  },
  plugins: [react(), basicSsl()],
  server: {
    host: true,
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})