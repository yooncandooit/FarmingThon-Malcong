'use client';

import { ArrowLeft, X } from 'lucide-react';
import { useEffect } from 'react';

import IconButton from '@/components/common/inputs/iconButton';
import useDialogFocus from '@/hooks/common/useDialogFocus';

type TChatSheetProps = {
  title: string;
  children: React.ReactNode;
  onClose: () => void;
  onBack?: () => void;
};

export default function ChatSheet({ title, children, onClose, onBack }: TChatSheetProps) {
  const sheetRef = useDialogFocus<HTMLElement>();

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && !sheetRef.current?.closest('[inert]')) (onBack ?? onClose)();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onBack, onClose, sheetRef]);

  return (
    <section
      ref={sheetRef}
      role="dialog"
      aria-label={title}
      tabIndex={-1}
      className="absolute inset-0 z-20 flex animate-fade-in flex-col bg-gray-25 pt-14 outline-none"
    >
      <header className="flex items-center gap-1 border-b border-gray-200 px-2 py-1.5">
        {onBack && (
          <IconButton label="뒤로" icon={<ArrowLeft size={20} />} size="sm" className="border-0" onClick={onBack} />
        )}
        <h2 className="flex-1 px-2 text-title font-bold text-gray-900">{title}</h2>
        <IconButton label="닫기" icon={<X size={20} />} size="sm" className="border-0" onClick={onClose} />
      </header>
      <div className="relative min-h-0 flex-1 overflow-y-auto px-4 py-4">{children}</div>
    </section>
  );
}
