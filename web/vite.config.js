import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// La pantalla llama a /api en el mismo origen y Vite lo pasa a la API.
// allowedHosts: true deja abrirla también desde GitHub Codespaces (*.app.github.dev).
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    allowedHosts: true,
    proxy: {
      '/api': { target: process.env.API_URL || 'http://localhost:8000', changeOrigin: true },
    },
  },
})
