import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  testMatch: '**/*.spec.mjs',
  webServer: {
    command: 'python -m http.server 8123 --directory .',
    url: 'http://127.0.0.1:8123',
    reuseExistingServer: true,
  },
  use: { baseURL: 'http://127.0.0.1:8123' },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1440, height: 900 } } },
    { name: 'tablet', use: { viewport: { width: 1024, height: 768 } } },
    { name: 'mobile', use: { browserName: 'chromium', viewport: { width: 390, height: 844 } } },
  ],
});
