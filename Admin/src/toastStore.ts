export type ToastType = 'success' | 'warning' | 'error';
export type Toast = { id: number; message: string; type: ToastType };

export const TOAST_DURATION_MS = 3500;
export const TOAST_MAX = 3;

let toasts: readonly Toast[] = [];
let nextId = 0;
const timers = new Map<number, ReturnType<typeof setTimeout>>();
const listeners = new Set<() => void>();

function clearTimer(id: number) {
  clearTimeout(timers.get(id));
  timers.delete(id);
}

function publish(nextToasts: readonly Toast[]) {
  toasts = nextToasts;
  listeners.forEach((listener) => listener());
}

export function showToast(message: string, type: ToastType) {
  const text = message.trim();
  if (!text) return;

  const existing = toasts.find((toast) => toast.message === text && toast.type === type);
  if (existing) {
    clearTimer(existing.id);
    timers.set(existing.id, setTimeout(() => dismissToast(existing.id), TOAST_DURATION_MS));
    return;
  }

  const id = ++nextId;
  const nextToasts = [...toasts, { id, message: text, type }];
  if (nextToasts.length > TOAST_MAX) {
    clearTimer(nextToasts[0].id);
    nextToasts.shift();
  }
  timers.set(id, setTimeout(() => dismissToast(id), TOAST_DURATION_MS));
  publish(nextToasts);
}

export function dismissToast(id: number) {
  if (!timers.has(id)) return;
  clearTimer(id);
  publish(toasts.filter((toast) => toast.id !== id));
}

export function getToasts() {
  return toasts;
}

export function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

export function resetToasts() {
  if (!toasts.length) return;
  timers.forEach((_timer, id) => clearTimer(id));
  publish([]);
}
