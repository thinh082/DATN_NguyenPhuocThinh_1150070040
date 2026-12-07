import { test, beforeEach, mock } from 'node:test';
import assert from 'node:assert/strict';
import { showToast, dismissToast, getToasts, subscribe, resetToasts, TOAST_DURATION_MS, TOAST_MAX } from '../services/toastStore.mjs';

beforeEach(() => {
  resetToasts();
  mock.timers.reset();
  mock.timers.enable({ apis: ['setTimeout'] });
});

test('adds toast with type and auto-dismisses after duration', () => {
  showToast('Đã lưu', 'success');
  assert.deepEqual(getToasts().map((t) => [t.message, t.type]), [['Đã lưu', 'success']]);
  mock.timers.tick(TOAST_DURATION_MS - 1);
  assert.equal(getToasts().length, 1);
  mock.timers.tick(1);
  assert.equal(getToasts().length, 0);
});

test('keeps at most TOAST_MAX, dropping oldest', () => {
  ['a', 'b', 'c', 'd'].forEach((m) => showToast(m, 'error'));
  assert.equal(TOAST_MAX, 3);
  assert.deepEqual(getToasts().map((t) => t.message), ['b', 'c', 'd']);
});

test('ignores blank message', () => {
  showToast('   ', 'error');
  assert.equal(getToasts().length, 0);
});

test('dedupes identical toast and restarts its timer', () => {
  showToast('Lỗi', 'error');
  mock.timers.tick(3000);
  showToast('Lỗi', 'error');
  assert.equal(getToasts().length, 1);
  mock.timers.tick(3000);
  assert.equal(getToasts().length, 1);
  mock.timers.tick(500);
  assert.equal(getToasts().length, 0);
});

test('same message with different type is a separate toast', () => {
  showToast('X', 'error');
  showToast('X', 'warning');
  assert.equal(getToasts().length, 2);
});

test('dismissToast removes it and notifies subscribers', () => {
  let calls = 0;
  const unsubscribe = subscribe(() => { calls++; });
  showToast('A', 'warning');
  dismissToast(getToasts()[0].id);
  assert.equal(getToasts().length, 0);
  assert.equal(calls, 2);
  unsubscribe();
  showToast('B', 'warning');
  assert.equal(calls, 2);
});

test('getToasts returns stable reference when nothing changes', () => {
  showToast('A', 'success');
  assert.equal(getToasts(), getToasts());
});
