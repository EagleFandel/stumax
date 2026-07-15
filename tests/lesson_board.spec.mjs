import { test, expect } from '@playwright/test';

const URL = '/tests/generated/minimal-lesson.html';

test.beforeEach(async ({ page }) => {
  page.on('console', (msg) => {
    console.log(`[browser ${msg.type()}]`, msg.text());
  });
  page.on('pageerror', (err) => {
    console.log('[browser pageerror]', err.message);
  });
  await page.goto(URL);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
});

test('not understood queues the exact step', async ({ page }) => {
  await page.locator('button.step-feedback[data-step-id="define"]').click();
  const queue = await page.evaluate(() => JSON.parse(localStorage.getItem('study_feedback_queue_v1')));
  expect(queue).toHaveLength(1);
  expect(queue[0]).toMatchObject({ action: 'not_understood', step_id: 'define' });
  await expect(page.locator('#queue-status')).toContainText('1 条反馈仅保存在本机');
});

test('self check records verification evidence', async ({ page }) => {
  await page.locator('[data-self-check-index="1"]').click();
  await expect(page.locator('.self-check-result')).toContainText('正确');
  const queue = await page.evaluate(() => JSON.parse(localStorage.getItem('study_feedback_queue_v1')));
  expect(queue.at(-1).action).toBe('self_check_passed');
});

test('global understood button uses active question context', async ({ page }) => {
  await page.locator('[data-global-action="understood"]').click();
  await page.waitForFunction(() => {
    const raw = localStorage.getItem('study_feedback_queue_v1');
    return raw && JSON.parse(raw).length > 0;
  });
  const queue = await page.evaluate(() => JSON.parse(localStorage.getItem('study_feedback_queue_v1')));
  expect(queue).toHaveLength(1);
  expect(queue[0].action).toBe('understood');
  expect(queue[0].question_id).toBe('q1');
});

test('page has no horizontal overflow and buttons are touchable', async ({ page }) => {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  for (const button of await page.locator('button:visible').all()) {
    const box = await button.boundingBox();
    expect(box.height).toBeGreaterThanOrEqual(44);
  }
});


test('lesson visual baseline', async ({ page }, testInfo) => {
  await page.goto('/examples/chemistry-organic-synthesis-q1.html');
  await page.evaluate(() => document.fonts.ready);
  await expect(page).toHaveScreenshot(`lesson-${testInfo.project.name}.png`, {
    fullPage: true,
    animations: 'disabled',
  });
});


import { spawn } from 'child_process';
import fs from 'fs';
import http from 'http';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const INBOX = path.join(ROOT, 'data', 'inbox', 'learning-feedback');
const STATE = path.join(ROOT, 'data', 'learning-state.json');
const PLAN = path.join(ROOT, 'data', 'learning-plan.json');

function startMockBridge(port) {
  return new Promise((resolve) => {
    const existingIds = new Set();
    if (fs.existsSync(INBOX)) {
      for (const f of fs.readdirSync(INBOX)) {
        if (!f.endsWith('.json')) continue;
        try {
          const batch = JSON.parse(fs.readFileSync(path.join(INBOX, f), 'utf-8'));
          for (const e of batch.events || []) existingIds.add(e.event_id);
        } catch {}
      }
    }
    const server = http.createServer((req, res) => {
      res.setHeader('Access-Control-Allow-Origin', '*');
      res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
      res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
      if (req.method === 'OPTIONS') {
        res.writeHead(200);
        res.end();
        return;
      }
      if (req.method === 'GET' && req.url === '/plan') {
        let plan = { schema_version: 1, tasks: [] };
        try {
          plan = JSON.parse(fs.readFileSync(PLAN, 'utf-8'));
        } catch {
          // fall back to empty plan
        }
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(plan));
        return;
      }
      if (req.method !== 'POST' || req.url !== '/feedback') {
        res.writeHead(404);
        res.end(JSON.stringify({ error: 'not found' }));
        return;
      }
      let body = '';
      req.on('data', (chunk) => { body += chunk; });
      req.on('end', () => {
        const payload = JSON.parse(body);
        const events = (payload.events || []).filter((e) => !existingIds.has(e.event_id));
        const batchId = `batch-${Date.now()}`;
        const now = new Date().toISOString();
        const filename = `${now.replace(/[:.]/g, '-')}-l1-${batchId}.json`;
        fs.mkdirSync(INBOX, { recursive: true });
        fs.writeFileSync(
          path.join(INBOX, filename),
          JSON.stringify({ batch_id: batchId, schema_version: 1, lesson_id: 'l1', synced_at: now, events, accepted_event_ids: events.map((e) => e.event_id) }, null, 2),
          'utf-8'
        );
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ batch_id: batchId, accepted_event_ids: events.map((e) => e.event_id) }));
      });
    });
    server.listen(port, '127.0.0.1', () => {
      console.log(`[mock bridge] listening on 127.0.0.1:${port}`);
      resolve(server);
    });
  });
}

