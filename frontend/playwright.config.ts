/**
 * Playwright-Konfiguration: automatisierte Durchläufe durch die App in Rollen (Backlog G11).
 *
 * Die Tests starten den Vite-Entwicklungsserver und beantworten alle API-Aufrufe mit
 * erfundenen Beispieldaten. Es wird kein Backend und keine Datenbank gebraucht.
 */
import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  testMatch: '**/*.e2e.ts',
  fullyParallel: true,
  retries: 0,
  reporter: [['list']],
  use: { baseURL: 'http://localhost:5199' },
  webServer: {
    command: 'npm run dev -- --port 5199 --strictPort',
    url: 'http://localhost:5199',
    reuseExistingServer: true,
    timeout: 60_000,
  },
  projects: [
    { name: 'pc', use: { ...devices['Desktop Chrome'] } },
    { name: 'handy', use: { ...devices['Pixel 7'] } },
  ],
})
