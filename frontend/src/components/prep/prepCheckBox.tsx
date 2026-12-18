import { Check } from 'lucide-react';

import { cn } from '@/utils/cn';

type TPrepCheckBoxProps = { label: string; isChecked: boolean; onToggle?: () => void };

export default function PrepCheckBox({ label, isChecked, onToggle }: TPrepCheckBoxProps) {
  const box = (
    <span
      className={cn(
        'flex min-h-5 w-5 items-center justify-center rounded-xs border',
        isChecked ? 'border-gray-900 bg-pea-400' : 'border-gray-500 bg-white',
      )}
    >
      {isChecked && <Check size={16} strokeWidth={3} aria-hidden />}
    </span>
  );

  if (!onToggle) return <span className="inline-flex size-9 items-center justify-center">{box}</span>;
  return (
    <button
      type="button"
      role="checkbox"
      aria-checked={isChecked}
      aria-label={label}
      onClick={onToggle}
      className="inline-flex min-h-9 w-9 items-center justify-center rounded-sm"
    >
      {box}
    </button>
  );
}
