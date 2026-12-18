'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

import { SCREENS } from '@/constants/screens';
import { cn } from '@/utils/cn';

export default function AdminNav({ className }: { className?: string }) {
  const pathname = usePathname();

  return (
    <nav aria-label="화면 이동" className={cn('flex flex-wrap gap-2', className)}>
      {SCREENS.map(({ href, label }) => {
        const isCurrent = pathname === href;
        return (
          <Link
            key={href}
            href={href}
            aria-current={isCurrent ? 'page' : undefined}
            className={cn(
              'inline-flex h-9 items-center rounded-md border px-3 text-body font-semibold',
              'whitespace-nowrap text-gray-900 transition-colors max-xs:px-2 max-xs:text-caption',
              isCurrent ? 'border-pea-400 bg-pea-400' : 'border-gray-300 bg-white hover:bg-gray-50',
            )}
          >
            {label}
          </Link>
        );
      })}
    </nav>
  );
}
