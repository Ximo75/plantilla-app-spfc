import { defineConfig } from '@playwright/test'

// Prueba de la pantalla en un navegador de verdad (Chromium sin ventana).
// Necesita la app arrancada: docker compose up -d. Ejecutar: cd e2e && npm install && npx playwright test
export default defineConfig({
  testDir: './pruebas',
  use: { baseURL: process.env.BASE_URL || 'http://localhost:5173', screenshot: 'only-on-failure' },
  projects: [
    { name: 'ordenador', use: { viewport: { width: 1280, height: 800 } } },
    { name: 'movil', use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
  ],
})
