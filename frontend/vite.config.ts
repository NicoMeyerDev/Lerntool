/// <reference types="vitest/config" />
/**
 * Vite-Konfiguration der Lern-App: React, Tailwind, Entwicklungs-Proxy und Tests.
 */
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // Leitet API-Aufrufe im Entwicklungsmodus an das lokale Django-Backend weiter.
    proxy: {
      '/api': process.env.BACKEND_URL ?? 'http://localhost:8000',
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
  },
})
