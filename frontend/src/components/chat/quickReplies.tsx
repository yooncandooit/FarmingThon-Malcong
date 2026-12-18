'use client';

import { cn } from '@/utils/cn';

type TQuickRepliesProps = {
  options: string[];
  onSelect: (option: string) => void;
  className?: string;
};

export default function QuickReplies({ options, onSelect, className }: TQuickRepliesProps) {
  return (
    <div className={cn('flex flex-wrap gap-2', className)}>
      {options.map((option) => (
        <button
          key={option}
          type="button"
          onClick={() => onSelect(option)}
          className={cn(
            'rounded-full border border-pea-500 bg-white px-4 py-2 text-body font-medium text-gray-900',
            'hover:bg-pea-50',
          )}
        >
          {option}
        </button>
      ))}
    </div>
  );
}
