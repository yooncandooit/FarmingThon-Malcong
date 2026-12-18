'use client';

import useTextSize from '@/hooks/safety/useTextSize';
import { cn } from '@/utils/cn';

const BUTTON = 'rounded-xs border border-portal-200 px-2 py-0.5 hover:bg-portal-50 aria-pressed:border-portal-600';

export default function PortalTextSize({ className }: { className?: string }) {
  const { textSize, setTextSize } = useTextSize();

  return (
    <div role="group" aria-label="화면크기" className={cn('flex items-center gap-2 text-caption', className)}>
      <button type="button" aria-pressed={textSize === 'base'} onClick={() => setTextSize('base')} className={BUTTON}>
        작게
      </button>
      <span aria-hidden>화면크기</span>
      <button type="button" aria-pressed={textSize === 'lg'} onClick={() => setTextSize('lg')} className={BUTTON}>
        크게
      </button>
    </div>
  );
}
