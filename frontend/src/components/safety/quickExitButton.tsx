'use client';

import { LogOut } from 'lucide-react';

import { cn } from '@/utils/cn';
import { quickExit } from '@/utils/safety/quickExit';

export default function QuickExitButton() {
  return (
    <button
      type="button"
      onClick={quickExit}
      className={cn(
        'inline-flex h-10 shrink-0 items-center gap-1.5 rounded-full bg-gray-900 px-3 text-caption',
        'font-semibold whitespace-nowrap text-white sm:px-4 hover:bg-gray-800',
      )}
    >
      <LogOut size={16} aria-hidden className="max-2xs:hidden" />
      빨리 나가기
    </button>
  );
}
