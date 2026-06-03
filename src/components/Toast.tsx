'use client';
import { useState, useEffect, createContext, useContext, useCallback } from 'react';
import { X, CheckCircle, AlertCircle, Info } from 'lucide-react';

type ToastType = 'success' | 'error' | 'info';

interface Toast {
  id: number;
  type: ToastType;
  message: string;
}

interface ToastContextType {
  addToast: (type: ToastType, message: string) => void;
}

const ToastContext = createContext<ToastContextType>({ addToast: () => {} });
export const useToast = () => useContext(ToastContext);

let nextId = 0;

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const addToast = useCallback((type: ToastType, message: string) => {
    const id = nextId++;
    setToasts(prev => [...prev, { id, type, message }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 3500);
  }, []);

  const removeToast = (id: number) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  };

  const icons = { success: CheckCircle, error: AlertCircle, info: Info };
  const colors = { success: 'bg-green-500/20 border-green-500/30 text-green-300', error: 'bg-red-500/20 border-red-500/30 text-red-300', info: 'bg-blue-500/20 border-blue-500/30 text-blue-300' };

  return (
    <ToastContext.Provider value={{ addToast }}>
      {children}
      <div className="fixed bottom-20 right-4 z-50 space-y-2">
        {toasts.map(t => {
          const Icon = icons[t.type];
          return (
            <div key={t.id} className={'px-4 py-3 rounded-xl border backdrop-blur-xl text-sm flex items-center gap-2 animate-slide-up ' + colors[t.type]}
              style={{ animation: 'slideUp 0.3s ease-out' }}>
              <Icon className="w-4 h-4 shrink-0" />
              <span>{t.message}</span>
              <button onClick={() => removeToast(t.id)} className="ml-2 opacity-50 hover:opacity-100"><X className="w-3 h-3" /></button>
            </div>
          );
        })}
      </div>
    </ToastContext.Provider>
  );
}
