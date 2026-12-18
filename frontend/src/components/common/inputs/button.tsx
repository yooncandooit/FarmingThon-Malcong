import type { ButtonHTMLAttributes } from 'react';

import { cn } from '@/utils/cn';

type TButtonVariant = 'primary' | 'outline';
type TButtonSize = 'sm' | 'md';

type TButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: TButtonVariant;
  size?: TButtonSize;
  fullWidth?: boolean;
};

const VARIANT: Record<TButtonVariant, string> = {
  primary: 'bg-pea-400 text-gray-900 hover:bg-pea-500 active:bg-pea-500 disabled:bg-pea-100',
  outline: 'border border-gray-300 bg-white text-gray-900 hover:bg-gray-50',
};

const SIZE: Record<TButtonSize, string> = {
  sm: 'h-9 px-3 text-caption rounded-sm gap-1',
  md: 'h-12 px-5 text-body-lg rounded-md gap-2',
};

export default function Button({
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  className,
  type = 'button',
  ...props
}: TButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        'inline-flex shrink-0 items-center justify-center font-semibold transition-colors disabled:cursor-not-allowed',
        VARIANT[variant],
        SIZE[size],
        fullWidth && 'w-full',
        className,
      )}
      {...props}
    />
  );
}
