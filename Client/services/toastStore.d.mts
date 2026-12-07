export type ToastType = 'success' | 'warning' | 'error';
export type Toast = { id: number; message: string; type: ToastType };
export const TOAST_DURATION_MS: 3500;
export const TOAST_MAX: 3;
export function showToast(message: string, type: ToastType): void;
export function dismissToast(id: number): void;
export function getToasts(): readonly Toast[];
export function subscribe(listener: () => void): () => void;
export function resetToasts(): void;
