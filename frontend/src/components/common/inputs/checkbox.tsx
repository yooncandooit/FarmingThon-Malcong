import { Check } from 'lucide-react';

import { cn } from '@/utils/cn';

type TCheckboxProps = { label: string; isChecked: boolean; onToggle: () => void };

export default function Checkbox({ label, isChecked, onToggle }: TCheckboxProps) {
  return (
    <label className="flex min-h-11 cursor-pointer items-center gap-3 text-body-lg font-semibold text-gray-900">
      <span className="relative flex size-6 shrink-0">
        <input
          type="checkbox"
          checked={isChecked}
          onChange={onToggle}
          className={cn(
            'peer size-full cursor-pointer appearance-none rounded-sm border-2 border-gray-900 bg-white',
            'checked:border-pea-700 checked:bg-pea-400',
          )}
        />
        <Check
          size={18}
          strokeWidth={3}
          aria-hidden
          className="pointer-events-none absolute inset-0 m-auto hidden peer-checked:block"
        />
      </span>
      {label}
    </label>
  );
}