test.describe('bridge sync', () => {
  let bridge;

  test.beforeEach(async ({}, testInfo) => {
    if (testInfo.project.name !== 'desktop') {
      test.skip('bridge sync is viewport-independent');
    }
  });

  test.beforeEach(async ({ page }) => {
    page.on('console', (msg) => console.log(`[browser ${msg.type()}]`, msg.text()));
    page.on('pageerror', (err) => console.log('[browser pageerror]', err.message));

    // Clean inbox and state
    if (fs.existsSync(INBOX)) {
      for (const f of fs.readdirSync(INBOX)) {
        if (f.endsWith('.json')) fs.unlinkSync(path.join(INBOX, f));
      }
    }
    if (fs.existsSync(STATE)) fs.unlinkSync(STATE);
    if (fs.existsSync(PLAN)) fs.unlinkSync(PLAN);

    bridge = await startMockBridge(18127);
  });

  test.afterEach(async () => {
    if (bridge) {
      bridge.close();
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
    // Clean up test artifacts
    if (fs.existsSync(INBOX)) {
      for (const f of fs.readdirSync(INBOX)) {
        if (f.endsWith('.json')) fs.unlinkSync(path.join(INBOX, f));
      }
    }
    if (fs.existsSync(STATE)) fs.unlinkSync(STATE);
    if (fs.existsSync(PLAN)) fs.unlinkSync(PLAN);
  });

  test('sync feedback to local inbox, ingest state, and show suggested task', async ({ page }) => {
    await page.addInitScript(() => {
      window.__lessonBridgeEndpoint = 'http://127.0.0.1:18127/feedback';
      window.__lessonPlanEndpoint = 'http://127.0.0.1:18127/plan';
    });
    await page.goto('/examples/chemistry-organic-synthesis-q1.html');
    await page.evaluate(() => localStorage.clear());
    await page.reload();

    // Initially no suggested task because plan file does not exist.
    await expect(page.locator('#suggested-next-task')).toBeHidden();

    await page.locator('button.step-feedback[data-step-id="identify-carbonyl"][data-feedback-action="not_understood"]').click();
    await page.locator('#sync-feedback').click();
    await expect(page.locator('#feedback-message')).toContainText('已同步');

    const files = fs.readdirSync(INBOX).filter((f) => f.endsWith('.json'));
    expect(files.length).toBe(1);

    const batch = JSON.parse(fs.readFileSync(path.join(INBOX, files[0]), 'utf-8'));
    expect(batch.events.length).toBe(1);
    expect(batch.events[0].action).toBe('not_understood');

    // Run INGEST
    const ingest = spawn('python', ['src/ingest_learning_feedback.py'], {
      cwd: ROOT,
      stdio: 'pipe',
    });
    await new Promise((resolve, reject) => {
      ingest.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`ingest exit ${code}`))));
    });

    const state = JSON.parse(fs.readFileSync(STATE, 'utf-8'));
    expect(state.concepts['chemistry_xzxbx3_rjb_cpt189'].state).toBe('needs_foundation');

    // Run planner to generate plan
    const planner = spawn('python', ['src/k12_planner.py'], {
      cwd: ROOT,
      stdio: 'pipe',
    });
    await new Promise((resolve, reject) => {
      planner.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`planner exit ${code}`))));
    });

    // Refresh the page so the embedded runtime fetches the new plan.
    await page.reload();

    // Suggested task should now appear after sync/ingest/plan.
    const suggested = page.locator('#suggested-next-task');
    await expect(suggested).toBeVisible();
    await expect(suggested).toContainText('羰基');
  });
});
