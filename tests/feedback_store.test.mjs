import assert from 'node:assert/strict';
import test from 'node:test';
import {
  FEEDBACK_QUEUE_KEY,
  createFeedbackEvent,
  enqueueFeedback,
  loadFeedbackQueue,
  removeAcceptedEvents,
  buildFeedbackPrompt,
} from '../references/lesson-board/runtime.mjs';

class MemoryStorage {
  constructor() { this.map = new Map(); }
  getItem(key) { return this.map.has(key) ? this.map.get(key) : null; }
  setItem(key, value) { this.map.set(key, String(value)); }
  removeItem(key) { this.map.delete(key); }
  key(index) { return [...this.map.keys()][index] ?? null; }
  get length() { return this.map.size; }
}

test('understood remains a self-report event', () => {
  const event = createFeedbackEvent({
    lessonId: 'lesson-1', questionId: 'q1', stepId: 'define', action: 'understood',
    conceptIds: ['c1'], now: () => '2026-07-13T20:00:00+08:00', id: () => 'event-1',
  });
  assert.equal(event.action, 'understood');
  assert.equal(event.event_id, 'event-1');
});

test('enqueue is idempotent by event id', () => {
  const storage = new MemoryStorage();
  const event = { event_id: 'same', action: 'need_example' };
  enqueueFeedback(storage, event);
  enqueueFeedback(storage, event);
  assert.equal(loadFeedbackQueue(storage).length, 1);
});

test('corrupt queue is preserved and reset', () => {
  const storage = new MemoryStorage();
  storage.setItem(FEEDBACK_QUEUE_KEY, '{broken');
  assert.deepEqual(loadFeedbackQueue(storage, () => 123), []);
  assert.equal([...storage.map.keys()].some((key) => key.includes('corrupt_123')), true);
});

test('accepted ids are removed and unsynced ids remain', () => {
  const storage = new MemoryStorage();
  storage.setItem(FEEDBACK_QUEUE_KEY, JSON.stringify([{ event_id: 'a' }, { event_id: 'b' }]));
  removeAcceptedEvents(storage, ['a']);
  assert.deepEqual(loadFeedbackQueue(storage), [{ event_id: 'b' }]);
});

test('buildFeedbackPrompt includes lesson title and step', () => {
  const event = createFeedbackEvent({
    lessonId: 'l1', questionId: 'q1', stepId: 'define', action: 'not_understood',
    conceptIds: [], now: () => 't', id: () => 'e1',
  });
  const lesson = { title: '有机合成综合题一', questions: [{ id: 'q1', title: '官能团与反应类型' }] };
  const prompt = buildFeedbackPrompt(event, lesson);
  assert.ok(prompt.includes('有机合成综合题一'));
  assert.ok(prompt.includes('define'));
  assert.ok(prompt.includes('这一步没看懂'));
});

test('new method-related actions are allowed', () => {
  for (const action of ['need_method_hint', 'need_timed_practice', 'need_error_review']) {
    const event = createFeedbackEvent({
      lessonId: 'l1', questionId: 'q1', stepId: 'define', action,
      conceptIds: [], now: () => 't', id: () => `e-${action}`,
    });
    assert.equal(event.action, action);
  }
});

test('buildFeedbackPrompt reflects need_method_hint action', () => {
  const event = createFeedbackEvent({
    lessonId: 'l1', questionId: 'q1', stepId: 'define', action: 'need_method_hint',
    conceptIds: [], now: () => 't', id: () => 'e1',
  });
  const lesson = { title: '二次函数', questions: [{ id: 'q1', title: '开口方向' }] };
  const prompt = buildFeedbackPrompt(event, lesson);
  assert.ok(prompt.includes('方法提示'));
});
