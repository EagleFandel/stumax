export const FEEDBACK_QUEUE_KEY = 'study_feedback_queue_v1';

const ALLOWED_ACTIONS = new Set([
  'not_understood',
  'need_example',
  'understood',
  'self_check_passed',
  'self_check_failed',
  'need_method_hint',
  'need_timed_practice',
  'need_error_review',
]);

export function createFeedbackEvent({
  lessonId,
  questionId,
  stepId,
  action,
  conceptIds = [],
  note = '',
  now = () => new Date().toISOString(),
  id = () => (typeof crypto !== 'undefined' && crypto.randomUUID
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(36).slice(2)}`),
}) {
  if (!ALLOWED_ACTIONS.has(action)) {
    throw new Error(`Unsupported feedback action: ${action}`);
  }
  return {
    event_id: id(),
    schema_version: 1,
    lesson_id: lessonId,
    question_id: questionId,
    step_id: stepId,
    action,
    concept_ids: [...new Set(conceptIds)],
    at: now(),
    note,
  };
}

export function loadFeedbackQueue(storage, now = Date.now) {
  const raw = storage.getItem(FEEDBACK_QUEUE_KEY);
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) throw new Error('queue is not an array');
    return parsed;
  } catch {
    storage.setItem(`${FEEDBACK_QUEUE_KEY}_corrupt_${now()}`, raw);
    storage.removeItem(FEEDBACK_QUEUE_KEY);
    return [];
  }
}

export function enqueueFeedback(storage, event) {
  const queue = loadFeedbackQueue(storage);
  if (!queue.some((item) => item.event_id === event.event_id)) {
    queue.push(event);
  }
  storage.setItem(FEEDBACK_QUEUE_KEY, JSON.stringify(queue));
  return queue;
}

export function removeAcceptedEvents(storage, acceptedIds) {
  const accepted = new Set(acceptedIds);
  const queue = loadFeedbackQueue(storage).filter((item) => !accepted.has(item.event_id));
  storage.setItem(FEEDBACK_QUEUE_KEY, JSON.stringify(queue));
  return queue;
}

export async function syncFeedbackQueue(storage = localStorage, endpoint = null) {
  const resolvedEndpoint = endpoint || (typeof window !== 'undefined' && window.__lessonBridgeEndpoint) || 'http://127.0.0.1:8124/feedback';
  const queue = loadFeedbackQueue(storage);
  if (queue.length === 0) return { synced: false, reason: 'empty', acceptedIds: [] };
  try {
    const resp = await fetch(resolvedEndpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ events: queue }),
    });
    if (!resp.ok) {
      const text = await resp.text();
      return { synced: false, reason: `server ${resp.status}: ${text}`, acceptedIds: [] };
    }
    const data = await resp.json();
    removeAcceptedEvents(storage, data.accepted_event_ids || []);
    return { synced: true, acceptedIds: data.accepted_event_ids || [], batchId: data.batch_id };
  } catch (err) {
    return { synced: false, reason: err.message, acceptedIds: [] };
  }
}

export async function fetchSuggestedTask(endpoint = null) {
  const resolvedEndpoint = endpoint || (typeof window !== 'undefined' && window.__lessonPlanEndpoint) || 'http://127.0.0.1:8124/plan';
  try {
    const resp = await fetch(resolvedEndpoint);
    if (!resp.ok) return null;
    const plan = await resp.json();
    return plan?.tasks?.[0] ?? null;
  } catch {
    return null;
  }
}

function renderSuggestedTask(documentRef, task) {
  const container = documentRef.querySelector('#suggested-next-task');
  if (!container) return;
  if (!task) {
    container.hidden = true;
    container.innerHTML = '';
    return;
  }
  container.hidden = false;
  const methodLine = task.method && task.method_tip
    ? `（建议方法：${task.method_tip}）`
    : '';
  container.innerHTML = `<span class="suggested-label">建议下一步</span><span class="suggested-body">${task.priority} · ${task.concept_name}：${task.action} — ${task.deliverable} ${methodLine}</span>`;
}

export function buildFeedbackPrompt(event, lesson) {
  const question = lesson.questions.find((item) => item.id === event.question_id);
  const actionText =
    event.action === 'need_example'
      ? '需要一个更简单的例题'
      : event.action === 'understood'
      ? '理解了，但希望再确认一下'
      : event.action === 'need_method_hint'
      ? '需要方法提示：这一步该用什么方法思考'
      : event.action === 'need_timed_practice'
      ? '需要限时训练：想练速度和节奏'
      : event.action === 'need_error_review'
      ? '需要错题重做：这道题要进入错题本'
      : '这一步没看懂';
  return `${lesson.title}，${question?.title ?? event.question_id}，步骤 ${event.step_id}：${actionText}。请从更基础的定义重新解释。`;
}

function parseConceptIds(button) {
  try { return JSON.parse(button.dataset.conceptIds || '[]'); } catch { return []; }
}

function setQueueStatus(storage) {
  const count = loadFeedbackQueue(storage).length;
  const el = document.querySelector('#queue-status');
  if (!el) return;
  el.textContent = count ? `${count} 条反馈仅保存在本机` : '反馈仅保存在本机';
}

function showMessage(documentRef, text) {
  const el = documentRef.querySelector('#feedback-message');
  if (!el) return;
  el.textContent = text;
  el.classList.add('is-visible');
  setTimeout(() => el.classList.remove('is-visible'), 2000);
}

async function copyPrompt(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch { return false; }
}

function downloadQueue(storage) {
  const blob = new Blob([JSON.stringify(loadFeedbackQueue(storage), null, 2)], { type: 'application/json' });
  const link = Object.assign(document.createElement('a'), {
    href: URL.createObjectURL(blob),
    download: 'lesson-feedback.json',
  });
  link.click();
  URL.revokeObjectURL(link.href);
}

function getActiveContext(documentRef) {
  const question = documentRef.querySelector('.question.active, .question');
  const step = question?.querySelector('.lesson-section.active, .lesson-section');
  return {
    questionId: question?.dataset.questionId ?? 'summary',
    stepId: step?.id ?? 'question-summary',
  };
}

export function initLessonBoard(documentRef = document, storage = localStorage) {
  const lessonDataEl = documentRef.querySelector('#lesson-data');
  if (!lessonDataEl) {
    console.error('initLessonBoard: #lesson-data not found');
    return;
  }
  const lesson = JSON.parse(lessonDataEl.textContent);

  documentRef.querySelectorAll('.question').forEach((q) => {
    q.addEventListener('click', () => {
      documentRef.querySelectorAll('.question').forEach((el) => el.classList.remove('active'));
      q.classList.add('active');
    });
  });

  documentRef.querySelectorAll('[data-feedback-action]').forEach((button) =>
    button.addEventListener('click', async () => {
      try {
        const question = button.closest('[data-question-id]');
        let questionId, stepId;
        if (question) {
          questionId = question.dataset.questionId;
          stepId = button.dataset.stepId ?? 'question-summary';
        } else {
          ({ questionId, stepId } = getActiveContext(documentRef));
        }
        const event = createFeedbackEvent({
          lessonId: lesson.lessonId,
          questionId,
          stepId,
          action: button.dataset.feedbackAction,
          conceptIds: parseConceptIds(button),
        });
        enqueueFeedback(storage, event);
        setQueueStatus(storage);
        const prompt = buildFeedbackPrompt(event, lesson);
        const copied = await copyPrompt(prompt);
        showMessage(documentRef, copied ? '反馈已记录，追问已复制。' : `反馈已记录：${prompt}`);
      } catch (err) {
        console.error('feedback action failed', err);
        showMessage(documentRef, `反馈失败：${err.message}`);
      }
    })
  );

  documentRef.querySelectorAll('[data-self-check-index]').forEach((button) =>
    button.addEventListener('click', () => {
      const check = button.closest('.self-check');
      const question = button.closest('[data-question-id]');
      const passed = Number(button.dataset.selfCheckIndex) === Number(check.dataset.correctIndex);
      enqueueFeedback(
        storage,
        createFeedbackEvent({
          lessonId: lesson.lessonId,
          questionId: question.dataset.questionId,
          stepId: check.dataset.checkId,
          action: passed ? 'self_check_passed' : 'self_check_failed',
        })
      );
      check.querySelector('.self-check-result').textContent = passed
        ? '正确：你已经抓住判断条件。'
        : '还不对：回看上面的判断链。';
      setQueueStatus(storage);
    })
  );

  documentRef.querySelectorAll('[data-question-target]').forEach((button) =>
    button.addEventListener('click', () => {
      const target = documentRef.querySelector(`[data-question-id="${button.dataset.questionTarget}"]`);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        target.classList.add('active');
      }
    })
  );

  const exportBtn = documentRef.querySelector('#export-feedback');
  if (exportBtn) {
    exportBtn.addEventListener('click', () => downloadQueue(storage));
  }

  const syncBtn = documentRef.querySelector('#sync-feedback');
  if (syncBtn) {
    syncBtn.addEventListener('click', async () => {
      const result = await syncFeedbackQueue(storage);
      if (result.synced) {
        showMessage(documentRef, `已同步 ${result.acceptedIds.length} 条反馈到 Wiki。`);
        const task = await fetchSuggestedTask();
        renderSuggestedTask(documentRef, task);
      } else if (result.reason === 'empty') {
        showMessage(documentRef, '暂无待同步反馈。');
      } else {
        showMessage(documentRef, `同步失败：${result.reason}`);
      }
      setQueueStatus(storage);
    });
  }

  setQueueStatus(storage);

  // 页面加载后静默尝试同步一次，然后刷新建议任务
  setTimeout(async () => {
    const syncResult = await syncFeedbackQueue(storage);
    if (syncResult.synced) setQueueStatus(storage);
    const task = await fetchSuggestedTask();
    renderSuggestedTask(documentRef, task);
  }, 500);
}

if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => initLessonBoard());
}
