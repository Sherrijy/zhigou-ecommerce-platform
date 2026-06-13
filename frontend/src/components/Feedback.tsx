import { AlertCircle, CheckCircle2, Info, X } from "lucide-react";
import { createContext, ReactNode, useContext, useMemo, useState } from "react";

type ToastTone = "success" | "error" | "info";

interface ToastItem {
  id: number;
  tone: ToastTone;
  message: string;
}

interface ToastContextValue {
  showToast: (message: string, tone?: ToastTone) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<ToastItem[]>([]);

  const value = useMemo<ToastContextValue>(
    () => ({
      showToast(message, tone = "info") {
        const id = Date.now() + Math.random();
        setItems((current) => [...current, { id, tone, message }]);
        window.setTimeout(() => {
          setItems((current) => current.filter((item) => item.id !== id));
        }, 3200);
      },
    }),
    [],
  );

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="toast-stack">
        {items.map((item) => (
          <div className={`toast toast-${item.tone}`} key={item.id}>
            {item.tone === "success" && <CheckCircle2 size={18} />}
            {item.tone === "error" && <AlertCircle size={18} />}
            {item.tone === "info" && <Info size={18} />}
            <span>{item.message}</span>
            <button className="icon-button ghost small" onClick={() => setItems((current) => current.filter((i) => i.id !== item.id))}>
              <X size={14} />
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) throw new Error("useToast must be used within ToastProvider");
  return context;
}

interface ConfirmOptions {
  title: string;
  message: string;
  confirmText?: string;
  danger?: boolean;
}

interface ConfirmContextValue {
  confirm: (options: ConfirmOptions) => Promise<boolean>;
}

const ConfirmContext = createContext<ConfirmContextValue | null>(null);

export function ConfirmProvider({ children }: { children: ReactNode }) {
  const [dialog, setDialog] = useState<(ConfirmOptions & { resolve: (value: boolean) => void }) | null>(null);

  const value = useMemo<ConfirmContextValue>(
    () => ({
      confirm(options) {
        return new Promise<boolean>((resolve) => {
          setDialog({ ...options, resolve });
        });
      },
    }),
    [],
  );

  function close(result: boolean) {
    dialog?.resolve(result);
    setDialog(null);
  }

  return (
    <ConfirmContext.Provider value={value}>
      {children}
      {dialog && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="confirm-dialog">
            <div>
              <h3>{dialog.title}</h3>
              <p>{dialog.message}</p>
            </div>
            <div className="dialog-actions">
              <button className="button subtle" onClick={() => close(false)}>
                取消
              </button>
              <button className={`button ${dialog.danger ? "danger" : "primary"}`} onClick={() => close(true)}>
                {dialog.confirmText || "确认"}
              </button>
            </div>
          </div>
        </div>
      )}
    </ConfirmContext.Provider>
  );
}

export function useConfirm() {
  const context = useContext(ConfirmContext);
  if (!context) throw new Error("useConfirm must be used within ConfirmProvider");
  return context;
}

export function EmptyState({ title, description, action }: { title: string; description?: string; action?: ReactNode }) {
  return (
    <div className="empty-state">
      <div className="empty-dot" />
      <h3>{title}</h3>
      {description && <p>{description}</p>}
      {action}
    </div>
  );
}

export function LoadingBlock({ label = "正在加载" }: { label?: string }) {
  return (
    <div className="loading-block">
      <div className="spinner" />
      <span>{label}</span>
    </div>
  );
}

export function ErrorBanner({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="error-banner">
      <AlertCircle size={18} />
      <span>{message}</span>
      {onRetry && (
        <button className="button subtle compact" onClick={onRetry}>
          重试
        </button>
      )}
    </div>
  );
}

export function StatusBadge({ children, tone = "neutral" }: { children: ReactNode; tone?: "success" | "warning" | "danger" | "neutral" | "brand" }) {
  return <span className={`status-badge ${tone}`}>{children}</span>;
}
