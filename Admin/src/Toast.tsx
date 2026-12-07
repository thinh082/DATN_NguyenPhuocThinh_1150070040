import { useSyncExternalStore } from 'react';
import { CheckCircle2, AlertTriangle, XCircle } from 'lucide-react';
import { dismissToast, getToasts, subscribe, type ToastType } from './toastStore';

export { showToast } from './toastStore';

const icons = {
  success: CheckCircle2,
  warning: AlertTriangle,
  error: XCircle,
} satisfies Record<ToastType, typeof CheckCircle2>;

export function ToastViewport() {
  const toasts = useSyncExternalStore(subscribe, getToasts);

  return (
    <div className="toast-viewport" aria-live="polite">
      {toasts.map(({ id, type, message }) => {
        const Icon = icons[type];
        return (
          <button key={id} type="button" className={`toast ${type}`} role="alert" onClick={() => dismissToast(id)}>
            <Icon size={18} aria-hidden="true" />
            <span>{message}</span>
          </button>
        );
      })}
    </div>
  );
}
