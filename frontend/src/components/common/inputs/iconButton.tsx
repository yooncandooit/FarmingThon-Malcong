import type { ButtonHTMLAttributes, ReactNode } from 'react';

import { cn } from '@/utils/cn';

type TIconButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  label: string;
  icon: ReactNode;
  tone?: 'default' | 'pea' | 'active';
  size?: 'sm' | 'md';
};

const TONE = {
  default: 'bg-white text-gray-900 border border-gray-200 hover:bg-gray-50',
  pea: 'bg-pea-400 text-gray-900 hover:bg-pea-500 disabled:bg-pea-100',
  active: 'bg-gray-900 text-white',
} as const;

export default function IconButton({
  label,
  icon,
  tone = 'default',
  size = 'md',
  className,
  type = 'button',
  ...props
}: TIconButtonProps) {
  return (
    <button
      type={type}
      aria-label={label}
      title={label}
      className={cn(
        'inline-flex shrink-0 items-center justify-center rounded-full transition-colors disabled:cursor-not-allowed',
        size === 'sm' ? 'size-9' : 'size-12',
        TONE[tone],
        className,
      )}
      {...props}
    >
      {icon}
    </button>
  );
}
