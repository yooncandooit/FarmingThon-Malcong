import type { HTMLAttributes } from 'react';

import { cn } from '@/utils/cn';

type TChipTone = 'pea' | 'gray' | 'notice' | 'outline';

type TChipProps = HTMLAttributes<HTMLSpanElement> & {
  tone?: TChipTone;
};

const TONE: Record<TChipTone, string> = {
  pea: 'bg-pea-200 text-gray-900',
  gray: 'bg-gray-100 text-gray-900',
  notice: 'bg-notice-50 text-gray-900',
  outline: 'border border-gray-300 bg-white text-gray-900',
};

export default function Chip({ tone = 'gray', className, ...props }: TChipProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-caption font-semibold whitespace-nowrap',
        TONE[tone],
        className,
      )}
      {...props}
    />
  );
}
