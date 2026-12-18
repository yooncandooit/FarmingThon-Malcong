'use client';

import useTextSize from '@/hooks/safety/useTextSize';
import type { TTextSize } from '@/stores/preferenceStore';
import { cn } from '@/utils/cn';

const OPTIONS: { size: TTextSize; label: string; className: string }[] = [
  { size: 'base', label: '기본 글씨', className: 'text-toggle-sm' },
  { size: 'lg', label: '큰 글씨', className: 'text-toggle-lg' },
];

export default function TextSizeToggle({ className }: { className?: string }) {
  const { textSize, setTextSize } = useTextSize();

  return (
    <div
      role="group"
      aria-label="글씨 크기"
      className={cn(
        'inline-flex h-toggle shrink-0 items-center rounded-full border-2 border-white bg-white ring-1 ring-gray-300',
        className,
      )}
    >
      {OPTIONS.map((option) => (
        <button
          key={option.size}
          type="button"
          aria-label={option.label}
          title={option.label}
          aria-pressed={textSize === option.size}
          onClick={() => setTextSize(option.size)}
          className={cn(
            'inline-flex size-toggle-option items-center justify-center rounded-full leading-none',
            'font-bold text-gray-900',
            option.className,
            textSize === option.size ? 'bg-pea-400' : 'hover:bg-gray-50',
          )}
        >
          가
        </button>
      ))}
    </div>
  );
}
