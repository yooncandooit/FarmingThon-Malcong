import { ChevronRight } from 'lucide-react';

import Chip from '@/components/common/feedback/chip';
import { CARD_KIND_LABEL } from '@/constants/card';
import type { THelpCard } from '@/types/card/THelpCard';
import { cn } from '@/utils/cn';

import DistanceChip from './distanceChip';

export default function HelpCardPreview({ card, onOpen }: { card: THelpCard; onOpen: (card: THelpCard) => void }) {
  return (
    <button
      type="button"
      onClick={() => onOpen(card)}
      className={cn(
        'flex w-full items-center gap-2 rounded-lg border border-gray-200 bg-white p-3.5',
        'text-left text-gray-900 hover:bg-pea-50',
      )}
    >
      <span className="flex min-w-0 flex-1 flex-col items-start gap-1">
        <span className="flex flex-wrap gap-1">
          <Chip>{CARD_KIND_LABEL[card.kind]}</Chip>
          {card.distanceKm !== undefined && <DistanceChip km={card.distanceKm} />}
        </span>
        <span className="text-title font-bold">{card.title}</span>
        <span className="text-body">{card.nextAction}</span>
      </span>
      <ChevronRight size={20} aria-hidden className="shrink-0" />
      <span className="sr-only">자세히 보기</span>
    </button>
  );
}
