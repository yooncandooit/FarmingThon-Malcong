import { ChevronDown } from 'lucide-react';

import { cn } from '@/utils/cn';

type TRegionSelectProps = {
  label: string;
  value: string;
  options: { code: string; name: string }[];
  disabled?: boolean;
  onChange: (code: string) => void;
};

export default function RegionSelect({ label, value, options, disabled, onChange }: TRegionSelectProps) {
  return (
    <label className="flex min-w-0 flex-col gap-1">
      <span className="font-semibold">{label}</span>
      <span className="relative">
        <select
          value={value}
          disabled={disabled}
          onChange={(event) => onChange(event.target.value)}
          className={cn(
            'h-12 w-full appearance-none rounded-md border border-pea-500 bg-white pr-9 pl-3 text-body-lg',
            'text-gray-900 disabled:cursor-not-allowed disabled:border-gray-300 disabled:bg-gray-50',
          )}
        >
          <option value="">{label} 고르기</option>
          {options.map(({ code, name }) => (
            <option key={code} value={code}>
              {name}
            </option>
          ))}
        </select>
        <ChevronDown size={18} aria-hidden className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2" />
      </span>
    </label>
  );
}
