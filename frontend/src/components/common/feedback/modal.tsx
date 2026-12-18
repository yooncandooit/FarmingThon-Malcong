'use client';

import { useEffect } from 'react';

import useDialogFocus from '@/hooks/common/useDialogFocus';
import { cn } from '@/utils/cn';

type TModalProps = { label: string; onClose: () => void; className?: string; children: React.ReactNode };

export default function Modal({ label, onClose, className, children }: TModalProps) {
  const modalRef = useDialogFocus<HTMLDivElement>();

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onClose]);

  return (
    <div className="fixed inset-0 z-30 flex items-center justify-center px-5 py-15">
      <div aria-hidden onClick={onClose} className="absolute inset-0 animate-fade-in bg-gray-900/50" />
      <div
        ref={modalRef}
        role="alertdialog"
        aria-label={label}
        tabIndex={-1}
        className={cn(
          'relative max-h-full w-full max-w-sm animate-fade-in-up overflow-y-auto rounded-xl bg-white',
          'p-5 text-gray-900 shadow-float outline-none',
          className,
        )}
      >
        {children}
      </div>
    </div>
  );
}
