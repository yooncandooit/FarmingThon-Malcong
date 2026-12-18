'use client';

import { GalleryVerticalEnd } from 'lucide-react';

import { formatBadgeCount } from '@/utils/chat/formatBadgeCount';
import { cn } from '@/utils/cn';

export default function CardCollectionButton({ count, onClick }: { count: number; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={count > 0 ? `카드 모아보기, ${count}개` : '카드 모아보기'}
      className={cn(
        'relative inline-flex h-10 items-center gap-1.5 rounded-full bg-white px-3 text-caption',
        'font-semibold whitespace-nowrap text-gray-900 ring-1 ring-gray-300 hover:bg-gray-50',
      )}
    >
      <GalleryVerticalEnd size={16} aria-hidden className="in-data-[text-size=lg]:max-2xs:hidden" />
      카드 모아보기
      {count > 0 && (
        <span
          key={count}
          className={cn(
            'absolute -top-1.5 -right-1.5 inline-flex h-5 min-w-5 animate-fade-in items-center',
            'justify-center rounded-full bg-gray-900 px-1.5 text-badge font-bold text-white tabular-nums',
            'ring-2 ring-white',
          )}
        >
          {formatBadgeCount(count)}
        </span>
      )}
    </button>
  );
}
