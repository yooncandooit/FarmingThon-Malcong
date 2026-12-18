import type { HTMLAttributes } from 'react';

import { cn } from '@/utils/cn';

type TCardProps = HTMLAttributes<HTMLDivElement> & {
  tone?: 'default' | 'priority';
};

const TONE = {
  default: 'border border-gray-200 bg-white',
  priority: 'border-2 border-pea-500 bg-white',
} as const;

export default function Card({ tone = 'default', className, ...props }: TCardProps) {
  return <div className={cn('rounded-lg p-5', TONE[tone], className)} {...props} />;
}
