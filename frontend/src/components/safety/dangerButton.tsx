import { Siren } from 'lucide-react';

import { cn } from '@/utils/cn';

export default function DangerButton({ onClick }: { onClick: () => void }) {
  return (
    <button
      type="button"
      aria-haspopup="dialog"
      onClick={onClick}
      className={cn(
        'inline-flex h-10 shrink-0 items-center gap-1.5 rounded-full bg-emergency-600 px-2.5',
        'text-caption font-bold whitespace-nowrap text-white hover:bg-emergency-700 sm:px-4',
      )}
    >
      <Siren size={16} aria-hidden className="max-sm:hidden" />
      지금 위험해요
    </button>
  );
}
